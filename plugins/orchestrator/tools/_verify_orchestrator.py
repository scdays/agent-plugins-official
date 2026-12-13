#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""orchestrator 编排器回归校验（随插件分发，自包含）。

与业务岗 verify 不同，本脚本除静态结构外，还真实导入 orchestrator 引擎做功能冒烟：
路由匹配、信封硬约束、状态机幂等、routing-spec 与 routing-table 一致性。
从脚本自身位置推断插件根（tools/ 的上一级），不含本机绝对路径。
"""
import os, re, json, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(HERE)
NAME = "orchestrator"
ok, bad = [], []


def chk(cond, msg):
    (ok if cond else bad).append(msg)


def read(rel):
    p = os.path.join(ROOT, rel)
    if not os.path.isfile(p):
        return ""
    with open(p, encoding="utf-8-sig") as f:
        return f.read().replace("\r\n", "\n")


def exists(rel):
    return os.path.exists(os.path.join(ROOT, rel))


# ---------- A 组：结构与 manifest ----------
cm = read(".claude-plugin/plugin.json")
xm = read("plugin.json")
chk(bool(cm) and bool(xm), "A1 双 manifest 存在")
try:
    cv = json.loads(cm).get("version")
    xv = json.loads(xm).get("version")
    chk(cv and xv and cv == xv, f"A1 版本一致 ({cv}/{xv})")
    m = json.loads(cm)
    for fld in ("profession", "displayName", "categoryId", "outputStyles", "agents", "contracts"):
        chk(fld in m, f"A1 manifest 含字段 {fld}")
    chk(cv in read("README.md"), f"A1 README 含版本 {cv}")
except Exception as e:
    chk(False, f"A1 manifest 解析失败: {e}")

persona = read(f"agents/{NAME}.md")
chk(bool(re.search(r"^name:\s*\S+", persona, re.M)), "A2 agent 人格 frontmatter")
chk(bool(re.search(r"^profession:\s*\S+", persona, re.M)), "A2 profession 字段")
for sec in ("判断域", "验收标准", "升级条件", "AI 协作契约", "交接契约"):
    chk(sec in persona, f"A3 四问含「{sec}」")
chk(read(f"output-styles/{NAME}.md") == persona, "A5 output-style 与 agent 同源")

chk(exists("contracts/handoff-protocol.md"), "A4 交接契约存在")
chk(exists("contracts/routing-table.md"), "A4 路由表存在")
chk(exists("contracts/routing-spec.json"), "A4 机器路由规格存在")
chk(exists("tools/orchestrator.py"), "A6 编排器引擎随包分发")

# 无本机绝对路径硬编码
hard = []
for rel in (f"agents/{NAME}.md", f"output-styles/{NAME}.md", "tools/orchestrator.py"):
    t = read(rel)
    if re.search(r"[A-Za-z]:\\(?!n)|/Users/", t):
        hard.append(rel)
chk(not hard, "B2 人格与引擎无本机绝对路径硬编码" + ("；命中: " + ", ".join(hard) if hard else ""))

# O 门禁
gates = re.findall(r"^\|\s*(O\d+-[a-z-]+)\s*\|", persona, re.M)
chk(len(gates) >= 6, f"C7 O 门禁 >= 6（实际 {len(gates)}）")
chk(len(set(gates)) == len(gates), "C7 门禁 ID 唯一")

# persona 含 status 枚举硬约束（Phase 2 教训：约束必须进人格本体）
for token in ("四值枚举", "pending", "复合值", "发出方", "handoff 信封字段"):
    chk(token in persona, f"B7 人格含交接硬约束「{token}」")

# ---------- 导入引擎做功能冒烟 ----------
sys.path.insert(0, os.path.join(ROOT, "tools"))
try:
    import orchestrator as eng
    spec = eng.load_spec(os.path.join(ROOT, "contracts", "routing-spec.json"))
except Exception as e:
    chk(False, f"引擎导入/规格加载失败: {e}")
    spec = None
    eng = None

if eng and spec:
    # A 组：路由
    cases = [
        ("梳理登录需求并写PRD", "product-owner", False),
        ("Redis 还是本地缓存做技术选型方案对比", "senior-engineer", False),
        ("写 Spring 事务接口处理并发", "java-backend-engineer", False),
        ("前后端联调后部署上线排障", "delivery-orchestrator", False),
        ("涉及资金幂等和合规红线", "user", True),
        ("随便弄个东西", "product-owner", False),
    ]
    for text, want_role, want_hs in cases:
        r = eng.route(text, spec)
        chk(r["role"] == want_role and r["hardstop"] == want_hs,
            f"路由 「{text[:12]}」 -> {r['role']}(hs={r['hardstop']})，期望 {want_role}(hs={want_hs})")

    # B 组：信封硬约束
    base = {"id": "t1", "from": "senior-engineer", "to": "java-backend-engineer",
            "task": "t", "gate": "S1-min-spec", "status": "pending",
            "inputs": [], "artifacts": [], "ts": "2026-12-13T00:00:00+08:00"}
    bad_status = dict(base, status="transferred")
    bad_gate = dict(base, gate="J1-spec")
    bad_done = dict(base, status="done")
    bad_path = dict(base, inputs=["D:/secret/x.md"])
    good_o = dict(base, **{"from": "orchestrator", "to": "senior-engineer",
                           "gate": "O1-signal-matched"})
    chk(not eng.validate_envelope(bad_status, spec)[0], "B1 拒绝枚举外 status")
    chk(not eng.validate_envelope(bad_gate, spec)[0], "B2 拒绝跨岗 gate")
    chk(not eng.validate_envelope(bad_done, spec)[0], "B3 拒绝 done 无产物")
    chk(not eng.validate_envelope(bad_path, spec)[0], "B5 拒绝绝对路径")
    chk(eng.validate_envelope(good_o, spec)[0], "B6 合法编排器派发信封通过")

    # C 组：状态机 + 幂等（临时工作区）
    with tempfile.TemporaryDirectory() as ws:
        st = eng.HandoffState(ws, spec)
        state0 = st.load()
        chk(isinstance(state0.get("queue"), list), "C1 无状态文件时返回初始结构")
        env = eng.make_envelope(spec, "评审架构方案", "senior-engineer", "orchestrator",
                                gate="O1-signal-matched")
        ok1, m1 = st.append(env)
        ok2, m2 = st.append(dict(env))  # 同 id 重复
        chk(ok1 and not ok2 and "duplicate" in m2, f"C3 幂等去重（首次 {m1}，重复 {m2}）")
        chk(len(st.load()["queue"]) == 1, "C3 重复投递队列不增长")
        chk(len(st.pending_for("senior-engineer")) == 1, "C4 claim 过滤 pending")
        chk(len(st.pending_for("product-owner")) == 0, "C4 不返回他岗任务")

    # C6：routing-spec 与 routing-table 角色一致
    rt = read("contracts/routing-table.md")
    for role in spec["roles"].keys():
        chk(role in rt, f"C6 routing-table 含角色 {role}")
    chk(spec.get("metaRole") == "orchestrator", "C6 metaRole=orchestrator")

print(f"[{NAME}] PASS: {len(ok)}  FAIL: {len(bad)}")
for m in bad:
    print("  - FAIL", m)
sys.exit(1 if bad else 0)
