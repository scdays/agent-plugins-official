# -*- coding: utf-8 -*-
"""Create a new plugin from _template and register it in both marketplace manifests."""
import os, sys, json, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = os.path.join(ROOT, "plugins", "_template")


def main(name):
    if not name or not name.replace("-", "").isalnum():
        raise SystemExit("usage: python tools/new_plugin.py <kebab-case-name>")
    target = os.path.join(ROOT, "plugins", name)
    if os.path.exists(target):
        raise SystemExit(f"already exists: {target}")
    shutil.copytree(TEMPLATE, target)
    for d, _, fs in os.walk(target):
        for fn in fs:
            if fn.endswith((".json", ".md")):
                p = os.path.join(d, fn)
                with open(p, encoding="utf-8") as f:
                    t = f.read()
                t = t.replace("my-plugin", name).replace("_skill_name_", name)
                t = t.replace("_agent_name_", name).replace("_style_name_", name)
                with open(p, "w", encoding="utf-8", newline="\n") as f:
                    f.write(t)
    entry = {"name": name, "source": f"./plugins/{name}", "description": "TODO: 一句话说明"}
    for rel in [".claude-plugin/marketplace.json", ".agents/plugins/marketplace.json"]:
        p = os.path.join(ROOT, rel)
        with open(p, encoding="utf-8") as f:
            m = json.load(f)
        if not any(x.get("name") == name for x in m["plugins"]):
            m["plugins"].append(entry)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            json.dump(m, f, ensure_ascii=False, indent=2)
            f.write("\n")
    print(f"created: plugins/{name}")
    print("next: fill in manifests, SKILL.md, then run tools/validate.py")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "")
