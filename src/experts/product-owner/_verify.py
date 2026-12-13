#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""product-owner 专家结构回归校验（随插件分发，自包含）。

merge 模式：校验 product-pm 中新增的职能化专家层，同时确认原有能力资产未被破坏。
"""
import os, re, json, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(HERE)
NAME = "product-owner"
STYLE = "product-manager"
GATE_PREFIX = "P"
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
    for fld in ("profession", "displayName", "categoryId", "outputStyles", "agents", "skillRefs"):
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

# merge-mode: original capability assets must survive (relocated under skills/product-owner)
chk(exists("skills/product-pm/SKILL.md"), "A5 入口技能保留")
asset_dir = os.path.join(ROOT, "skills", "product-pm", "assets")
n_assets = len([f for f in os.listdir(asset_dir) if f.endswith(".md")]) if os.path.isdir(asset_dir) else 0
chk(n_assets >= 10, f"A5 原有能力资产保留 >= 10（实际 {n_assets}）")
chk(exists("skills/product-pm/assets/avatar.png"), "A5 原有 avatar 保留")

scan = [os.path.join(ROOT, p) for p in (
    f"agents/{NAME}.md", f"output-styles/{STYLE}.md",
    "contracts/handoff-protocol.md", "contracts/routing-table.md")]
for r, _, fs in os.walk(os.path.join(ROOT, "skills")):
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
    if re.search(r"[A-Za-z]:\\|/Users/", read(rel)):
        hard.append(rel)
chk(not hard, "B2 人格无本机绝对路径硬编码" + ("；命中: " + ", ".join(hard) if hard else ""))

gates = re.findall(r"^\|\s*(" + GATE_PREFIX + r"\d+-[a-z-]+)\s*\|", persona, re.M)
chk(len(gates) >= 6, f"C1 验收门禁 >= 6（实际 {len(gates)}）")
chk(len(set(gates)) == len(gates), "C4 门禁 ID 唯一")

upgrade = re.findall(r"^\|\s*[^|]+\|\s*(senior-engineer|java-backend-engineer|delivery-orchestrator|用户)", persona, re.M)
chk(len(upgrade) >= 4, f"C2 升级条件 >= 4（实际 {len(upgrade)}）")
rt = read("contracts/routing-table.md")
chk("product-owner" in rt, "C3 路由表含本角色")

drills = read("drills/drill-cases.md")
n_drill = len(re.findall(r"^##\s+演练\s*\d+", drills, re.M))
chk(n_drill >= 5, f"C5 演练用例 >= 5（实际 {n_drill}）")

print(f"[{NAME}] PASS: {len(ok)}  FAIL: {len(bad)}")
for m in bad:
    print("  - FAIL", m)
sys.exit(1 if bad else 0)
