# AI 资产私有仓库（Marketplace）

> 面向 **发布与分发** 的私有仓库：存放经过打磨的 Claude Code / Codex 插件与技能，用标准 marketplace 清单统一管理、开关与版本。`product-pm` 实体在本仓库（product-pm专家包）；`dev-workflow` / `wiki-studio` 由 `claude-config` 构建生成，不在本目录手工改。

## 文档导航

| 文档 | 内容 | 什么时候读 |
|---|---|---|
| [`docs/接入速查.md`](docs/接入速查.md) | 团队版一页纸接入：选路径 → 装上 → 验证 → 调用速查 → 高频坑 | 发给新同事、快速上手时 |
| [`docs/安装手册.md`](docs/安装手册.md) | 9 插件安装（本地 / GitHub 两路径）、多端接入（Claude Code / Codex / 其他 Agent 工具散装接入）、认证、验证清单、排障表 | 首次安装、换机、接入新工具、更新出问题时 |
| [`docs/使用指南.md`](docs/使用指南.md) | 三种使用姿势、九个插件的角色定位、多智能体 L0→L3 协作、交接信封速查 | 装好之后、不知道找谁时 |
| [`docs/场景提示词示例.md`](docs/场景提示词示例.md) | 14 类场景可直接复制的提示词模板 | 日常提需求时照抄 |
| [`docs/维护指南.md`](docs/维护指南.md) | 新增插件与技能、构建脚本、版本纪律、三层校验 | 维护者改内容时 |
| [`CHANGELOG.md`](CHANGELOG.md) | 资产变更记录（每版本一行） | 升级前看影响面 |

## 资产总览（9 插件）

| 插件                     | 版本   | 花名                 | 一句话定位                                                    | 调用                                                                  |
| ------------------------ | ------ | -------------------- | ------------------------------------------------------------- | --------------------------------------------------------------------- |
| `product-pm`             | 1.24.0 | 资深产品经理         | 资深产品经理：需求澄清、PRD、评审、资损检查                   | `/product-pm:product-pm` · `/output-style product-pm:product-manager` |
| `dev-workflow`           | 1.1.1  | 开发工作流技能集     | 研发共享技能库：15 技能 + 12 规则，各专家引用不复制           | `/dev-workflow:<skill>` · `/output-style dev-workflow`                |
| `wiki-studio`            | 1.1.0  | 个人知识库沉淀技能集 | 知识库治理：审计 / PARA / 编译 / 蒸馏                         | `/wiki-studio:<skill>` · `/output-style wiki-studio`                  |
| `senior-engineer`        | 1.0.2  | 资深技术专家         | 技术评审与质量把关：方案评分卡、代码审查、质量红线（S1–S6）   | `/senior-engineer:senior-engineer`                                    |
| `java-backend-engineer`  | 1.0.2  | 资深 Java 开发工程师 | Java 后端实现：事务 / 并发 / 兼容正确性（J1–J6）              | `/java-backend-engineer:java-backend-engineer`                        |
| `frontend-engineer`      | 1.0.2  | 资深前端开发工程师   | 前端实现：组件 / 状态 / 交互异常态（F1–F6）                   | `/frontend-engineer:frontend-engineer`                                |
| `fullstack-dev-engineer` | 1.1.0  | 资深全栈开发工程师   | 小需求单人快速闭环（R1–R3），**不进编排路由**，产出过 S5 审查 | `/fullstack-dev-engineer:fullstack-dev-engineer`                      |
| `delivery-orchestrator`  | 1.0.2  | 资深交付工程师       | 端到端交付：集成、灰度发布、验收（DV1–DV6）                   | `/delivery-orchestrator:delivery-orchestrator`                        |
| `orchestrator`           | 1.1.0  | 多智能体编排器       | 多智能体编排器（meta 岗）：确定性调度引擎 + L2/L3（O1–O9）    | 引擎 CLI · `/output-style orchestrator`                               |

**五岗流水线**：`product-owner` → `senior-engineer` → `java-backend-engineer` ∥ `frontend-engineer` → `delivery-orchestrator`，四问人格 + 统一 handoff 契约 + 路由表；`orchestrator` 把 L1 人工接力升级为 L2 自动编排与 L3 计划驱动并行自治（stage 间串行聚合、stage 内并行派发）。路由表、路由规格与交接契约来自单一事实源 `_shared/`。

