#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""L2 条件编排 + L3 并行自治：按路由表/执行计划派发任务的确定性状态机。

职责边界（重要）：
  本引擎只做「确定性调度」——信号匹配、角色路由、信封校验、状态机流转、
  计划驱动的 fan-out/fan-in（L3 stage-linear 模型），不替任何业务专家做
  智力判断。它把任务派给目标角色后，由外层执行端（Agent 运行时/人工）
  claim 取走执行，再按 handoff 协议携带 planRef 回写结果。引擎不生成业务内容。

数据契约：
  - 路由规格：routing-spec.json（机器可读，与 routing-table.md 同源）
  - 共享状态：<workspace>/.agent-state/handoff.json（append-only 队列）
  - 执行计划：<workspace>/.agent-state/plan.json（载入后只读，L3）
  - 计划状态：<workspace>/.agent-state/plan-state.json（编排器独占维护，L3）
  - 信封硬约束：status 四值枚举、gate=发出方门禁、幂等 id、必填字段、
    planRef（可选 L3 关联键：{"stage","task"}）

纯标准库实现，无第三方依赖；所有路径相对工作区或脚本位置，不含本机绝对路径。

CLI（L2 条件编排）:
  python orchestrator.py init <workspace> [--pipeline ID]
  python orchestrator.py route  "<任务信号文本>"
  python orchestrator.py dispatch <workspace> "<任务>" [--from ROLE] [--input PATH ...] [--dry-run]
  python orchestrator.py claim   <workspace> <role>
  python orchestrator.py list    <workspace> [--status pending]
  python orchestrator.py step    <workspace>            # 处理队首一条 pending（路由演示）
  python orchestrator.py verify  <workspace>            # 全量状态机校验

CLI（L3 并行自治，stage-linear 计划驱动）:
  python orchestrator.py plan      <workspace> <plan.json>   # O7 校验并载入计划
  python orchestrator.py fanout    <workspace> [--stage ID]  # O8 原子并行派发当前 stage
  python orchestrator.py aggregate <workspace> [--stage ID]  # O9 聚合推进/冲突升级
  python orchestrator.py run       <workspace> [--max-steps N]  # 自治调度循环
