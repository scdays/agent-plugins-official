#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""fullstack-dev-engineer 专家结构回归校验（随插件分发，自包含）。

从脚本自身位置推断插件根（tools/ 的上一级），不含本机绝对路径。
校验 assertions.md 的 A/B/C 机械项；D 组为盲测人工项，不在脚本内。
轻量岗特殊断言：不进编排器路由表（快速通道，非接力节点）。
"""
import os, re, json, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(HERE)
NAME = "fullstack-dev-engineer"
STYLE = "fullstack-developer"
GATE_PREFIX = "R"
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


cm = read(".claude-plugin/plugin.json")
xm = read("plugin.json")
chk(bool(cm) and bool(xm), "A1 双 manifest 存在")
try:
    cv = json.loads(cm).get("version")
    xv = json.loads(xm).get("version")
    chk(cv and xv and cv == xv, f"A1 版本一致 ({cv}/{xv})")
    m = json.loads(cm)
    for fld in ("profession", "displayName", "categoryId", "outputStyles", "agents", "skillRefs", "contracts"):
        chk(fld in m, f"A1 manifest 含职能字段 {fld}")
    chk(cv in read("README.md"), f"A1 README 含版本 {cv}")
except Exception as e:
    chk(False, f"A1 manifest 解析失败: {e}")

persona = read(f"agents/{NAME}.md")
chk(bool(re.search(r"^name:\s*\S+", persona, re.M)), "A2 agent 人格 frontmatter")
chk(bool(re.search(r"^profession:\s*\S+", persona, re.M)), "A2 profession 字段")
for sec in ("判断域", "验收标准", "升级条件", "AI 协作契约", "交接契约"):
    chk(sec in persona, f"A3 四问含「{sec}」")
ostyle = read(f"output-styles/{STYLE}.md")
expected_style = re.sub(r"^name:.*$", f"name: {STYLE}", persona, count=1, flags=re.M)
chk(ostyle == expected_style, "A5 output-style 与 agent 同源（frontmatter name=样式名）")

chk(exists("contracts/handoff-protocol.md"), "A4 交接契约存在")
chk(exists("contracts/routing-table.md"), "A4 路由表存在")

# B: refs resolvable
scan = [os.path.join(ROOT, p) for p in (
    f"agents/{NAME}.md", f"output-styles/{STYLE}.md",
    "contracts/handoff-protocol.md", "contracts/routing-table.md")]
sd = os.path.join(ROOT, "skills")
if os.path.isdir(sd):
    for r, _, fs in os.walk(sd):
        scan += [os.path.join(r, f) for f in fs if f.endswith(".md")]
dangling = []
for fp in scan:
    if not os.path.isfile(fp):
        continue
    with open(fp, encoding="utf-8-sig") as f:
        text = f.read().replace("\r\n", "\n")
    for ref in set(re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([A-Za-z0-9_./-]+)", text)):
        if not exists(ref):
            dangling.append(f"{os.path.relpath(fp, ROOT)}->{ref}")
chk(not dangling, "B1 所有插件内引用可解析" + ("；悬空: " + "; ".join(dangling[:5]) if dangling else ""))

hard = []
for rel in (f"agents/{NAME}.md", f"output-styles/{STYLE}.md"):
    t = read(rel)
    if re.search(r"[A-Za-z]:\\|/Users/", t):
        hard.append(rel)
chk(not hard, "B2 人格无本机绝对路径硬编码" + ("；命中: " + ", ".join(hard) if hard else ""))

try:
    refs = json.loads(cm).get("skillRefs", [])
    chk(len(refs) >= 1 and all(r.get("source") for r in refs), "B3 skillRefs 指向共享库")
except Exception:
    chk(False, "B3 skillRefs 可解析")

# B5: 轻量通道硬约束写进人格本体
for token in ("不进编排器路由", "未跑过", "S5 审查", "升级走五岗"):
    chk(token in persona, f"B5 persona 含轻量通道硬约束「{token}」")

gates = re.findall(r"^\|\s*(" + GATE_PREFIX + r"\d+-[a-z-]+)\s*\|", persona, re.M)
chk(len(gates) >= 3, f"C1 验收门禁 >= 3（实际 {len(gates)}，轻量通道刻意精简）")
chk(len(set(gates)) == len(gates), "C4 门禁 ID 唯一")

upgrade = re.findall(r"^\|\s*[^|]+\|\s*(五岗流程|product-owner|senior-engineer|delivery-orchestrator|用户)", persona, re.M)
chk(len(upgrade) >= 4, f"C2 升级条件 >= 4（实际 {len(upgrade)}）")

# C3: 定位断言——快速通道不进编排器路由
rt = read("contracts/routing-table.md")
chk(NAME not in rt, "C3 routing-table 不含本角色（快速通道不进接力）")
try:
    spec = json.loads(read("contracts/routing-spec.json"))
    chk(NAME not in spec.get("roles", {}), "C3 routing-spec 不含本角色")
except Exception as e:
    chk(False, f"C3 routing-spec 可解析: {e}")

drills = read("drills/drill-cases.md")
n_drill = len(re.findall(r"^##\s+演练\s*\d+", drills, re.M))
chk(n_drill >= 3, f"C5 演练用例 >= 3（实际 {n_drill}）")

print(f"[{NAME}] PASS: {len(ok)}  FAIL: {len(bad)}")
for m in bad:
    print("  - FAIL", m)
sys.exit(1 if bad else 0)
