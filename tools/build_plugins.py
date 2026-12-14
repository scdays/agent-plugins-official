# -*- coding: utf-8 -*-
"""Build distributable plugins from the in-repo single source of truth (src/).

Source : <repo>/src  (skills + rules + assets + drills + experts + tools)
Output : <repo>/plugins/<group>

Only rules actually referenced by a group's skills are copied; path references
are rewritten to ${CLAUDE_PLUGIN_ROOT}/... so the plugin is self-contained.
Project-only DOC_SPEC/CLAUDE.md dependencies are rewritten to bundled assets or
optional runtime inputs. External data roots (WIKI_ROOT / PRODUCT_ROOT /
WORK_ARCHIVE) stay as logical names and are resolved at runtime — never rewritten.

Usage (run from repo root):
    python tools/build_plugins.py dev-workflow
    python tools/build_plugins.py wiki-studio
    python tools/build_plugins.py --all
"""
import os, re, sys, json, shutil, unicodedata

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_ROOT = os.path.join(REPO_ROOT, "src")
OUT_ROOT = os.path.join(REPO_ROOT, "plugins")
VAR = "${CLAUDE_PLUGIN_ROOT}"

GROUPS = {
    "dev-workflow": {
        "version": "1.1.1",
        "output_style": "dev-workflow",
        "displayName": "开发工作流技能集",
        "description": "开发工作流技能集：需求分析、方案设计、前后端开发、代码评审、重构、修复、发布、复盘与任务路由。含工程师人格、量化评分卡、交付自检与回归演练，规则与工具随插件自包含。",
        "rules": [
            "universal/general-conduct.md",
            "universal/security-compliance.md",
            "universal/context-policy.md",
            "universal/general-coding.md",
            "workflow/documentation-convention.md",
            "workflow/code-review.md",
            "workflow/unit-testing.md",
            "workflow/release-deployment.md",
            "workflow/personal-wiki.md",
            "domain/java-backend.md",
            "domain/python-backend.md",
            "domain/vue-frontend.md",
            "framework/company-coding-standards.md",
            "framework/spore-ddd-layers.md",
        ],
        "prereq": "项目侧 `docs/DOC_SPEC.md` 与 `doclint.py` 不再是前置条件；B.10 / B.14 / E.4 最小骨架已随插件放在 `assets/doc-spec-quickref.md`。`project-context.md` 与项目 `CLAUDE.md` / `AGENTS.md` 仅作可选运行时输入。",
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
        "version": "1.1.0",
        "output_style": "wiki-studio",
        "displayName": "个人知识库沉淀技能集",
        "description": "个人知识库沉淀技能集：wiki 审计、PARA 分类、页面编译、知识蒸馏。含知识治理人格、优先级公式、可复用判定表与回归演练，运行时需配置 WIKI_ROOT 及规则前置文件。",
        "rules": [
            "workflow/personal-wiki.md",
            "workflow/documentation-convention.md",
        ],
        "prereq": "`WIKI_ROOT/90-规则/` 下的 `AGENTS.md`、`CONVENTION.md`、`写作规范.md`、`Diátaxis-四象限参考.md` 是运行时数据契约，需在 `WIKI_ROOT` 中预先存在；插件只分发边界规则，不分发这些页面。",
        "skills": [
            "auditing-wiki",
            "classifying-para",
            "compiling-wiki-pages",
            "distilling-knowledge",
        ],
        "tags": ["wiki", "knowledge", "para", "notes"],
    },
}

