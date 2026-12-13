# -*- coding: utf-8 -*-
"""Build function-role expert plugins from the in-repo single source of truth (src/).

Two build modes:
  - new   : generate a standalone expert plugin from scratch (senior-engineer)
  - merge : upgrade an existing hand-maintained plugin in place (product-owner -> sinan-pm),
            preserving all original assets; only add/update expert-layer files and
            merge professional fields into both manifests.

Source : <repo>/src/experts/<name>/  (+ src/experts/_shared/)
Output : <repo>/plugins/<target>

Experts use "reference, don't copy": skillRefs point at shared skills in
dev-workflow / sinan-pm; the expert layer carries persona (four questions),
contracts (handoff + routing), drills, and a self-verify script.

Usage:
    python tools/build_experts.py --all
    python tools/build_experts.py senior-engineer
    python tools/build_experts.py product-owner
"""
import os, sys, json, shutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_plugins import SRC_ROOT, OUT_ROOT, read, write  # noqa: E402

EXPERTS_ROOT = os.path.join(SRC_ROOT, "experts")
SHARED_ROOT = os.path.join(EXPERTS_ROOT, "_shared")
MARKET_ROOT = os.path.dirname(OUT_ROOT)

# name -> build spec. mode=new generates a fresh plugin; mode=merge upgrades in place.
EXPERTS = {
    "senior-engineer": {
        "mode": "new",
        "target": "senior-engineer",
        "version": "1.0.2",
        "description": "高级开发工程师（技术守门人）：技术取舍、架构裁决、质量红线与疑难攻坚。以四问人格守住质量门禁，按交接契约与多智能体流水线协作；技能引用共享库 dev-workflow，不复制实体。",
        "profession": {"zh": "高级开发工程师", "en": "Technical Steward"},
        "displayName": {"zh": "守门人", "en": "Gatekeeper"},
        "categoryId": "02-Engineering",
        "tags": ["engineering", "code-review", "architecture", "quality", "expert"],
        "skillRefs": [
            {"name": "designing-solutions", "source": "dev-workflow"},
            {"name": "fixing-bugs", "source": "dev-workflow"},
            {"name": "refactoring-code", "source": "dev-workflow"},
            {"name": "reviewing-incidents", "source": "dev-workflow"},
            {"name": "checking-dev-rules", "source": "dev-workflow"},
        ],
        "entrySkills": ["analyzing-requirements", "implementing-plans"],
        "outputStyle": "senior-engineer",
        "agentFile": "senior-engineer.md",
        "assets": ["solution-scorecard.md", "deliverable-check.md", "methodology-sources.md"],
    },
    "product-owner": {
        "mode": "merge",
        "target": "product-pm",
        "version": "1.24.0",
        "description": "司南（Compass）资深产品经理专家：需求梳理与澄清、用户故事与场景、原型思路、方案设计与对比、需求风险评估、15 段结构 PRD 撰写、多角色评审、资金幂等对账资损检查、数据合规与出稿自检。v1.20.0 升级为职能化专家（四问人格 + 交接契约，可接入多智能体流水线）；v1.22.0 迁并能力资产自包含；v1.23.0 包定名 product-pm；v1.24.0 技能定名 product-pm。",
        "profession": {"zh": "资深产品经理", "en": "Product Owner"},
        "displayName": {"zh": "司南", "en": "Compass"},
        "categoryId": "01-ProductDesign",
        "tags": ["product-manager", "prd", "requirements", "司南", "产品经理", "expert"],
        "skillName": "product-pm",
        "skillRefs": [
            {"name": "product-pm", "source": "product-pm"},
        ],
        "entrySkills": [],
        "outputStyle": "product-owner",
        "agentFile": "product-owner.md",
        "assets": [],
    },
    "java-backend-engineer": {
        "mode": "new",
        "target": "java-backend-engineer",
        "version": "1.0.2",
        "description": "Java 后端工程师（业务实现者）：Java/Spring 企业级后端服务、接口/领域/数据访问实现，事务、并发与兼容性正确性。以四问人格守 J1–J6 门禁，按交接契约与多智能体流水线协作；技能引用共享库 dev-workflow，不复制实体。",
        "profession": {"zh": "资深 Java 开发工程师", "en": "Senior Java Developer"},
        "displayName": {"zh": "匠人", "en": "Artisan"},
        "categoryId": "02-Engineering",
        "tags": ["java", "spring", "backend", "enterprise", "transaction", "expert"],
        "skillRefs": [
            {"name": "developing-spring-starters", "source": "dev-workflow"},
            {"name": "developing-backend-services", "source": "dev-workflow"},
            {"name": "fixing-bugs", "source": "dev-workflow"},
            {"name": "checking-dev-rules", "source": "dev-workflow"},
        ],
        "entrySkills": [],
        "outputStyle": "java-backend-engineer",
        "agentFile": "java-backend-engineer.md",
        "assets": ["solution-scorecard.md", "deliverable-check.md", "methodology-sources.md"],
    },
    "frontend-engineer": {
        "mode": "new",
        "target": "frontend-engineer",
        "version": "1.0.2",
        "description": "资深前端开发工程师（界匠，界面实现者）：Web 前端应用（Vue/React 等）页面与组件实现、状态管理、接口联调前端侧、交互与异常态完整性、前端构建与浏览器兼容。以四问人格守 F1–F6 门禁，按交接契约与多智能体流水线协作（可与 Java 后端同 stage 并行）；技能引用共享库 dev-workflow，不复制实体。",
        "profession": {"zh": "资深前端开发工程师", "en": "Senior Frontend Developer"},
        "displayName": {"zh": "界匠", "en": "Weaver"},
        "categoryId": "02-Engineering",
        "tags": ["frontend", "vue", "react", "component", "ux", "expert"],
        "skillRefs": [
            {"name": "developing-frontend-applications", "source": "dev-workflow"},
            {"name": "designing-solutions", "source": "dev-workflow"},
            {"name": "fixing-bugs", "source": "dev-workflow"},
            {"name": "checking-dev-rules", "source": "dev-workflow"},
        ],
        "entrySkills": [],
        "outputStyle": "frontend-engineer",
        "agentFile": "frontend-engineer.md",
        "assets": ["deliverable-check.md", "methodology-sources.md"],
    },
    "fullstack-dev-engineer": {
        "mode": "new",
        "target": "fullstack-dev-engineer",
        "version": "1.1.0",
        "description": "资深全栈开发工程师（快栈）：小需求（1-3 天、单人闭环、非生产/资金）单岗端到端快速实现，四要素开场、先检查后实现、实际运行证据；不进编排器路由，是多智能体体系之外的快速入口，产出进正式仓库前须过 senior-engineer 的 S5 审查。技能引用共享库 dev-workflow，不复制实体。",
        "profession": {"zh": "资深全栈开发工程师", "en": "Senior Fullstack Developer"},
        "displayName": {"zh": "快栈", "en": "Swift"},
        "categoryId": "02-Engineering",
        "tags": ["fullstack", "rapid", "prototype", "small-task", "expert"],
        "skillRefs": [
            {"name": "developing-frontend-applications", "source": "dev-workflow"},
            {"name": "developing-backend-services", "source": "dev-workflow"},
            {"name": "designing-solutions", "source": "dev-workflow"},
            {"name": "fixing-bugs", "source": "dev-workflow"},
            {"name": "checking-dev-rules", "source": "dev-workflow"},
        ],
        "entrySkills": [],
        "outputStyle": "fullstack-dev-engineer",
        "agentFile": "fullstack-dev-engineer.md",
        "assets": ["deliverable-check.md", "methodology-sources.md"],
    },
    "delivery-orchestrator": {
        "mode": "new",
        "target": "delivery-orchestrator",
        "version": "1.0.2",
        "description": "全栈交付工程师（交付编排者）：从需求到上线的端到端交付闭环、前后端集成、发布部署与运维排障，多任务分派与集成验收。以四问人格守 DV1–DV6 门禁，按交接契约与多智能体流水线协作；技能引用共享库 dev-workflow，不复制实体。",
        "profession": {"zh": "资深全栈交付工程师", "en": "Senior Delivery Orchestrator"},
        "displayName": {"zh": "舵手", "en": "Helm"},
        "categoryId": "02-Engineering",
        "tags": ["fullstack", "delivery", "devops", "integration", "orchestration", "expert"],
        "skillRefs": [
            {"name": "implementing-plans", "source": "dev-workflow"},
            {"name": "preparing-releases", "source": "dev-workflow"},
            {"name": "routing-dev-tasks", "source": "dev-workflow"},
            {"name": "reviewing-incidents", "source": "dev-workflow"},
            {"name": "analyzing-requirements", "source": "dev-workflow"},
        ],
        "entrySkills": [],
        "outputStyle": "delivery-orchestrator",
        "agentFile": "delivery-orchestrator.md",
        "assets": ["deliverable-check.md", "methodology-sources.md"],
    },
    "orchestrator": {
        "mode": "new",
        "target": "orchestrator",
        "version": "1.1.0",
        "description": "多智能体编排器（调度官）：L2 按路由表自动派发任务、维护 handoff 队列与状态机、硬停升级与幂等去重；L3 计划驱动并行自治（stage-linear fan-out/fan-in、原子派发、聚合冲突升级）。确定性调度 meta 角色，不做业务判断、不产出业务内容、不作为业务路由目标；含可运行引擎 orchestrator.py 与机器路由规格。",
        "profession": {"zh": "多智能体编排器", "en": "Orchestrator"},
        "displayName": {"zh": "调度官", "en": "Dispatcher"},
        "categoryId": "00-Orchestration",
        "tags": ["orchestration", "multi-agent", "routing", "state-machine", "handoff", "meta"],
        "skillRefs": [
            {"name": "routing-dev-tasks", "source": "dev-workflow"},
        ],
        "entrySkills": [],
        "outputStyle": "orchestrator",
        "agentFile": "orchestrator.md",
        "assets": ["methodology-sources.md"],
        "engine": "orchestrator.py",
    },
    "research-analyst": {
        "mode": "new",
        "target": "research-analyst",
        "version": "1.0.0",
        "description": "资深技术调研分析师（调研官）：技术选型、竞品对比、方案可行性调研——开场确认决策问题与产出形态（RA1），多源交叉验证、区分实测/官方/社区观点（RA2），结论可溯源、给推荐同时列反面依据（RA3）；不产代码、不写 PRD、不进编排器路由，调研决策留给用户；结论落地转 senior-engineer 方案设计、product-owner 需求转化或 fullstack-dev-engineer PoC。技能引用共享库 dev-workflow，不复制实体。",
        "profession": {"zh": "资深技术调研分析师", "en": "Senior Research Analyst"},
        "displayName": {"zh": "调研官", "en": "Scout"},
        "categoryId": "01-ProductDesign",
        "tags": ["research", "tech-selection", "competitive-analysis", "comparison", "expert"],
        "skillRefs": [
            {"name": "designing-solutions", "source": "dev-workflow"},
        ],
        "entrySkills": [],
        "outputStyle": "research-analyst",
        "agentFile": "research-analyst.md",
        "assets": ["methodology-sources.md"],
    },
}


