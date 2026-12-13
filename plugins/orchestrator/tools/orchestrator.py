#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""L2 编排器引擎：按路由表自动派发任务的确定性状态机。

职责边界（重要）：
  本引擎只做「确定性调度」——信号匹配、角色路由、信封校验、状态机流转，
  不替任何业务专家做智力判断。它把任务派给目标角色后，由外层 Agent 运行时
  （或人工）取走执行，再按 handoff 协议回写结果。引擎不生成业务内容。

数据契约：
  - 路由规格：routing-spec.json（机器可读，与 routing-table.md 同源）
  - 共享状态：<workspace>/.agent-state/handoff.json（append-only 队列）
  - 信封硬约束：status 四值枚举、gate=发出方门禁、幂等 id、必填字段

纯标准库实现，无第三方依赖；所有路径相对工作区或脚本位置，不含本机绝对路径。

CLI:
  python orchestrator.py init <workspace> [--pipeline ID]
  python orchestrator.py route  "<任务信号文本>"
  python orchestrator.py dispatch <workspace> "<任务>" [--from ROLE] [--input PATH ...] [--dry-run]
  python orchestrator.py claim   <workspace> <role>
  python orchestrator.py list    <workspace> [--status pending]
  python orchestrator.py step    <workspace>            # 处理队首一条 pending（路由演示）
  python orchestrator.py verify  <workspace>            # 全量状态机校验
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
}
STATUS_ENUM = ["pending", "done", "blocked", "needs_input"]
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
    for eid, errors in bad:
        for x in errors:
            print(f"  - FAIL {eid}: {x}")
    sys.exit(1 if bad else 0)


def main():
    p = argparse.ArgumentParser(description="L2 多智能体编排器")
    sub = p.add_subparsers(dest="cmd", required=True)

    sp = sub.add_parser("init"); sp.add_argument("workspace"); sp.add_argument("--pipeline", default="feature-001"); sp.add_argument("--force", action="store_true"); sp.set_defaults(fn=cmd_init)
    sp = sub.add_parser("route"); sp.add_argument("text"); sp.set_defaults(fn=cmd_route)
    sp = sub.add_parser("dispatch"); sp.add_argument("workspace"); sp.add_argument("task"); sp.add_argument("--from", dest="from_role"); sp.add_argument("--input", action="append", default=[]); sp.add_argument("--dry-run", action="store_true"); sp.set_defaults(fn=cmd_dispatch)
    sp = sub.add_parser("claim"); sp.add_argument("workspace"); sp.add_argument("role"); sp.set_defaults(fn=cmd_claim)
    sp = sub.add_parser("list"); sp.add_argument("workspace"); sp.add_argument("--status"); sp.set_defaults(fn=cmd_list)
    sp = sub.add_parser("verify"); sp.add_argument("workspace"); sp.set_defaults(fn=cmd_verify)

    args = p.parse_args()
    spec = load_spec()
    args.fn(args, spec)


if __name__ == "__main__":
    main()