# Root README 资产总览表的展示文案（非 manifest 字段，集中维护）。
# 花名与版本由 GROUPS / EXPERTS 事实源在生成时读取，不在此重复。
# 顺序即表格行序。
ROOT_CATALOG = [
    ("product-pm", "资深产品经理：需求澄清、PRD、评审、资损检查",
     "`/product-pm:product-pm` · `/output-style product-pm:product-manager`"),
    ("dev-workflow", "研发共享技能库：15 技能 + 12 规则，各专家引用不复制",
     "`/dev-workflow:<skill>` · `/output-style dev-workflow`"),
    ("wiki-studio", "知识库治理：审计 / PARA / 编译 / 蒸馏",
     "`/wiki-studio:<skill>` · `/output-style wiki-studio`"),
    ("senior-engineer", "技术评审与质量把关：方案评分卡、代码审查、质量红线（S1–S6）",
     "`/senior-engineer:senior-engineer`"),
    ("java-backend-engineer", "Java 后端实现：事务 / 并发 / 兼容正确性（J1–J6）",
     "`/java-backend-engineer:java-backend-engineer`"),
    ("frontend-engineer", "前端实现：组件 / 状态 / 交互异常态（F1–F6）",
     "`/frontend-engineer:frontend-engineer`"),
    ("fullstack-dev-engineer", "小需求单人快速闭环（R1–R3），**不进编排路由**，产出过 S5 审查",
     "`/fullstack-dev-engineer:fullstack-dev-engineer`"),
    ("delivery-orchestrator", "端到端交付：集成、灰度发布、验收（DV1–DV6）",
     "`/delivery-orchestrator:delivery-orchestrator`"),
    ("orchestrator", "多智能体编排器（meta 岗）：确定性调度引擎 + L2/L3（O1–O9）",
     "引擎 CLI · `/output-style orchestrator`"),
]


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


def rewrite_external_refs(text, group):
    """Replace project-only DOC_SPEC/CLAUDE.md deps with bundled or optional inputs.

    Applied to both skills and rules at build time only; source skills keep
    working as global skills.
    """
    quickref = f"{VAR}/assets/doc-spec-quickref.md"
    is_dev = group == "dev-workflow"

    # rewrite_paths() may already have prefixed a project-only doclint.py ref;
    # normalize it back so the full-sentence replacement below can match.
    text = text.replace(f"{VAR}/tools/doclint.py", "tools/doclint.py")

    # Machine-specific project path must never ship inside a plugin.
    text = text.replace(
        "`DOC_SPEC.md` / `GLOSSARY.md` / `EXAMPLES.md` / `templates/` / `tools/doclint.py` 仍留在项目 `D:\\ai_project_workspace\\3.0\\docs\\DOC_SPEC\\`。",
        "`DOC_SPEC.md` / `GLOSSARY.md` / `EXAMPLES.md` / `templates/` / `tools/doclint.py` 属项目侧可选资产（项目 `docs/DOC_SPEC/`），不随插件分发。",
    )
    text = text.replace(
        "D:\\ai_project_workspace\\3.0\\docs\\DOC_SPEC\\",
        "项目侧 docs/DOC_SPEC/（可选，非本插件前置条件）",
    )
    text = text.replace(
        "项目全局理解读 project-context.md，不靠会话历史",
        "项目全局理解读 project-context.md（如存在，可选运行时输入），不靠会话历史",
    )
    text = text.replace(
        "技能正文里的 `docs/DOC_SPEC.md ...` 指规范章节编号（如 B.14、E.4），按上条位置解析，与 `DOCS_ROOT` 无关。",
        "插件内技能引用的 DOC_SPEC 章节以 `assets/doc-spec-quickref.md` 为准；项目侧完整 DOC_SPEC 仅作可选补充，与 `DOCS_ROOT` 无关。"
        if is_dev else
        "插件不分发 DOC_SPEC；项目侧规范若存在仅作可选补充，与 `DOCS_ROOT` 无关。",
    )
    text = text.replace(
        "行文唯一规范源：文档行文与各文种骨架以项目内 `docs/DOC_SPEC/DOC_SPEC.md` 为准（第 A 层全量生效；文种骨架按 B.14 本地化映射）；本约定只管落盘、流转、档案结构与行文分际。",
        "行文规范源：插件内 `assets/doc-spec-quickref.md` 给出必满足的最小骨架；项目内 DOC_SPEC 若存在可作补充。本约定只管落盘、流转、档案结构与行文分际。"
        if is_dev else
        "行文规范源：项目内 `docs/DOC_SPEC/DOC_SPEC.md` 若存在可作补充；本插件不分发该规范，本约定只管落盘、流转、档案结构与行文分际。",
    )

    if is_dev:
        # Collapse the whole doclint clause before generic section replacements.
        doclint_clause = (
            '执行 docs/DOC_SPEC.md E.4 自检（`py -3 <项目>\\docs\\DOC_SPEC\\tools\\doclint.py '
            '"<DOCS_ROOT>\\<工作线目录>\\01-需求分析.md"`）'
        )
        text = text.replace(
            doclint_clause,
            f"按 `{quickref}#E.4` 清单逐项核对（项目内若自带 doclint.py 可额外运行）",
        )
        for old, new in (
            ("按 `docs/DOC_SPEC.md`（B.8 与 B.14 的 03 行）", f"按 `{quickref}#B.14` 的 03/04 骨架"),
            ("按 docs/DOC_SPEC.md B.10", f"按 `{quickref}#B.10`"),
            ("docs/DOC_SPEC.md B.14", f"{quickref}#B.14"),
            ("docs/DOC_SPEC.md B.10", f"{quickref}#B.10"),
            ("docs/DOC_SPEC.md E.4", f"{quickref}#E.4"),
            ("DOC_SPEC E.4", f"{quickref}#E.4"),
            ("DOC_SPEC 门禁同一路径", "doc-spec-quickref.md 门禁同一路径"),
        ):
            text = text.replace(old, new)
        text = text.replace(
            "仓库 project-context.md（有则先读）",
            "仓库 project-context.md（如存在，作为可选运行时输入先读）",
        )
        text = text.replace(
            "`~/.claude/CLAUDE.md`（四库体系）",
            "`项目 CLAUDE.md / AGENTS.md`（如存在，可选运行时输入；不再依赖全局会话配置）",
        )
        text = text.replace(
            "或按项目 `CLAUDE.md` / `AGENTS.md`",
            "或按项目 `CLAUDE.md` / `AGENTS.md`（如存在，可选运行时输入）",
        )
    return text