def copy_md_dir(src, dst):
    n = 0
    if not os.path.isdir(src):
        return n
    for root, _, files in os.walk(src):
        for fn in files:
            if not fn.endswith(".md"):
                continue
            rel = os.path.relpath(os.path.join(root, fn), src).replace("\\", "/")
            target = os.path.join(dst, rel)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            shutil.copyfile(os.path.join(root, fn), target)
            n += 1
    return n


def copy_shared_contracts(out):
    os.makedirs(os.path.join(out, "contracts"), exist_ok=True)
    for fn in ("handoff-protocol.md", "routing-table.md", "routing-spec.json"):
        src = os.path.join(SHARED_ROOT, fn)
        if os.path.isfile(src):
            shutil.copyfile(src, os.path.join(out, "contracts", fn))


def install_engine(src_root, out, engine_fn):
    """Copy the orchestrator engine into tools/ (runtime executable, not a verify script)."""
    if not engine_fn:
        return None
    src = os.path.join(src_root, engine_fn)
    if not os.path.isfile(src):
        print(f"  ~ WARN engine missing: {src}")
        return None
    os.makedirs(os.path.join(out, "tools"), exist_ok=True)
    shutil.copyfile(src, os.path.join(out, "tools", engine_fn))
    return engine_fn


def copy_shared_assets(out, names, group="dev-workflow"):
    """Copy decision assets from an existing plugin into expert assets/."""
    if not names:
        return 0
    src_dir = os.path.join(OUT_ROOT, group, "assets")
    os.makedirs(os.path.join(out, "assets"), exist_ok=True)
    n = 0
    for fn in names:
        src = os.path.join(src_dir, fn)
        if os.path.isfile(src):
            shutil.copyfile(src, os.path.join(out, "assets", fn))
            n += 1
        else:
            print(f"  ~ WARN shared asset missing: {src}")
    return n