"""
import argparse
import json
import os
import sys
import uuid
from datetime import datetime, timezone

# --- 编排器自身门禁（发出方视角：我凭什么放行一条派发）---
ORCH_GATES = {
    "O1-signal-matched": "信号命中注册角色，或显式 fallback 到 product-owner 澄清",
    "O2-envelope-valid": "信封通过全部硬约束校验（枚举/必填/幂等/gate 语义）",
    "O3-no-hardstop": "未命中合规/资金硬停；硬停一律转 user，不进业务队列",
    "O7-plan-valid": "L3 执行计划通过全部硬约束（stage/task 唯一、角色注册、stage 内可并行）",
    "O8-fanout-atomic": "L3 stage 派发原子性：全量预检后才入队，任一失败整批拒绝；确定性 id 幂等",
    "O9-aggregate-consistent": "L3 聚合一致性：全 done 且 artifacts 无冲突才推进；冲突按 escalate-user 转 user",
}
STATUS_ENUM = ["pending", "done", "blocked", "needs_input"]
HARDSTOP_KEYWORDS = ("合规", "资金", "资损", "幂等对账", "监管", "法律红线")
PLAN_STAGE_STATUS = ["ready", "dispatched", "aggregated", "blocked"]
HERE = os.path.dirname(os.path.abspath(__file__))


def now_iso():
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def load_spec(path=None):
    """加载机器可读路由规格。

    候选位置（按优先级）：
      1. 显式 path
      2. 分发态：<plugin>/contracts/routing-spec.json（脚本旁 contracts/）
      3. 开发态：事实源 experts/_shared/routing-spec.json（脚本的上级 _shared/）
    """
    if path is not None:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    plugin_root = os.path.dirname(HERE)  # 分发态：tools/ 的上一级即插件根
    candidates = [
        os.path.join(HERE, "contracts", "routing-spec.json"),       # 开发态：脚本旁 contracts/
        os.path.join(plugin_root, "contracts", "routing-spec.json"),  # 分发态：<plugin>/contracts/
        os.path.join(os.path.dirname(HERE), "_shared", "routing-spec.json"),  # 事实源：experts/_shared/
    ]
    for c in candidates:
        if os.path.isfile(c):
            with open(c, encoding="utf-8") as f:
                return json.load(f)
    raise FileNotFoundError("routing-spec.json 未找到，候选: " + "; ".join(candidates))


# --------------------------------------------------------------------------
# 路由：任务信号 -> 目标角色
# --------------------------------------------------------------------------
def route(task_text, spec):
    """按信号规则匹配角色。返回 dict：role / signal / candidates / hardstop / reason。

    匹配规则：
      1. 命中 hardStop 升级（合规/资金）-> 直接转 user，优先级最高。
      2. 统计每个信号的关键词命中数，排除词命中则该信号作废。
      3. 多信号命中按 spec 顺序（已按裁决序排列）取首个，其余进 candidates 备查。
      4. 全未命中 -> fallback 角色做需求澄清，不臆测。
    """
    text = task_text or ""
    # 1. 硬停（合规/资金底线）——关键词命中即升级人工
    hardstop_kw = ("合规", "资金", "资损", "幂等对账", "监管", "法律红线")
    if any(k in text for k in hardstop_kw):
        return {
            "role": "user",
            "signal": "hardstop",
            "candidates": [],
            "hardstop": True,
            "reason": "命中合规/资金硬约束，按裁决序第 1 位升级人工，不进业务队列",
        }

    # 2. 信号打分
    scored = []
    for sig in spec["signals"]:
        if any(ex in text for ex in sig.get("exclude", [])):
            continue
        hits = [k for k in sig["keywords"] if k.lower() in text.lower()]
        if hits:
            scored.append((sig, len(hits), hits))

    if not scored:
        return {
            "role": spec["fallback"],
            "signal": "fallback",
            "candidates": [],
            "hardstop": False,
            "reason": "无信号命中，转 product-owner 做需求澄清，不臆测填空",
        }

    # 同分按 spec 声明顺序（裁决序），不同分按命中数
    order = {s["id"]: i for i, s in enumerate(spec["signals"])}
    scored.sort(key=lambda x: (-x[1], order[x[0]["id"]]))
    top, top_n, top_hits = scored[0]
    candidates = [
        {"role": s["role"], "signal": s["id"], "hits": h}
        for s, _, h in scored[1:]
        if s["role"] != top["role"]
    ]
    return {
        "role": top["role"],
        "signal": top["id"],
        "candidates": candidates,
        "hardstop": False,
        "reason": f"命中 {top_n} 个关键词 {top_hits}；多角色候选已记录备查",
    }


# --------------------------------------------------------------------------
# 信封硬约束校验
# --------------------------------------------------------------------------
def validate_envelope(env, spec):
    """校验一条 handoff 信封。返回 (ok: bool, errors: list[str])。"""
    errors = []
    required = ["id", "from", "to", "task", "gate", "status", "ts"]
    for fld in required:
        if fld not in env or env[fld] in (None, ""):
            errors.append(f"缺必填字段 {fld}")

    roles = set(spec["roles"].keys()) | {"user", spec.get("metaRole", "orchestrator")}
    if env.get("from") not in roles:
        errors.append(f"from 非注册角色: {env.get('from')}")
    if env.get("to") not in roles:
        errors.append(f"to 非注册角色: {env.get('to')}")

    if env.get("status") not in STATUS_ENUM:
        errors.append(f"status 枚举外值: {env.get('status')}（仅 {STATUS_ENUM}）")

    if env.get("status") == "done" and not env.get("artifacts"):
        errors.append("status=done 时 artifacts 必须非空")
    if env.get("status") in ("blocked", "needs_input") and not env.get("reason"):
        errors.append(f"status={env.get('status')} 时 reason 必填")

    # gate 必须是发出方的合法门禁前缀（业务岗 P/S/J/DV，编排器 O）
    frm = env.get("from")
    gate = env.get("gate", "")
    if frm in spec["roles"]:
        prefixes = spec["roles"][frm]["gates"]
        if not any(gate.startswith(p) for p in prefixes):
            errors.append(f"gate={gate} 不属于发出方 {frm} 的门禁 {prefixes}")
    elif frm == spec.get("metaRole", "orchestrator"):
        if not gate.startswith("O"):
            errors.append(f"编排器派发 gate 必须是 O 门禁，得到 {gate}")

    # 路径禁止绝对路径
    for key in ("inputs", "artifacts"):
        for p in env.get(key, []) or []:
            if os.path.isabs(p) or p.startswith(("/", "\\")) or (len(p) > 1 and p[1] == ":"):
                errors.append(f"{key} 含绝对路径: {p}（须相对工作区根）")

    # L3 planRef（可选关联键）：存在时必须是 {"stage","task"} 二字段结构
    ref = env.get("planRef")
    if ref is not None:
        if not isinstance(ref, dict) or set(ref.keys()) != {"stage", "task"} \
                or not ref.get("stage") or not ref.get("task"):
            errors.append("planRef 必须是含非空 stage/task 二字段的关联键")
    return (not errors), errors


# --------------------------------------------------------------------------
# 共享状态文件（append-only 队列 + 幂等）
# --------------------------------------------------------------------------
class HandoffState:
    def __init__(self, workspace, spec):
        self.workspace = workspace
        self.spec = spec
        self.path = os.path.join(workspace, ".agent-state", "handoff.json")

    def exists(self):
        return os.path.isfile(self.path)

    def load(self):
        if not self.exists():
            return {
                "version": 1,
                "pipeline": "unassigned",
                "roles": list(self.spec["roles"].keys()),
                "queue": [],
                "decisions": [],
                "updated": now_iso(),
            }
        with open(self.path, encoding="utf-8") as f:
            return json.load(f)

    def save(self, state):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        state["updated"] = now_iso()
        with open(self.path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(state, f, ensure_ascii=False, indent=2)
            f.write("\n")

    def append(self, env, decision=None):
        """append-only 入队；同 id 幂等去重，不产生重复副作用。"""
        state = self.load()
        if any(e.get("id") == env["id"] for e in state["queue"]):
            return False, "duplicate id（幂等忽略）"
        ok, errors = validate_envelope(env, self.spec)
        if not ok:
            return False, "; ".join(errors)
        state["queue"].append(env)
        if decision:
            state["decisions"].append(decision)
        self.save(state)
        return True, "enqueued"

    def pending_for(self, role):
        return [
            e for e in self.load()["queue"]
            if e.get("to") == role and e.get("status") == "pending"
        ]


def make_envelope(spec, task, target, from_role, inputs=None, gate=None,
                  status="pending", reason=None, artifacts=None):
    """构造一条合法信封。编排器派发默认 gate=O2（已过路由+校验）。"""
    if gate is None:
        gate = "O2-envelope-valid" if from_role == spec.get("metaRole", "orchestrator") else ""
    env = {
        "id": f"{from_role}-{uuid.uuid4().hex[:8]}",
        "from": from_role,
        "to": target,
        "task": task,
        "inputs": inputs or [],
        "artifacts": artifacts or [],
        "gate": gate,
        "status": status,
        "reason": reason or "",
        "ts": now_iso(),
    }
    return env


# --------------------------------------------------------------------------
# L3：执行计划校验（O7）+ 计划状态
# --------------------------------------------------------------------------
def validate_plan(plan, spec):
    """校验执行计划（O7-plan-valid）。返回 (ok, errors)。

    硬约束：stages 有序非空、stage/task id 全局唯一、role 为注册业务角色、
    禁止直接派 user/orchestrator、每个 task 必含 id/role/task。
    stage-linear 模型：同一 stage 内任务互不依赖可并行，不做任务级依赖声明。
    """
    errors = []
    if not isinstance(plan, dict):
        return False, ["计划必须是 JSON 对象"]
    if not plan.get("pipeline"):
        errors.append("缺 pipeline 标识")
    stages = plan.get("stages")
    if not isinstance(stages, list) or not stages:
        errors.append("stages 必须是非空有序数组")
        return False, errors
    business_roles = set(spec["roles"].keys())
    stage_ids, task_ids = set(), set()
    for i, st in enumerate(stages):
        sid = st.get("id")
        if not sid:
            errors.append(f"stages[{i}] 缺 id")
            continue
        if sid in stage_ids:
            errors.append(f"stage id 重复: {sid}")
        stage_ids.add(sid)
        tasks = st.get("tasks")
        if not isinstance(tasks, list) or not tasks:
            errors.append(f"stage {sid} tasks 必须是非空数组")
            continue
        for j, t in enumerate(tasks):
            tid = t.get("id")
            if not tid:
                errors.append(f"stage {sid} tasks[{j}] 缺 id")
                continue
            if tid in task_ids:
                errors.append(f"task id 全局重复: {tid}")
            task_ids.add(tid)
            role = t.get("role")
            if not t.get("task"):
                errors.append(f"task {tid} 缺任务描述 task")
            if not role:
                errors.append(f"task {tid} 缺 role")
            elif role not in business_roles:
                errors.append(
                    f"task {tid} role={role} 非注册业务角色"
                    + ("（禁止计划直接派 user/orchestrator）" if role in ("user", spec.get("metaRole", "orchestrator")) else ""))
            if not isinstance(t.get("inputs", []), list):
                errors.append(f"task {tid} inputs 必须是数组")
    return (not errors), errors


class PlanState:
    """计划状态（编排器独占维护）：.agent-state/plan-state.json。

    plan.json 载入后只读不可变；改计划 = 重载并重置状态。
    业务岗只读本文件；handoff.json 保持 append-only 队列纯度。
    """

    def __init__(self, workspace, spec):
        self.workspace = workspace
        self.spec = spec
        self.state_dir = os.path.join(workspace, ".agent-state")
        self.plan_path = os.path.join(self.state_dir, "plan.json")
        self.path = os.path.join(self.state_dir, "plan-state.json")
        self.handoff = HandoffState(workspace, spec)

    def loaded(self):
        return os.path.isfile(self.path) and os.path.isfile(self.plan_path)

    def _write(self, path, obj):
        os.makedirs(self.state_dir, exist_ok=True)
        obj["updated"] = now_iso()
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(obj, f, ensure_ascii=False, indent=2)
            f.write("\n")

    def load_plan(self, plan):
        """O7 校验通过后落盘计划（只读）+ 初始化状态（current=首个 stage）。"""
        ok, errors = validate_plan(plan, self.spec)
        if not ok:
            return False, errors
        self._write(self.plan_path, plan)
        stages = {}
        for st in plan["stages"]:
            stages[st["id"]] = {
                "status": "ready",
                "tasks": {t["id"]: {"envelopeId": None, "status": "pending"}
                          for t in st["tasks"]},
            }
        self._write(self.path, {
            "version": 1,
            "pipeline": plan["pipeline"],
            "current": plan["stages"][0]["id"],
            "completed": False,
            "stages": stages,
            "history": [f"[plan] 载入计划 {plan['pipeline']}，{len(plan['stages'])} 个 stage"],
        })
        return True, []

    def load(self):
        with open(self.path, encoding="utf-8") as f:
            return json.load(f)

    def read_plan(self):
        with open(self.plan_path, encoding="utf-8") as f:
            return json.load(f)

    def save(self, state):
        self._write(self.path, state)

    def stage_tasks(self, state, stage_id):
        return state["stages"].get(stage_id, {}).get("tasks", {})

    def done_artifacts_before(self, state, stage_id):
        """前序所有已聚合 stage 的 done 产物并集（跨 stage 数据流自动汇聚）。"""
        plan = self.read_plan()
        order = [s["id"] for s in plan["stages"]]
        arts = []
        queue = self.handoff.load().get("queue", [])
        for sid in order:
            if sid == stage_id:
                break
            for e in queue:
                ref = e.get("planRef") or {}
                if ref.get("stage") == sid and e.get("status") == "done":
                    arts.extend(e.get("artifacts", []))
        return list(dict.fromkeys(arts))  # 去重保序


# --------------------------------------------------------------------------
# CLI 命令
# --------------------------------------------------------------------------
def cmd_init(args, spec):
    st = HandoffState(args.workspace, spec)
    if st.exists() and not args.force:
        print(f"已存在: {st.path}（--force 覆盖）")
        return
    state = st.load()
    state["pipeline"] = args.pipeline
    st.save(state)
    print(f"初始化共享状态: {st.path}")


def cmd_route(args, spec):
    r = route(args.text, spec)
    print(json.dumps(r, ensure_ascii=False, indent=2))


def cmd_dispatch(args, spec):
    st = HandoffState(args.workspace, spec)
    if not st.exists():
        raise SystemExit(f"状态文件不存在，先 init: {st.path}")
    r = route(args.task, spec)
    target = r["role"]
    from_role = args.from_role or spec.get("metaRole", "orchestrator")

    # 硬停：转 user，gate=O3
    if r["hardstop"]:
        env = make_envelope(spec, args.task, "user", from_role,
                            inputs=args.input, gate="O3-no-hardstop",
                            status="needs_input", reason=r["reason"])
    else:
        # 编排器派发：O1 路由命中 + O2 信封合法
        env = make_envelope(spec, args.task, target, from_role,
                            inputs=args.input, gate="O1-signal-matched")
    decision = f"[route] {args.task[:40]} -> {target} via {r['signal']}；{r['reason']}"

    if args.dry_run:
        ok, errors = validate_envelope(env, spec)
        print(json.dumps({"dryRun": True, "route": r, "envelope": env,
                          "valid": ok, "errors": errors}, ensure_ascii=False, indent=2))
        return
    ok, msg = st.append(env, decision=decision)
    print(f"{'OK' if ok else 'REJECT'}: {msg} -> to={target} gate={env['gate']} id={env['id']}")
    if not ok:
        sys.exit(1)


def cmd_claim(args, spec):
    st = HandoffState(args.workspace, spec)
    pending = st.pending_for(args.role)
    if not pending:
        # stdout 输出 null 保持纯 JSON 可解析；说明走 stderr
        print("null")
        print(f"# 无 {args.role} 的 pending 任务", file=sys.stderr)
        return
    print(json.dumps(pending[0], ensure_ascii=False, indent=2))
    print(f"# 共 {len(pending)} 条待处理；目标角色执行后按协议 append 回写，勿原地改写。",
          file=sys.stderr)


def cmd_list(args, spec):
    st = HandoffState(args.workspace, spec)
    q = st.load()["queue"]
    if args.status:
        q = [e for e in q if e.get("status") == args.status]
    for e in q:
        print(f"{e['ts']}  {e['from']:>24} -> {e['to']:<24} "
              f"{e['status']:<11} {e['gate']:<20} {e['task'][:36]}")
    print(f"\n# {len(q)} 条")


def cmd_verify(args, spec):
    """全量状态机校验：每条信封合法 + 门禁前缀归属 + 幂等。"""
    st = HandoffState(args.workspace, spec)
    if not st.exists():
        raise SystemExit(f"状态文件不存在: {st.path}")
    state = st.load()
    bad, ids = [], set()
    for e in state["queue"]:
        ok, errors = validate_envelope(e, spec)
        if not ok:
            bad.append((e.get("id"), errors))
        if e["id"] in ids:
            bad.append((e["id"], ["id 重复，违反幂等"]))
        ids.add(e["id"])
    print(f"校验 {len(state['queue'])} 条信封：{'全部合法' if not bad else '发现问题'}")
    # L3：计划状态一致性（存在计划时才检查）
    ps = PlanState(args.workspace, spec)
    if ps.loaded():
        plan = ps.read_plan()
        pstate = ps.load()
        task_index = {(s["id"], t["id"]) for s in plan["stages"] for t in s["tasks"]}
        for e in state["queue"]:
            ref = e.get("planRef")
            if ref and (ref.get("stage"), ref.get("task")) not in task_index:
                bad.append((e["id"], [f"planRef 引用了计划外的 stage/task: {ref}"]))
        queue_ids = {e["id"] for e in state["queue"]}
        for sid, sdata in pstate["stages"].items():
            for tid, tdata in sdata["tasks"].items():
                eid = tdata.get("envelopeId")
                if eid and eid not in queue_ids:
                    bad.append((eid, [f"plan-state 引用的信封不在队列中 (stage={sid} task={tid})"]))
        print(f"计划 {plan['pipeline']}: current={pstate['current']} "
              f"completed={pstate.get('completed')}")
    for eid, errors in bad:
        for x in errors:
            print(f"  - FAIL {eid}: {x}")
    sys.exit(1 if bad else 0)


# --------------------------------------------------------------------------
# L3 命令
# --------------------------------------------------------------------------
def cmd_plan(args, spec):
    """O7：校验并载入执行计划。"""
    with open(args.plan_file, encoding="utf-8") as f:
        plan = json.load(f)
    ps = PlanState(args.workspace, spec)
    ok, errors = ps.load_plan(plan)
    if not ok:
        print("REJECT: 计划未通过 O7-plan-valid：")
        for x in errors:
            print(f"  - {x}")
        sys.exit(1)
    state = ps.load()
    print(f"OK: 计划 {plan['pipeline']} 已载入（O7 通过），"
          f"{len(plan['stages'])} stage，current={state['current']}")
    print(f"  plan-state: {ps.path}")


def _fanout_stage(ps, spec, stage_id=None):
    """O8：原子派发一个 stage 的全部任务。返回 (ok, info)。"""
    state = ps.load()
    plan = ps.read_plan()
    stage_id = stage_id or state["current"]
    stage = next((s for s in plan["stages"] if s["id"] == stage_id), None)
    if stage is None:
        return False, {"error": f"stage 不存在: {stage_id}"}
    sstate = state["stages"][stage_id]

    inherited = ps.done_artifacts_before(state, stage_id)
    envelopes = []
    problems = []
    for t in stage["tasks"]:
        if any(k in (t.get("task") or "") for k in HARDSTOP_KEYWORDS):
            problems.append(f"task {t['id']} 命中硬停关键词（合规/资金），整批不入队（O8 原子性）")
            continue
        env = {
            "id": f"{plan['pipeline']}-{stage_id}-{t['id']}",
            "from": spec.get("metaRole", "orchestrator"),
            "to": t["role"],
            "task": t["task"],
            "inputs": list(dict.fromkeys(list(t.get("inputs", [])) + inherited)),
            "artifacts": [],
            "gate": "O7-plan-valid",
            "status": "pending",
            "reason": "",
            "ts": now_iso(),
            "planRef": {"stage": stage_id, "task": t["id"]},
        }
        ok, errors = validate_envelope(env, spec)
        if not ok:
            problems.append(f"task {t['id']} 信封预检失败: {'; '.join(errors)}")
        else:
            envelopes.append(env)

    if problems:
        state["stages"][stage_id]["status"] = "blocked"
        state["history"].append(f"[fanout] stage {stage_id} 预检失败整批拒绝: {problems}")
        ps.save(state)
        return False, {"error": "fanout 预检失败（O8 原子性：整批不入队）",
                       "problems": problems, "enqueued": 0}

    enqueued = 0
    for env in envelopes:
        ok, msg = ps.handoff.append(env)
        tid = env["planRef"]["task"]
        state["stages"][stage_id]["tasks"][tid]["envelopeId"] = env["id"]
        state["stages"][stage_id]["tasks"][tid]["status"] = "pending"
        if ok:
            enqueued += 1  # duplicate 视为幂等成功，不计入
    state["stages"][stage_id]["status"] = "dispatched"
    state["history"].append(
        f"[fanout] stage {stage_id} 派发 {enqueued}/{len(stage['tasks'])} 条"
        f"（继承前序产物 {len(inherited)} 项）")
    ps.save(state)
    return True, {"stage": stage_id, "enqueued": enqueued,
                  "total": len(stage["tasks"]), "inheritedInputs": inherited,
                  "envelopes": [e["id"] for e in envelopes]}


def _scan_stage(ps, stage_id):
    """扫描队列，把 planRef 匹配的回写状态映射到任务。返回 (done_map, blocked_list)。"""
    queue = ps.handoff.load().get("queue", [])
    done, blocked = {}, []
    for e in queue:
        ref = e.get("planRef") or {}
        if ref.get("stage") != stage_id:
            continue
        tid = ref.get("task")
        if e["status"] == "done":
            done[tid] = e
        elif e["status"] in ("blocked", "needs_input"):
            blocked.append((tid, e["status"], e.get("reason", "")))
    return done, blocked


def _aggregate_stage(ps, spec, stage_id=None):
    """O9：聚合一个 stage。返回 (action, info)；action ∈ advanced|blocked|conflict|waiting。"""
    state = ps.load()
    plan = ps.read_plan()
    stage_id = stage_id or state["current"]
    if state.get("completed"):
        return "advanced", {"note": "计划已完成"}
    if stage_id is None:
        return "blocked", {"error": "无当前 stage"}
    stage = next((s for s in plan["stages"] if s["id"] == stage_id), None)
    if stage is None:
        return "blocked", {"error": f"stage 不存在: {stage_id}"}

    tasks = state["stages"][stage_id]["tasks"]
    done, blocked = _scan_stage(ps, stage_id)
    # 同步任务状态到 plan-state
    for tid in tasks:
        if tid in done:
            tasks[tid]["status"] = "done"
    for tid, st, reason in blocked:
        if tid in tasks:
            tasks[tid]["status"] = st

    if blocked:
        state["stages"][stage_id]["status"] = "blocked"
        state["history"].append(f"[aggregate] stage {stage_id} 存在未完成回写，停机待人工: {blocked}")
        ps.save(state)
        return "blocked", {"stage": stage_id, "blocked": blocked}

    missing = [tid for tid in tasks if tasks[tid]["status"] != "done"]
    if missing:
        got = len(tasks) - len(missing)
        return "waiting", {"stage": stage_id,
                           "progress": f"{got}/{len(tasks)} done",
                           "missing": missing}

    # 全 done：artifacts 冲突检测（同一路径出现在多个不同任务的产物中）
    policy = plan.get("conflictPolicy", spec.get("planPolicy", {}).get("conflictPolicy", "escalate-user"))
    seen = {}
    conflicts = []
    for tid, env in done.items():
        for p in env.get("artifacts", []):
            if p in seen and seen[p] != tid:
                conflicts.append({"path": p, "tasks": sorted({seen[p], tid})})
            seen[p] = tid
    if conflicts and policy == "escalate-user":
        env = make_envelope(spec, "聚合发现产物路径冲突，需人工裁决归属",
                            "user", spec.get("metaRole", "orchestrator"),
                            gate="O9-aggregate-consistent", status="needs_input",
                            reason=f"stage {stage_id} artifacts 冲突: {conflicts}")
        ps.handoff.append(env)
        state["stages"][stage_id]["status"] = "blocked"
        state["history"].append(f"[aggregate] stage {stage_id} 冲突升级 user: {conflicts}")
        ps.save(state)
        return "conflict", {"stage": stage_id, "conflicts": conflicts,
                            "escalated": env["id"]}

    # 推进
    state["stages"][stage_id]["status"] = "aggregated"
    order = [s["id"] for s in plan["stages"]]
    idx = order.index(stage_id)
    if idx + 1 < len(order):
        nxt = order[idx + 1]
        state["current"] = nxt
        state["stages"][nxt]["status"] = "ready"
        state["history"].append(f"[aggregate] stage {stage_id} 聚合通过，推进 {nxt}")
        ps.save(state)
        return "advanced", {"stage": stage_id, "next": nxt,
                            "artifacts": sum(len(e.get("artifacts", [])) for e in done.values())}
    state["completed"] = True
    state["current"] = None
    state["history"].append(f"[aggregate] stage {stage_id} 聚合通过，计划完成")
    ps.save(state)
    return "advanced", {"stage": stage_id, "next": None, "completed": True}


def cmd_fanout(args, spec):
    ps = PlanState(args.workspace, spec)
    if not ps.loaded():
        raise SystemExit("计划未载入，先执行 plan <workspace> <plan.json>")
    ok, info = _fanout_stage(ps, spec, args.stage)
    print(json.dumps({"ok": ok, **info}, ensure_ascii=False, indent=2))
    if not ok:
        sys.exit(1)


def cmd_aggregate(args, spec):
    ps = PlanState(args.workspace, spec)
    if not ps.loaded():
        raise SystemExit("计划未载入，先执行 plan <workspace> <plan.json>")
    action, info = _aggregate_stage(ps, spec, args.stage)
    print(json.dumps({"action": action, **info}, ensure_ascii=False, indent=2))


def cmd_run(args, spec):
    """自治调度循环：fanout → 聚合推进 → 直到停因（blocked/硬停/冲突/完成）。"""
    ps = PlanState(args.workspace, spec)
    if not ps.loaded():
        raise SystemExit("计划未载入，先执行 plan <workspace> <plan.json>")
    steps = 0
    while steps < args.max_steps:
        state = ps.load()
        if state.get("completed"):
            print(f"[run] step {steps}: 计划 {state['pipeline']} 已完成 ✅")
            return
        sid = state["current"]
        sstatus = state["stages"][sid]["status"]
        steps += 1
        if sstatus == "ready":
            ok, info = _fanout_stage(ps, spec, sid)
            if not ok:
                print(f"[run] step {steps}: fanout stage {sid} 失败，停机：{info.get('error')}")
                for p in info.get("problems", []):
                    print(f"    - {p}")
                return
            print(f"[run] step {steps}: fanout stage {sid} -> {info['enqueued']}/{info['total']} 条入队")
        elif sstatus == "dispatched":
            action, info = _aggregate_stage(ps, spec, sid)
            if action == "advanced":
                nxt = info.get("next")
                print(f"[run] step {steps}: stage {sid} 聚合通过 -> "
                      f"{'计划完成 ✅' if info.get('completed') else f'推进 {nxt}'}")
            elif action == "waiting":
                print(f"[run] step {steps}: stage {sid} 执行中（{info['progress']}），"
                      f"等待执行端 claim 完成后回写 done；停机让权。missing={info['missing']}")
                return
            else:  # blocked / conflict
                print(f"[run] step {steps}: stage {sid} {action}，停机待人工: {info}")
                return
        else:  # blocked
            print(f"[run] step {steps}: stage {sid} 状态 blocked，停机待人工介入")
            return
    print(f"[run] 达到 --max-steps={args.max_steps}，计划未完，继续 run 或手动推进")


def main():
    p = argparse.ArgumentParser(description="L2 多智能体编排器")
    sub = p.add_subparsers(dest="cmd", required=True)

    sp = sub.add_parser("init"); sp.add_argument("workspace"); sp.add_argument("--pipeline", default="feature-001"); sp.add_argument("--force", action="store_true"); sp.set_defaults(fn=cmd_init)
    sp = sub.add_parser("route"); sp.add_argument("text"); sp.set_defaults(fn=cmd_route)
    sp = sub.add_parser("dispatch"); sp.add_argument("workspace"); sp.add_argument("task"); sp.add_argument("--from", dest="from_role"); sp.add_argument("--input", action="append", default=[]); sp.add_argument("--dry-run", action="store_true"); sp.set_defaults(fn=cmd_dispatch)
    sp = sub.add_parser("claim"); sp.add_argument("workspace"); sp.add_argument("role"); sp.set_defaults(fn=cmd_claim)
    sp = sub.add_parser("list"); sp.add_argument("workspace"); sp.add_argument("--status"); sp.set_defaults(fn=cmd_list)
    sp = sub.add_parser("verify"); sp.add_argument("workspace"); sp.set_defaults(fn=cmd_verify)
    sp = sub.add_parser("plan"); sp.add_argument("workspace"); sp.add_argument("plan_file"); sp.set_defaults(fn=cmd_plan)
    sp = sub.add_parser("fanout"); sp.add_argument("workspace"); sp.add_argument("--stage"); sp.set_defaults(fn=cmd_fanout)
    sp = sub.add_parser("aggregate"); sp.add_argument("workspace"); sp.add_argument("--stage"); sp.set_defaults(fn=cmd_aggregate)
    sp = sub.add_parser("run"); sp.add_argument("workspace"); sp.add_argument("--max-steps", type=int, default=32); sp.set_defaults(fn=cmd_run)

    args = p.parse_args()
    spec = load_spec()
    args.fn(args, spec)


if __name__ == "__main__":
    main()