RUNTIME_ROOT_NOTE = (
    "\n\n> **插件运行时根目录解析**（优先级从高到低）："
    "① 环境变量 `WIKI_ROOT` / `PRODUCT_ROOT` / `WORK_ARCHIVE`；"
    "② 上文定义值（本机默认）。换机只需设置环境变量，插件本体零改动。"
    "三条变量均为外部数据根，禁止写死进技能或随插件分发的数据。\n"
)


def rewrite_rule_roots(path, text):
    """For rule copies in the plugin, add runtime env-var resolution guidance.

    Keeps the original definition value as a fallback so skills still work
    when env vars are unset (the normal case on this machine). Only touches
    the two rule files that define the root variables.
    """
    base = os.path.basename(path)
    if base not in ("personal-wiki.md", "documentation-convention.md"):
        return text
    if "插件运行时根目录解析" in text:
        return text  # idempotent
    marker = "> **根目录变量**"
    if base == "personal-wiki.md" and marker in text:
        # insert note right after the root-variable definition paragraph
        idx = text.index(marker)
        end = text.index("\n", idx)
        return text[:end + 1] + RUNTIME_ROOT_NOTE + text[end + 1:]
    marker2 = "- `[DOCS-001]`"
    if base == "documentation-convention.md" and marker2 in text:
        idx = text.index(marker2)
        end = text.index("\n", text.index("\n", idx) + 1)  # end of 2-line def
        return text[:end + 1] + RUNTIME_ROOT_NOTE + text[end + 1:]
    return text