def install_verify(src_root, out, name):
    """Install _verify_<name>.py from a source dir; return installed filename."""
    src = os.path.join(src_root, "_verify.py")
    if not os.path.isfile(src):
        print(f"  ~ WARN verify script missing: {src}")
        return None
    os.makedirs(os.path.join(out, "tools"), exist_ok=True)
    fn = f"_verify_{name}.py"
    shutil.copyfile(src, os.path.join(out, "tools", fn))
    return fn


def ensure_entry_skill(out, name, cfg):
    """Create a thin entry SKILL.md that routes to shared skills (reference, not copy)."""
    skill_name = cfg.get("skillName", name)
    d = os.path.join(out, "skills", skill_name)
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, "SKILL.md")
    if os.path.isfile(path) and cfg["mode"] == "merge":
        return False  # never overwrite a hand-maintained skill in merge mode
    refs = "\n".join(
        f"- `/{r['source']}:{r['name']}` — 来自共享技能库 `{r['source']}`（本包引用，不复制实体）"
        for r in cfg["skillRefs"]
    )
    entry = "\n".join(f"- `/{name}:{e}`" for e in cfg["entrySkills"]) or "（无独立入口，按判断域路由）"
    text = f"""---
name: {skill_name}
description: {cfg['description']}
---

# {cfg['displayName']['zh']} · {skill_name} 技能入口

本技能是职能专家的**路由入口**，不复制共享技能实体。技能通过命名空间调用，实体留在来源包中，避免多份漂移。

## 调用的共享技能

{refs}

## 独立入口技能

{entry}

## 判断域与门禁

人格见 `${{CLAUDE_PLUGIN_ROOT}}/output-styles/{cfg['outputStyle']}.md`（四问结构）；门禁 ID 与升级条件见同文件的「验收标准」「升级条件」两节。多智能体交接格式见 `${{CLAUDE_PLUGIN_ROOT}}/contracts/handoff-protocol.md`，路由表见 `${{CLAUDE_PLUGIN_ROOT}}/contracts/routing-table.md`。
"""
    write(path, text)
    return True


