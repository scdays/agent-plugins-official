# -*- coding: utf-8 -*-
"""Validate the marketplace repo: manifests, plugin sources, components, asset paths."""
import os, sys, json, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ok, bad = [], []


def chk(cond, msg):
    (ok if cond else bad).append(msg)


def load(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return json.load(f)


def validate_manifest(rel, tag):
    try:
        m = load(rel)
    except Exception as e:
        chk(False, f"{tag}: cannot parse {rel} ({e})")
        return
    chk(isinstance(m.get("name"), str) and bool(m["name"]), f"{tag}: name")
    chk(isinstance(m.get("owner"), dict) and bool(m["owner"].get("name")), f"{tag}: owner.name")
    ps = m.get("plugins")
    chk(isinstance(ps, list) and len(ps) > 0, f"{tag}: plugins non-empty")
    if not isinstance(ps, list):
        return
    for p in ps:
        name = p.get("name", "?")
        src = p.get("source", "")
        chk(bool(name) and bool(src), f"{tag}: plugin {name} name/source")
        if not src:
            continue
        src = src.lstrip("./")
        base = os.path.join(ROOT, src)
        chk(os.path.isdir(base), f"{tag}: source dir exists -> {src}")
        if not os.path.isdir(base):
            continue
        claude_m = os.path.join(base, ".claude-plugin", "plugin.json")
        codex_m = os.path.join(base, "plugin.json")
        chk(os.path.isfile(claude_m), f"{tag}: {name} Claude manifest")
        chk(os.path.isfile(codex_m), f"{tag}: {name} Codex manifest")
        skills_dir = os.path.join(base, "skills")
        has_skill = False
        if os.path.isdir(skills_dir):
            for sd in os.listdir(skills_dir):
                if os.path.isfile(os.path.join(skills_dir, sd, "SKILL.md")):
                    has_skill = True
                    break
        chk(has_skill, f"{tag}: {name} at least one SKILL.md")
        # asset references must point to existing files
        for d, _, fs in os.walk(os.path.join(base, "skills")):
            for fn in fs:
                if fn != "SKILL.md":
                    continue
                fp = os.path.join(d, fn)
                with open(fp, encoding="utf-8") as f:
                    text = f.read()
                refs = re.findall(r"(?:\$\{CLAUDE_PLUGIN_ROOT\}/)?assets/[A-Za-z0-9_.-]+", text)
                for r in refs:
                    if r.startswith("${CLAUDE_PLUGIN_ROOT}/"):
                        target = os.path.join(base, r.replace("${CLAUDE_PLUGIN_ROOT}/", ""))
                    else:
                        target = os.path.join(d, r)
                    chk(os.path.exists(target), f"{tag}: asset resolves -> {r}")
        # professional structures: output-style, drills, self-verify (P1/P2)
        ostyles_dir = os.path.join(base, "output-styles")
        if os.path.isdir(ostyles_dir):
            for fn in os.listdir(ostyles_dir):
                if fn.endswith(".md"):
                    with open(os.path.join(ostyles_dir, fn), encoding="utf-8") as f:
                        txt = f.read()
                    chk(bool(re.search(r"^name:\s*\S+", txt, re.M)), f"{tag}: {name} output-style {fn} has name")
        drills_dir = os.path.join(base, "drills")
        if os.path.isdir(drills_dir):
            has_cases = any(f.endswith("drill-cases.md") for _, _, fs in os.walk(drills_dir) for f in fs)
            has_assert = any(f.endswith("assertions.md") for _, _, fs in os.walk(drills_dir) for f in fs)
            chk(has_cases, f"{tag}: {name} drills have case file")
            chk(has_assert, f"{tag}: {name} drills have assertion file")
        tools_dir = os.path.join(base, "tools")
        if os.path.isdir(tools_dir) and any(f.startswith("_verify_") and f.endswith(".py") for f in os.listdir(tools_dir)):
            chk(True, f"{tag}: {name} ships self-verify script")
        # function-role expert structures (Phase 0/1): four-question persona + contracts
        with open(claude_m, encoding="utf-8") as f:
            cm = json.load(f)
        if cm.get("expertType") == "agent" and "skillRefs" in cm:
            chk("profession" in cm and "categoryId" in cm, f"{tag}: {name} expert profession/category")
            # agent persona carries four questions
            agents = cm.get("agents") or []
            persona_ok = False
            for a in agents:
                ap = os.path.join(base, a.lstrip("./"))
                if os.path.isfile(ap):
                    with open(ap, encoding="utf-8") as f:
                        ptxt = f.read()
                    if all(s in ptxt for s in ("判断域", "验收标准", "升级条件", "AI 协作契约", "交接契约")):
                        persona_ok = True
            chk(persona_ok, f"{tag}: {name} expert persona four-questions")
            for c in cm.get("contracts", []):
                chk(os.path.isfile(os.path.join(base, c.lstrip("./"))), f"{tag}: {name} contract resolves -> {c}")
            for r in cm.get("skillRefs", []):
                src = r.get("source") if isinstance(r, dict) else None
                chk(bool(src), f"{tag}: {name} skillRef has source")


validate_manifest(".claude-plugin/marketplace.json", "claude")
validate_manifest(".agents/plugins/marketplace.json", "codex")

# standalone skills: one level only, SKILL.md required
sd = os.path.join(ROOT, "skills")
if os.path.isdir(sd):
    for d in sorted(os.listdir(sd)):
        if d.startswith("_"):
            continue
        p = os.path.join(sd, d, "SKILL.md")
        chk(os.path.isfile(p), f"standalone skill: {d}/SKILL.md")

print(f"PASS: {len(ok)}")
for m in ok:
    print("  +", m)
print(f"FAIL: {len(bad)}")
for m in bad:
    print("  -", m)
sys.exit(1 if bad else 0)