def copy_source_tree(src_dir, dst_dir, exts, names=None, rel_names=None, transform=None):
    """Copy selected files, preserving relative subdirectories.

    names: optional whitelist of exact filenames (e.g. tools/*.py).
    rel_names: optional whitelist of paths relative to src_dir (e.g. rules/**/*.md).
    transform: optional callable(rel_path, text) -> text applied to .md files.
    """
    count = 0
    for root, _, files in os.walk(src_dir):
        for fn in files:
            if not fn.endswith(exts):
                continue
            if names is not None and fn not in names:
                continue
            rel = os.path.relpath(os.path.join(root, fn), src_dir).replace("\\", "/")
            if rel_names is not None and rel not in rel_names:
                continue
            target = os.path.join(dst_dir, rel)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            if transform and fn.endswith(".md"):
                content = read(os.path.join(root, fn))
                write(target, transform(rel, content))
            else:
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
        text = rewrite_external_refs(rewrite_paths(read(src)), group)
        write(os.path.join(out, "skills", name, "SKILL.md"), text)
        built.append(name)

    # --- rules: only the subset actually referenced by this group's skills ---
    rules_dir = os.path.join(SRC_ROOT, "rules")
    n_rules = copy_source_tree(
        rules_dir, os.path.join(out, "rules"), (".md",),
        rel_names=set(cfg["rules"]),
        transform=lambda rel, txt: rewrite_external_refs(rewrite_paths(rewrite_rule_roots(rel, txt)), group),
    )

    # --- assets: templates/quickrefs that make the plugin self-contained ---
    src_assets = os.path.join(SRC_ROOT, "assets", group)
    n_assets = 0
    if os.path.isdir(src_assets):
        # output-style.md is a persona source: install it under output-styles/
        # rather than shipping it as a plain asset (avoid duplicate copy).
        n_assets = copy_source_tree(
            src_assets, os.path.join(out, "assets"), (".md",),
            names={f for f in os.listdir(src_assets)
                   if f.endswith(".md") and f != "output-style.md"},
        )

    # --- output-style: professional persona, installable via /output-style ---
    ostyle_src = os.path.join(src_assets, "output-style.md")
    n_ostyles = 0
    if os.path.isfile(ostyle_src):
        ostyle_name = cfg.get("output_style", group)
        write(os.path.join(out, "output-styles", f"{ostyle_name}.md"), read(ostyle_src))
        n_ostyles = 1

    # --- drills: scenario cases + assertion checklist (P2 regression) ---
    src_drills = os.path.join(SRC_ROOT, "drills", group)
    n_drills = 0
    if os.path.isdir(src_drills):
        n_drills = copy_source_tree(src_drills, os.path.join(out, "drills"), (".md",))

    # --- tools: only runtime tools actually referenced by skills ---
    # Maintenance scripts (build_plugins.py, sync-*, lint-naming.py) carry
    # machine-specific paths and are excluded from the distributable plugin.
    # The group's _verify_<group>.py ships so consumers can self-check.
    tools_dir = os.path.join(SRC_ROOT, "tools")
    n_tools = copy_source_tree(
        tools_dir, os.path.join(out, "tools"), (".py",),
        names={"check-fqn.py", "fix-fqn.py", f"_verify_{group}.py"},
    )

    # --- manifests: Claude + Codex ---
    claude_manifest = {
        "name": group,
        "version": cfg["version"],
        "description": cfg["description"],
    }
    ostyle_name = cfg.get("output_style", group)
    if n_ostyles:
        claude_manifest["outputStyles"] = [f"./output-styles/{ostyle_name}.md"]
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
                    "displayName": cfg["displayName"],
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
    readme = f"""# {cfg['displayName']}

**版本：{cfg['version']}**

{cfg['description']}

由 `tools/build_plugins.py` 从事实源 `src/` 自动生成，请勿手工编辑本目录。
修改技能或规则后，在事实源改动并重跑构建：

```bash
cd <本仓库根目录>
python tools/build_plugins.py {group}
```

## 组成

- `skills/`：{len(built)} 个技能（路径已改写为 `${{CLAUDE_PLUGIN_ROOT}}/...`）
- `rules/`：{n_rules} 个规则文件（按本组实际引用筛选），随插件自包含
- `assets/`：{str(n_assets) + ' 份模板 / 快查 / 决策资产，随插件自包含' if n_assets else '本组暂无'}
- `output-styles/`：{f'{ostyle_name} 人格（含身份边界 / 路由 / 交付标准 / 硬约束 / 出处）' if n_ostyles else '本组暂无'}
- `drills/`：{str(n_drills) + ' 份演练用例 + 断言清单（回归用）' if n_drills else '本组暂无'}
- `tools/`：{n_tools} 个工具脚本（含本组 `_verify_{group}.py` 自校验），随插件自包含
- `.claude-plugin/plugin.json` / `plugin.json`：Claude / Codex 双端清单

## 专业标准与自校验

插件不止给步骤，还给量化裁决与可证明的回归：
- 评分 / 判定 / 优先级等决策资产在 `assets/`，技能正文按锚点引用，改资产即改标准（单一事实源）。
- `output-styles/` 提供可切换人格：`/output-style {ostyle_name}`。
- `drills/` 给出真实会话演练用例与断言清单；构建后运行 `python tools/_verify_{group}.py` 做结构回归（0 FAIL 为通过），D 组行为演练需人工按 `drills/*/drill-cases.md` 执行。

## 前置数据契约（运行时）

{cfg['prereq']}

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
人格切换：`/output-style {ostyle_name}`（若本组提供）。结构自校验：`python tools/_verify_{group}.py`。
"""
    write(os.path.join(out, "README.md"), readme)

    print(f"[{group}] built: {len(built)} skills, {n_rules} rules, {n_assets} assets, "
          f"{n_ostyles} output-style, {n_drills} drills, {n_tools} tools")
    print(f"[{group}] output: {out}")
    return out