def merge_manifest(path, cfg, name, verify_fn):
    """Merge professional fields into an existing manifest (idempotent)."""
    with open(path, encoding="utf-8") as f:
        m = json.load(f)
    m["name"] = cfg["target"]
    m["version"] = cfg["version"]
    m["profession"] = cfg["profession"]
    m["displayName"] = cfg["displayName"]
    m["categoryId"] = cfg["categoryId"]
    m["expertType"] = "agent"
    m["agentName"] = name
    m["outputStyles"] = [f"./output-styles/{cfg['outputStyle']}.md"]
    m["agents"] = [f"./agents/{cfg['agentFile']}"]
    m["skillRefs"] = cfg["skillRefs"]
    m["contracts"] = [
        "./contracts/handoff-protocol.md",
        "./contracts/routing-table.md",
    ]
    m["drills"] = "./drills/drill-cases.md"
    if verify_fn:
        m["selfVerify"] = f"./tools/{verify_fn}"
    if cfg.get("engine"):
        m["runtimeEngine"] = f"./tools/{cfg['engine']}"
        m["routingSpec"] = "./contracts/routing-spec.json"
    m["description"] = cfg["description"]
    tags = list(dict.fromkeys(list(m.get("keywords", [])) + cfg["tags"]))
    m["keywords"] = tags
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(m, f, ensure_ascii=False, indent=2)
        f.write("\n")


