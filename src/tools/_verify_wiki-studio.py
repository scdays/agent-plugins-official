#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""wiki-studio 插件结构回归校验（随插件分发，自包含）。

从脚本自身位置推断插件根（tools/ 的上一级），不依赖任何本机绝对路径。
校验对应 drills/wiki-studio/assertions.md 的 A/B/C 组机械项；D 组为人工项，不在脚本内。

用法:
    python tools/_verify_wiki-studio.py          # 校验插件根（默认）
    python tools/_verify_wiki-studio.py <root>   # 指定插件根
退出码: 0 = 全 PASS；1 = 存在 FAIL。
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(HERE)

ok, bad, warn = [], [], []


def chk(cond, msg):
    (ok if cond else bad).append(msg)


def soft(cond, msg):
    (warn if not cond else ok).append(msg)


def read(rel):
    p = os.path.join(ROOT, rel)
    if not os.path.isfile(p):
        return ""
    with open(p, encoding="utf-8-sig") as f:
        return f.read().replace("\r\n", "\n")


def exists(rel):
    return os.path.exists(os.path.join(ROOT, rel))


# ---------- A 组：结构完整性 ----------
claude_m = read(".claude-plugin/plugin.json")
codex_m = read("plugin.json")
readme = read("README.md")
chk(bool(claude_m) and bool(codex_m), "A1 双 manifest 存在")
try:
    import json
    cv = json.loads(claude_m).get("version")
    xv = json.loads(codex_m).get("version")
    chk(cv and xv and cv == xv, f"A2 manifest 版本一致 ({cv}/{xv})")
    chk(bool(cv and cv in readme), f"A2 README 含版本 {cv}")
except Exception as e:
    chk(False, f"A2 manifest 解析失败: {e}")

skill_dir = os.path.join(ROOT, "skills")
skills = sorted(d for d in os.listdir(skill_dir)
                if os.path.isfile(os.path.join(skill_dir, d, "SKILL.md"))) if os.path.isdir(skill_dir) else []
chk(len(skills) == 4, f"A3 技能数 4（实际 {len(skills)}）")
for name in skills:
    txt = read(f"skills/{name}/SKILL.md")
    chk(bool(re.search(r"^name:\s*\S+", txt, re.M)) and bool(re.search(r"^description:\s*\S+", txt, re.M)),
        f"A3 frontmatter {name}")

rules_dir = os.path.join(ROOT, "rules")
rules = []
if os.path.isdir(rules_dir):
    for r, _, fs in os.walk(rules_dir):
        rules += [os.path.relpath(os.path.join(r, f), rules_dir).replace("\\", "/") for f in fs if f.endswith(".md")]
chk(len(rules) == 2, f"A4 规则数 2（实际 {len(rules)}）")
for expect in ("workflow/personal-wiki.md", "workflow/documentation-convention.md"):
    soft(expect in rules, f"A4 预期规则存在 {expect}")

ostyle = read("output-styles/wiki-studio.md")
chk(bool(ostyle) and bool(re.search(r"^name:\s*wiki-studio", ostyle, re.M)), "A5 output-style 存在且 name 正确")
for anchor in ("身份与边界", "开工第一步", "交付标准", "硬约束", "出处与方法论"):
    chk(anchor in ostyle, f"A5 output-style 含章节「{anchor}」")

# ---------- B 组：引用与数据契约 ----------
scan_files = []
for base in ("skills", "rules"):
    for r, _, fs in os.walk(os.path.join(ROOT, base)):
        scan_files += [os.path.join(r, f) for f in fs if f.endswith(".md")]
scan_files += [os.path.join(ROOT, "output-styles", "wiki-studio.md")]
dangling = []
for fp in scan_files:
    if not os.path.isfile(fp):
        continue
    with open(fp, encoding="utf-8-sig") as f:
        text = f.read().replace("\r\n", "\n")
    for ref in set(re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([A-Za-z0-9_./-]+)", text)):
        if not exists(ref):
            dangling.append(f"{os.path.relpath(fp, ROOT)} -> {ref}")
chk(not dangling, "B1 插件内引用全部可解析" + ("；悬空: " + "; ".join(dangling[:5]) if dangling else ""))

# B2 hard-coded paths: check executable files only (skills + persona).
# Rule files are definitional: they legitimately document machine defaults
# that are overridable by env vars (see RUNTIME_ROOT_NOTE).
hard_coded = []
exec_files = [os.path.join(skill_dir, d, "SKILL.md") for d in skills] + [os.path.join(ROOT, "output-styles", "wiki-studio.md")]
for fp in exec_files:
    if not os.path.isfile(fp):
        continue
    with open(fp, encoding="utf-8-sig") as f:
        text = f.read()
    if re.search(r"[A-Za-z]:\\|/Users/", text):
        hard_coded.append(os.path.relpath(fp, ROOT))
chk(not hard_coded, "B2 技能/人格无本机绝对路径硬编码" + ("；命中: " + ", ".join(hard_coded[:5]) if hard_coded else ""))

for var in ("WIKI_ROOT", "PRODUCT_ROOT", "WORK_ARCHIVE"):
    chk(var in readme, f"B3 README 含变量 {var}")
for prereq in ("AGENTS.md", "写作规范.md", "CONVENTION.md", "Diátaxis-四象限参考.md"):
    soft(prereq in readme, f"B4 前置数据契约列出 {prereq}")

# ---------- C 组：专业资产锚点 ----------
prio = read("assets/audit-priority.md")
chk("P = S × I × C" in prio or "P=S×I×C" in prio, "C1 优先级资产含 P = S × I × C 公式")
for kw in ("P0", "P1", "P2", "P3", "严重度"):
    chk(kw in prio, f"C1 优先级资产含「{kw}」")

criteria = read("assets/reusable-criteria.md")
for kw in ("跨项目", "去上下文", "可验证", "非过程", "已定稿", "不重复", "Diátaxis", "PARA"):
    chk(kw in criteria, f"C2 判定表含「{kw}」")

method = read("assets/methodology-sources.md")
for kw in ("Diátaxis", "PARA", "风险矩阵"):
    chk(kw in method, f"C3 出处资产含「{kw}」")

audit = read("skills/auditing-wiki/SKILL.md")
distill = read("skills/distilling-knowledge/SKILL.md")
chk("audit-priority.md" in audit, "C4 auditing-wiki 引用优先级公式")
chk("reusable-criteria.md" in distill, "C4 distilling-knowledge 引用判定表")
chk("audit-priority.md" in ostyle and "reusable-criteria.md" in ostyle, "C4 output-style 引用两者")

drills = read("drills/drill-cases.md")
n_drill = len(re.findall(r"^##\s+演练\s*\d+", drills, re.M))
chk(n_drill >= 4, f"C5 演练用例 >= 4（实际 {n_drill}）")

# ---------- 报告 ----------
print(f"[wiki-studio] PASS: {len(ok)}  FAIL: {len(bad)}  WARN: {len(warn)}")
for m in bad:
    print("  - FAIL", m)
for m in warn:
    print("  ~ WARN", m)
sys.exit(1 if bad else 0)