def _display_width(s):
    """终端显示宽度：中文/全角按 2 列算，用于表格列宽对齐。"""
    # 去掉 markdown 反引号不计宽（它们确实占 1 列，保留即可）
    return sum(2 if unicodedata.east_asian_width(c) in ("W", "F") else 1 for c in s)


def build_root_readme():
    """重建根目录 README 的「资产总览」表：花名/版本取自事实源，展示文案取自 ROOT_CATALOG。"""
    # 延迟导入，避免 build_experts 在模块顶层反向 import 本文件造成循环
    from build_experts import EXPERTS

    def lookup(name):
        if name in GROUPS:
            return GROUPS[name]["displayName"], GROUPS[name]["version"]
        for cfg in EXPERTS.values():
            if cfg["target"] == name:
                return cfg["displayName"]["zh"], cfg["version"]
        raise SystemExit(f"root catalog: unknown plugin {name}")

    header = ["插件", "版本", "花名", "一句话定位", "调用"]
    rows = []
    for name, tagline, invoke in ROOT_CATALOG:
        flower, version = lookup(name)
        rows.append([f"`{name}`", version, flower, tagline, invoke])

    widths = [_display_width(c) for c in header]
    for r in rows:
        for i, c in enumerate(r):
            widths[i] = max(widths[i], _display_width(c))

    def line(cells):
        return "| " + " | ".join(
            c + " " * (widths[i] - _display_width(c)) for i, c in enumerate(cells)
        ) + " |"

    table = [line(header), "| " + " | ".join("-" * w for w in widths) + " |"]
    table += [line(r) for r in rows]

    path = os.path.join(REPO_ROOT, "README.md")
    text = read(path)
    marker = "## 资产总览（9 插件）"
    i = text.find(marker)
    if i < 0:
        raise SystemExit("root README: 找不到资产总览标记，中止")
    # 表格从标记后第一个 '|' 开始，到下一个空行+加粗段落前结束
    start = text.find("\n|", i)
    end = text.find("\n\n**", start)
    if start < 0 or end < 0:
        raise SystemExit("root README: 找不到表格边界，中止")
    new_text = text[:start] + "\n" + "\n".join(table) + text[end:]
    write(path, new_text)
    print(f"[root] README 资产总览 rebuilt: {len(rows)} plugins, 花名统一为中文")
    return path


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
    if not args or args[0] == "--all":
        build_root_readme()