def new_manifest(cfg, name, verify_fn):
    m = {
        "name": cfg["target"],
        "version": cfg["version"],
        "description": cfg["description"],
        "expertType": "agent",
        "agentName": name,
        "profession": cfg["profession"],
        "displayName": cfg["displayName"],
        "categoryId": cfg["categoryId"],
        "outputStyles": [f"./output-styles/{cfg['outputStyle']}.md"],
        "agents": [f"./agents/{cfg['agentFile']}"],
        "skills": [f"./skills/{name}"],
        "skillRefs": cfg["skillRefs"],
        "contracts": ["./contracts/handoff-protocol.md", "./contracts/routing-table.md"],
        "drills": "./drills/drill-cases.md",
        "keywords": cfg["tags"],
    }
    if verify_fn:
        m["selfVerify"] = f"./tools/{verify_fn}"
    if cfg.get("engine"):
        m["runtimeEngine"] = f"./tools/{cfg['engine']}"
        m["routingSpec"] = "./contracts/routing-spec.json"
    return m


def new_codex_manifest(cfg, name):
    return {
        "$schema": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
        "name": cfg["target"],
        "version": cfg["version"],
        "description": cfg["description"],
        "keywords": cfg["tags"],
        "profession": cfg["profession"],
        "displayName": cfg["displayName"],
        "categoryId": cfg["categoryId"],
        "extensions": {
            "com.openai": {
                "interface": {
                    "displayName": f"{cfg['displayName']['zh']} · {cfg['profession']['zh']}",
                    "category": "Developer Tools" if cfg["categoryId"].startswith("02") else "Productivity",
                }
            }
        },
    }


def register_market(cfg):
    entry = {
        "name": cfg["target"],
        "source": f"./plugins/{cfg['target']}",
        "description": cfg["description"],
    }
    for rel in (".claude-plugin/marketplace.json", ".agents/plugins/marketplace.json"):
        path = os.path.join(MARKET_ROOT, rel)
        with open(path, encoding="utf-8") as f:
            m = json.load(f)
        m["plugins"] = [p for p in m["plugins"] if p.get("name") != cfg["target"]]
        m["plugins"].append(entry)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(m, f, ensure_ascii=False, indent=2)
            f.write("\n")


def write_expert_readme(out, name, cfg, verify_fn):
    mode_note = (
        "本包由司南专家包（原 `sinan-pm`）演进而来：能力资产自包含（`skills/product-pm/assets/`），叠加职能化专家层，包与技能均定名 `product-pm`。"
        if cfg["mode"] == "merge" else
        "本包为**新建职能专家**：人格与契约自包含，技能通过 `skillRefs` 引用共享库，不复制实体。"
    )
    refs = "\n".join(f"- `/{r['source']}:{r['name']}`" for r in cfg["skillRefs"])
    readme = f"""# {cfg['displayName']['zh']} · {cfg['profession']['zh']}

**版本：{cfg['version']}**

{cfg['description']}

由 `tools/build_experts.py` 从事实源 `src/experts/` 自动生成，请勿手工编辑本目录（merge 模式的原有资产除外）。
{mode_note}

## 组成

- `agents/{cfg['agentFile']}`：Agent 人格定义（四问结构）。
- `output-styles/{cfg['outputStyle']}.md`：可切换人格，`/output-style {cfg['outputStyle']}`。
- `contracts/`：交接契约（handoff 信封 + 路由表），多智能体预埋。
- `drills/`：演练用例与断言清单；`tools/{verify_fn or '_verify_*.py'}`：结构自校验。
- `assets/`：量化门禁资产（评分卡 / 自检 / 出处）。
- 双 manifest：Claude `.claude-plugin/plugin.json` + Codex `plugin.json`，含 `profession` / `displayName` / `categoryId` 职能字段。

## 引用的共享技能（不复制）

{refs}

## 四问人格

1. **判断域**：对什么结果负责，与哪些角色不重叠。
2. **验收标准**：可断言的门禁 ID（见人格文件表格）。
3. **升级条件**：触发转交的条件与目标角色，编排器路由表数据源。
4. **AI 协作契约**：AI 做什么、本岗保留什么判断、哪些不得外包。
5. **交接契约**：handoff.json 信封格式（单岗运行无副作用）。

## 自校验

```bash
cd <plugin-root> && python tools/{verify_fn or '_verify_<name>.py'}
```
退出码 0 = 结构校验全过；D 组行为断言需按 `drills/drill-cases.md` 在真实会话人工执行。
"""
    write(os.path.join(out, "README.md"), readme)


