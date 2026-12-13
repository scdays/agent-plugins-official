# -*- coding: utf-8 -*-
"""L3 端到端实测：plan→fanout→claim/回写→aggregate→run 全链路 + 反例。"""
import json, os, subprocess, sys, tempfile

ENG = r"D:/storage/ai/claude-config/experts/orchestrator/orchestrator.py"
ok, bad = [], []

def chk(cond, msg):
    (ok if cond else bad).append(msg)
    print(("PASS " if cond else "FAIL ") + msg)

def run_cli(*args):
    r = subprocess.run([sys.executable, ENG, *args], capture_output=True, text=True)
    return r.returncode, r.stdout, r.stderr

def write(ws, rel, obj):
    p = os.path.join(ws, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
    return p

def queue(ws):
    with open(os.path.join(ws, ".agent-state", "handoff.json"), encoding="utf-8") as f:
        return json.load(f)["queue"]

def pstate(ws):
    with open(os.path.join(ws, ".agent-state", "plan-state.json"), encoding="utf-8") as f:
        return json.load(f)

def append_env(ws, env):
    q = queue(ws)
    q.append(env)
    with open(os.path.join(ws, ".agent-state", "handoff.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump({"version": 1, "pipeline": "feature-900", "roles": [], "queue": q,
                   "decisions": [], "updated": "2026-12-13T00:00:00+08:00"}, f, ensure_ascii=False, indent=2)

PLAN = {
    "version": 1,
    "pipeline": "feature-900",
    "stages": [
        {"id": "s1", "title": "澄清", "tasks": [
            {"id": "t1", "role": "product-owner", "task": "澄清订单需求并产出验收口径", "inputs": []}]},
        {"id": "s2", "title": "并行实现", "tasks": [
            {"id": "t2", "role": "java-backend-engineer", "task": "实现订单模块 A", "inputs": []},
            {"id": "t3", "role": "java-backend-engineer", "task": "实现库存模块 B", "inputs": []}]},
        {"id": "s3", "title": "交付", "tasks": [
            {"id": "t4", "role": "delivery-orchestrator", "task": "端到端集成交付", "inputs": []}]},
    ],
    "conflictPolicy": "escalate-user",
}

def env_done(env, artifacts, gate):
    return {"id": env["id"] + "-wb", "from": env["to"], "to": "orchestrator",
            "task": env["task"] + " 完成", "inputs": [], "artifacts": artifacts,
            "gate": gate, "status": "done", "reason": "",
            "ts": "2026-12-13T00:00:00+08:00", "planRef": env["planRef"]}

with tempfile.TemporaryDirectory() as ws:
    # 1. 初始化 + 载入计划
    run_cli("init", ws, "--pipeline", "feature-900")
    plan_path = write(ws, "demo-plan.json", PLAN)
    rc, out, _ = run_cli("plan", ws, plan_path)
    chk(rc == 0 and "O7 通过" in out, "T1 O7 计划载入")

    # 2. run: fanout s1
    rc, out, _ = run_cli("run", ws)
    chk(rc == 0 and "fanout stage s1" in out, "T2 run 自动 fanout s1")
    chk(len([e for e in queue(ws) if e["to"] == "product-owner"]) == 1, "T2 s1 信封入队")

    # 3. 执行端 claim + 回写 done（带 planRef）
    rc, out, _ = run_cli("claim", ws, "product-owner")
    claimed = json.loads(out)
    chk(claimed["planRef"] == {"stage": "s1", "task": "t1"}, "T3 claim 得到 s1/t1 且带 planRef")
    append_env(ws, env_done(claimed, ["docs/prd.md"], "P2-prd-signed"))

    # 4. run: 聚合 s1 -> 推进 s2
    rc, out, _ = run_cli("run", ws)
    chk(rc == 0 and "推进 s2" in out, "T4 聚合 s1 推进 s2")
    # s2 fanout 继承前序产物
    rc, out, _ = run_cli("run", ws)
    s2_envs = [e for e in queue(ws) if (e.get("planRef") or {}).get("stage") == "s2"]
    chk(rc == 0 and len(s2_envs) == 2, "T5 s2 并行 fanout 2 条")
    chk(all("docs/prd.md" in e["inputs"] for e in s2_envs), "T5 跨 stage 产物自动汇聚为 inputs")

    # 6. 幂等：重复 fanout
    rc, out, _ = run_cli("fanout", ws, "--stage", "s2")
    info = json.loads(out)
    chk(info["enqueued"] == 0 and info["total"] == 2, "T6 重复 fanout 幂等（enqueued=0）")
    chk(len([e for e in queue(ws) if (e.get("planRef") or {}).get("stage") == "s2"]) == 2,
        "T6 队列不重复增长")

    # 7. 双执行端并行回写
    append_env(ws, env_done(s2_envs[0], ["src/order-a.java"], "J2-code-passed"))
    append_env(ws, env_done(s2_envs[1], ["src/stock-b.java"], "J2-code-passed"))
    rc, out, _ = run_cli("run", ws)
    chk(rc == 0 and "推进 s3" in out, "T7 双任务全 done 聚合推进 s3")

    # 8. run: fanout s3；执行端完成；计划完成
    rc, out, _ = run_cli("run", ws)
    s3 = [e for e in queue(ws) if (e.get("planRef") or {}).get("stage") == "s3"]
    append_env(ws, env_done(s3[0], ["release/notes.md"], "DV2-e2e-passed"))
    rc, out, _ = run_cli("run", ws)
    chk(rc == 0 and "已完成" in out, "T8 run 自治循环完成计划")
    ps = pstate(ws)
    chk(ps["completed"] is True and ps["current"] is None, "T8 plan-state completed")

    # 9. verify 全量校验（含 planRef 一致性）
    rc, out, _ = run_cli("verify", ws)
    chk(rc == 0 and "全部合法" in out, "T9 verify 含 L3 一致性全过")

# 反例工作区
with tempfile.TemporaryDirectory() as ws:
    run_cli("init", ws, "--pipeline", "bad-001")
    # R1: O7 拒载 role=user
    bad_plan = dict(PLAN, pipeline="bad-001", stages=[
        {"id": "x1", "tasks": [{"id": "tx", "role": "user", "task": "直接派用户"}]}])
    p = write(ws, "bad.json", bad_plan)
    rc, out, _ = run_cli("plan", ws, p)
    chk(rc == 1 and "禁止计划直接派" in out, "R1 O7 拒绝计划直接派 user")
    # R2: O7 拒载重复 task id
    dup = dict(PLAN, pipeline="bad-002", stages=[
        {"id": "x1", "tasks": [{"id": "tt", "role": "product-owner", "task": "a"}]},
        {"id": "x2", "tasks": [{"id": "tt", "role": "product-owner", "task": "b"}]}])
    p = write(ws, "bad2.json", dup)
    rc, out, _ = run_cli("plan", ws, p)
    chk(rc == 1 and "task id 全局重复" in out, "R2 O7 拒绝重复 task id")
    # R3: O8 硬停整批拒绝
    hs = dict(PLAN, pipeline="bad-003", stages=[
        {"id": "x1", "tasks": [{"id": "ta", "role": "product-owner", "task": "梳理需求"},
                                {"id": "tb", "role": "senior-engineer", "task": "涉及资金合规的裁决"}]}])
    p = write(ws, "bad3.json", hs)
    run_cli("plan", ws, p)
    rc, out, _ = run_cli("fanout", ws)
    info = json.loads(out)
    chk(rc == 1 and info["enqueued"] == 0 and any("硬停" in x for x in info["problems"]),
        "R3 O8 硬停整批不入队")
    chk(pstate(ws)["stages"]["x1"]["status"] == "blocked", "R3 stage 转 blocked")
    # R4: O9 冲突 escalate-user
    cf = dict(PLAN, pipeline="bad-004", stages=[
        {"id": "y1", "tasks": [
            {"id": "ya", "role": "java-backend-engineer", "task": "实现模块"},
            {"id": "yb", "role": "senior-engineer", "task": "评审产出方案"}]}])
    p = write(ws, "bad4.json", cf)
    run_cli("plan", ws, p)
    run_cli("fanout", ws)
    q = [e for e in queue(ws) if (e.get("planRef") or {}).get("stage") == "y1"]
    append_env(ws, env_done(q[0], ["docs/plan.md"], "J2-code-passed"))
    append_env(ws, env_done(q[1], ["docs/plan.md"], "S2-design-passed"))
    rc, out, _ = run_cli("aggregate", ws)
    info = json.loads(out)
    chk(info["action"] == "conflict" and info["conflicts"][0]["path"] == "docs/plan.md",
        "R4 O9 同路径冲突检测")
    up = [e for e in queue(ws) if e["to"] == "user" and e["gate"] == "O9-aggregate-consistent"]
    chk(len(up) == 1 and up[0]["status"] == "needs_input", "R4 冲突升级 user 信封")
    # R5: planRef 篡改被 verify 发现
    append_env(ws, dict(env_done(q[0], ["x.md"], "J2-code-passed"),
                        id="forged-1", planRef={"stage": "y1", "task": "ghost"}))
    rc, out, _ = run_cli("verify", ws)
    chk(rc == 1 and "计划外" in out, "R5 verify 拒绝计划外 planRef")

print(f"\nL3 E2E  PASS: {len(ok)}  FAIL: {len(bad)}")
sys.exit(1 if bad else 0)