## 快速开始

```bash
# ① 安装（GitHub 路径；本地路径见安装手册第 4 节）
claude plugin marketplace add git@github.com:scdays/agent-plugins-official.git
claude plugin install product-pm@agent-plugins-official --scope user
# …按需装其余插件，@ 后是市场名 agent-plugins-official（不是仓库名）

# ② 使用
/product-pm:product-pm 梳理这个需求：…先出精简版，不写 PRD。     # 技能命令
/output-style senior-engineer                                   # 切人格（仅 Claude）
python plugins/orchestrator/tools/orchestrator.py dispatch . "任务"  # 编排器 L2
```

更完整的分步指引：安装与验证 → [安装手册](docs/安装手册.md)；怎么选岗、L0–L3 怎么跑 → [使用指南](docs/使用指南.md)；可复制的提示词 → [场景提示词示例](docs/场景提示词示例.md)。

## 与 claude-config 的关系（已归档）

2026-12-13 迁移完成：原事实源仓库 `D:\storage\ai\claude-config` 的 skills / rules / assets / experts / drills / projects / 维护工具已全部并入本仓库 `src/`，构建脚本改为仓内相对路径。旧仓库**归档只读**，仅作历史参考；其 `settings.json` 等本机活动配置不受影响。

| 层 | 位置 | 角色 |
|---|---|---|
| `src/` | 本仓库 | 唯一事实源，所有修改在这里 |
| `plugins/` | 本仓库 | 构建产物，永远不手改（重建覆盖） |
| `~/.claude/rules` | junction → `src/rules` | 散装规则链路，随仓库走 |

## 目录结构

| 路径 | 内容 |
|---|---|
| `src/` | **事实源层（唯一维护入口）**：skills / rules / assets / experts（含 `_shared` 契约与编排器引擎）/ drills / projects / 维护工具 / CLAUDE.md 存档 |
| `.claude-plugin/marketplace.json` | Claude Code 市场清单，列出全部 9 插件 |
| `.agents/plugins/marketplace.json` | Codex 市场清单（与上表等价） |
| `plugins/<名称>/` | **产物层（构建生成，不手改）**：标准插件，双端 manifest + skills / agents / output-styles / contracts / drills |
| `plugins/_template/` | 新建插件模板（校验器跳过） |
| `skills/` | 独立技能，`skills/<名称>/SKILL.md` 一层结构 |
| `tools/` | 仓库工具：build_plugins.py / build_experts.py（构建）、validate.py（校验）、new_plugin.py |
| `docs/` | 安装手册 / 使用指南 / 场景提示词 / 维护指南 |

**单仓单源**：2026-12-13 起事实源已并入本仓库 `src/`（原 `D:\storage\ai\claude-config` 归档只读）。改内容 → `src/` → 重建 → 校验 → 提交，全链路一个仓库完成。`~/.claude/rules` junction 已指向 `src/rules`，散装规则链路不受影响。

## 运行时外部目录（dev-workflow / wiki-studio）

| 变量 | 本机默认 | 说明 |
|---|---|---|
| `WIKI_ROOT` | `D:\storage\ai\libraries\Personal Wiki` | 知识沉淀区，可读写 |
| `PRODUCT_ROOT`（=`DOCS_ROOT`） | `D:\storage\ai\libraries\AI Notes\10-开发文档` | 过程产物，仅此分区可写 |
| `WORK_ARCHIVE` | `D:\note\vtc-docs` | 历史档案，只读回退；不迁移、不写入 |

设置同名环境变量即可覆盖默认值，插件本体无需改动。

## 持续维护

```bash
# 全部在本仓库完成：改 src/ 事实源 → 重建 → 校验 → 提交
python tools/build_plugins.py dev-workflow    # 或 wiki-studio / --all；改内容先升脚本里的 version
python tools/build_experts.py --all           # 专家层（含 orchestrator 引擎）
python tools/validate.py                      # 提交前必跑
```

完整流程与三层校验见 [维护指南](docs/维护指南.md)。新增/变更资产后在 `CHANGELOG.md` 记一行。

## 私有性

本仓库已配置私有远端 `git@github.com:scdays/agent-plugins-official.git`（分支 `main`）。清单与资产不含机器凭据；SSH/gh 认证归本机。团队共享时把 `marketplace.json` 的 `owner` 改为团队名，并单独授权成员访问远端。