def build_expert(name):
    cfg = EXPERTS[name]
    src = os.path.join(EXPERTS_ROOT, name)
    out = os.path.join(OUT_ROOT, cfg["target"])

    if cfg["mode"] == "new":
        if os.path.exists(out):
            shutil.rmtree(out)
        os.makedirs(out)
        # skill entry (reference, not copy)
        ensure_entry_skill(out, name, cfg)
    else:
        if not os.path.isdir(out):
            raise SystemExit(f"merge target missing: {out}")
        ensure_entry_skill(out, name, cfg)

    # persona: agent + output-style (same source, two install points)
    persona = read(os.path.join(src, "persona.md"))
    os.makedirs(os.path.join(out, "agents"), exist_ok=True)
    os.makedirs(os.path.join(out, "output-styles"), exist_ok=True)
    write(os.path.join(out, "agents", cfg["agentFile"]), persona)
    write(os.path.join(out, "output-styles", f"{cfg['outputStyle']}.md"), persona)

    # shared contracts (single source of truth)
    copy_shared_contracts(out)

    # drills
    n_drills = copy_md_dir(os.path.join(src, "drills"), os.path.join(out, "drills"))

    # verify script
    verify_fn = install_verify(src, out, name)

    # runtime engine (orchestrator only)
    engine_fn = install_engine(src, out, cfg.get("engine"))

    # decision assets
    n_assets = copy_shared_assets(out, cfg["assets"], group="dev-workflow")

    # manifests
    claude_m = os.path.join(out, ".claude-plugin", "plugin.json")
    codex_m = os.path.join(out, "plugin.json")
    os.makedirs(os.path.dirname(claude_m), exist_ok=True)
    if cfg["mode"] == "new":
        with open(claude_m, "w", encoding="utf-8", newline="\n") as f:
            json.dump(new_manifest(cfg, name, verify_fn), f, ensure_ascii=False, indent=2)
            f.write("\n")
        with open(codex_m, "w", encoding="utf-8", newline="\n") as f:
            json.dump(new_codex_manifest(cfg, name), f, ensure_ascii=False, indent=2)
            f.write("\n")
    else:
        merge_manifest(claude_m, cfg, name, verify_fn)
        merge_manifest(codex_m, cfg, name, verify_fn)

    register_market(cfg)
    write_expert_readme(out, name, cfg, verify_fn)

    print(f"[{name}->{cfg['target']}] mode={cfg['mode']} built: {n_drills} drills, "
          f"{n_assets} assets, verify={verify_fn or '-'}, engine={engine_fn or '-'}")
    print(f"[{name}] output: {out}")


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args or args[0] == "--all":
        targets = list(EXPERTS)
    else:
        targets = [a for a in args if a in EXPERTS]
        if not targets:
            raise SystemExit(f"unknown expert. choose from: {list(EXPERTS)}")
    for e in targets:
        build_expert(e)
