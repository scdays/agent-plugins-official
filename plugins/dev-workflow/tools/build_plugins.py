# -*- coding: utf-8 -*-
"""Build distributable plugins from the claude-config single source of truth.

Source : D:/storage/ai/claude-config  (skills + rules + tools)
Output : D:/storage/ai/marketplace/plugins/<group>

Rules are copied into the plugin and path references are rewritten to
${CLAUDE_PLUGIN_ROOT}/... so the plugin is self-contained and machine-agnostic.
External data roots (WIKI_ROOT / PRODUCT_ROOT / WORK_ARCHIVE) stay as logical
names and are resolved at runtime — never rewritten.

Usage:
    python tools/build_plugins.py dev-workflow
    python tools/build_plugins.py wiki-studio
    python tools/build_plugins.py --all
"""
import os, re, sys, json, shutil

SRC_ROOT = "D:/storage/ai/claude-config"
OUT_ROOT = "D:/storage/ai/marketplace/plugins"
VAR = "${CLAUDE_PLUGIN_ROOT}"

GROUPS = {
    "dev-workflow": {
        "version": "1.0.0",
        "description": "开发工作流技能集：需求分析、方案设计、前后端开发、代码评审、重构、修复、发布、复盘与任务路由。规则与工具随插件自包含。",
        "skills": [
            "analyzing-requirements",
            "checking-dev-rules",
            "crafting-prompts",
            "designing-solutions",
            "developing-backend-services",
            "developing-frontend-applications",
            "developing-spring-starters",
            "fixing-bugs",
            "implementing-plans",
            "orchestrating-automated-development",
            "preparing-releases",
            "refactoring-code",
            "reporting-weekly",
            "reviewing-incidents",
            "routing-dev-tasks",
        ],
        "tags": ["development", "workflow", "code-review", "requirements"],
    },
    "wiki-studio": {
        "version": "1.0.0",
        "description": "个人知识库沉淀技能集：wiki 审计、PARA 分类、页面编译、知识蒸馏。运行时需配置 WIKI_ROOT 环境变量。",
        "skills": [
            "auditing-wiki",
            "classifying-para",
            "compiling-wiki-pages",
            "distilling-knowledge",
        ],
        "tags": ["wiki", "knowledge", "para", "notes"],
    },
}


def read(path):
    with open(path, "rb") as f:
        return f.read().decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def rewrite_paths(text):
    """Rewrite global rule/tool references to in-plugin paths. Idempotent."""
    # 1. fully-qualified home references first
    text = text.replace("~/.claude/rules/", f"{VAR}/rules/")
    text = text.replace("~/.claude/tools/", f"{VAR}/tools/")
    # 2. bare relative references, skipping ones already prefixed
    text = re.sub(r"(?<!\$)" + r"(?<!\})" + r"(?<![/\w])rules/", f"{VAR}/rules/", text)
    text = re.sub(r"(?<!\$)" + r"(?<!\})" + r"(?<![/\w])tools/", f"{VAR}/tools/", text)
    return text


def copy_source_tree(src_dir, dst_dir, exts):
    """Copy only selected extensions, preserving relative subdirectories."""
    count = 0
    for root, _, files in os.walk(src_dir):
        for fn in files:
            if not fn.endswith(exts):
                continue
            rel = os.path.relpath(os.path.join(root, fn), src_dir)
            target = os.path.join(dst_dir, rel)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            shutil.copyfile(os.path.join(root, fn), target)
            count += 1
    return count


def build(group):
    cfg = GROUPS[group]
    out = os.path.join(OUT_ROOT, group)
    if os.path.exists(out):
        shutil.rmtree(out)
    os.makedirs(out)

    # --- skills: copy + rewrite references ---
    built = []
    for name in cfg["skills"]:
        src = os.path.join(SRC_ROOT, "skills", name, "SKILL.md")
        if not os.path.isfile(src):
            raise SystemExit(f"missing source skill: {src}")
        text = rewrite_paths(read(src))
        write(os.path.join(out, "skills", name, "SKILL.md"), text)
        built.append(name)

    # --- rules + tools: copy verbatim (self-contained) ---
    rules_dir = os.path.join(SRC_ROOT, "rules")
    tools_dir = os.path.join(SRC_ROOT, "tools")
    n_rules = copy_source_tree(rules_dir, os.path.join(out, "rules"), (".md",))
    n_tools = copy_source_tree(tools_dir, os.path.join(out, "tools"), (".py",))

    # --- manifests: Claude + Codex ---
    claude_manifest = {
        "name": group,
        "version": cfg["version"],
        "description": cfg["description"],
    }
    write(os.path.join(out, ".claude-plugin", "plugin.json"),
          json.dumps(claude_manifest, ensure_ascii=False, indent=2) + "\n")

    codex_manifest = {
        "$schema": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
        "name": group,
        "version": cfg["version"],
        "description": cfg["description"],
        "keywords": cfg["tags"],
        "extensions": {
            "com.openai": {
                "interface": {
                    "displayName": group,
                    "category": "Developer Tools",
                }
            }
        },
    }
    write(os.path.join(out, "plugin.json"),
          json.dumps(codex_manifest, ensure_ascii=False, indent=2) + "\n")

    # --- register in both marketplace manifests ---
    entry = {
        "name": group,
        "source": f"./plugins/{group}",
        "description": cfg["description"],
    }
    market_roots = [
        os.path.join(os.path.dirname(OUT_ROOT), ".claude-plugin", "marketplace.json"),
        os.path.join(os.path.dirname(OUT_ROOT), ".agents", "plugins", "marketplace.json"),
    ]
    for mf in market_roots:
        with open(mf, encoding="utf-8") as f:
            m = json.load(f)
        m["plugins"] = [p for p in m["plugins"] if p.get("name") != group]
        m["plugins"].append(entry)
        with open(mf, "w", encoding="utf-8", newline="\n") as f:
            json.dump(m, f, ensure_ascii=False, indent=2)
            f.write("\n")

    # --- README for the plugin ---
    readme = f"""# {group}

{cfg['description']}

由 `claude-config/tools/build_plugins.py` 从事实源自动生成，请勿手工编辑本目录。
修改技能或规则后，在事实源改动并重跑构建：

```bash
cd D:\\storage\\ai\\claude-config
python tools/build_plugins.py {group}
```

## 组成

- `skills/`：{len(built)} 个技能（路径已改写为 `${{CLAUDE_PLUGIN_ROOT}}/...`）
- `rules/`：{n_rules} 个规则文件，随插件自包含
- `tools/`：{n_tools} 个工具脚本，随插件自包含
- `.claude-plugin/plugin.json` / `plugin.json`：Claude / Codex 双端清单

## 运行时变量

以下为外部数据根，按逻辑名引用，运行时解析（换机只改这些值）：

| 变量 | 指向 |
|---|---|
| `PRODUCT_ROOT` | `D:\\storage\\ai\\libraries\\AI Notes\\10-开发文档`（= `DOCS_ROOT`） |
| `WIKI_ROOT` | `D:\\storage\\ai\\libraries\\Personal Wiki` |
| `WORK_ARCHIVE` | `D:\\note\\vtc-docs`（只读回退） |

在 `CLAUDE.md` 或 shell profile 中定义为环境变量；插件本体零改动。

## 调用

安装后技能带命名空间：`/{group}:<skill-name>`，或描述需求让 description 自动命中。
"""
    write(os.path.join(out, "README.md"), readme)

    print(f"[{group}] built: {len(built)} skills, {n_rules} rules, {n_tools} tools")
    print(f"[{group}] output: {out}")
    return out


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args or args[0] == "--all":
        targets = list(GROUPS)
    else:
        targets = [a for a in args if a in GROUPS]
        if not targets:
            raise SystemExit(f"unknown group. choose from: {list(GROUPS)}")
    for g in targets:
        build(g)
