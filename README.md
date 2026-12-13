# AI 资产私有仓库（Marketplace）

> 面向 **发布与分发** 的私有仓库：存放经过打磨的 Claude Code / Codex 插件与技能，用标准 marketplace 清单统一管理、开关与版本。`sinan-owner` 实体在本仓库（原 sinan-pm 更名）；`dev-workflow` / `wiki-studio` 由 `claude-config` 构建生成，不在本目录手工改。

## 与 claude-config 的分工

| 仓库 | 职责 | 消费方式 |
|---|---|---|
| `D:\storage\ai\claude-config` | 日常配置资产事实源（rules / skills / tools），也是两个工作流插件的唯一源 | junction 单向同步到 `~/.claude/`；`tools/build_plugins.py` 生成插件 |
| `D:\storage\ai\marketplace`（本仓库） | 发布态插件与技能包；生成插件在此仅为构建产物 | `/plugin`、`/plugins` 安装；`--plugin-dir` 本地加载 |

边界：**手工插件（sinan-owner）在本仓库维护；工作流插件在 claude-config 改源后重跑构建脚本同步到这里。** 不要在 `plugins/dev-workflow/`、`plugins/wiki-studio/` 里直接改文件——下次构建会整体覆盖。同一技能不要两边各维护一份实体。

## 目录结构

| 路径 | 内容 |
|---|---|
| `.claude-plugin/marketplace.json` | Claude Code 市场清单，列出全部插件 |
| `.agents/plugins/marketplace.json` | Codex 市场清单（与上表等价，供 `/plugins` 读取） |
| `plugins/<名称>/` | 标准插件：双端 manifest + skills / agents / output-styles；生成插件另含 rules / tools |
| `plugins/_template/` | 新建插件模板（校验器跳过） |
| `skills/` | 独立技能，遵循 `skills/<名称>/SKILL.md` 一层结构 |
| `tools/validate.py` | 仓库校验：清单字段、source 路径、组件齐全、资产可解析 |
| `tools/new_plugin.py` | 从模板创建插件并自动登记到两个市场清单 |
| `docs/` | 维护指南与决策记录 |

## 已纳管资产

| 插件 | 版本 | 维护方式 | 组成 / 调用 |
|---|---|---|---|
| `sinan-owner` | 1.22.0 | 增量升级 | 司南产品经理专家：agent 人格 + product-owner 技能（11 份知识资产自包含）；v1.20.0 叠加四问人格与交接契约；v1.22.0 由 sinan-pm 更名并移除 product-pm 技能；`/sinan-owner:product-owner`、`/output-style product-owner` |
| `dev-workflow` | 1.1.0 | 脚本生成 | 15 技能 + 12 规则 + 4 决策资产 + 人格 + 5 演练 + 3 工具，自包含；`/dev-workflow:<skill-name>`、`/output-style dev-workflow` |
| `wiki-studio` | 1.1.0 | 脚本生成 | 4 技能（审计 / PARA / 编译 / 蒸馏）+ 2 规则 + 4 决策资产 + 人格 + 4 演练 + 3 工具；`/wiki-studio:<skill-name>`、`/output-style wiki-studio` |
| `senior-engineer` | 1.0.2 | 脚本生成 | 高级开发工程师 / 技术守门人：四问人格 + 第〇条快答闸门 + 6 门禁（S1–S6）+ 先读后答 + 交接契约 + 5 演练；引用 `dev-workflow` 5 技能（不复制）；`/senior-engineer:senior-engineer`、`/output-style senior-engineer` |
| `java-backend-engineer` | 1.0.2 | 脚本生成 | 资深 Java 开发工程师 / 业务实现者（匠人）：四问人格 + 6 门禁（J1–J6，事务/并发/兼容）+ 先读后答 + dev/prod 分环境 + 交接契约 + 5 演练；引用 `dev-workflow` 4 技能（不复制）；`/java-backend-engineer:java-backend-engineer`、`/output-style java-backend-engineer` |
| `delivery-orchestrator` | 1.0.2 | 脚本生成 | 资深全栈交付工程师 / 交付编排者（舵手）：四问人格 + 6 门禁（DV1–DV6，集成/发布/验收）+ 四步排障法 + 先读后答 + 交接契约 + 5 演练；引用 `dev-workflow` 5 技能（不复制）；`/delivery-orchestrator:delivery-orchestrator`、`/output-style delivery-orchestrator` |
| `frontend-engineer` | 1.0.2 | 脚本生成 | 资深前端开发工程师 / 界匠：四问人格 + 6 门禁（F1–F6）+ 先读后答 + dev/prod 分环境 + 交接契约 + 5 演练（可与 Java 后端同 stage 并行）；引用 `dev-workflow` 4 技能（不复制）；`/frontend-engineer:frontend-engineer`、`/output-style frontend-engineer` |
| `fullstack-dev-engineer` | 1.1.0 | 脚本生成 | 资深全栈开发工程师 / 快栈：小需求单岗快速闭环（四要素开场 + 先检查后实现 + 实际证据 + 工程档案 PROJECT.md，R1–R3）；**不进编排器路由**的快速入口，产出进正式仓库前须过 SE 的 S5 审查；引用 `dev-workflow` 5 技能（不复制）；`/output-style fullstack-dev-engineer` |
| `orchestrator` | 1.1.0 | 脚本生成 | 多智能体编排器（调度官，meta 角色）：L2 可运行引擎 `tools/orchestrator.py` 按路由表自动派发 + 机器路由规格 + O1–O9 门禁 + 21 演练；L3 计划驱动并行自治（stage-linear fan-out/fan-in、原子派发、聚合冲突升级）；只调度不做业务判断；`/output-style orchestrator` |

**五岗职能体系已闭环，L2 条件编排与 L3 并行自治均已落地**：`product-owner`（产品）→ `senior-engineer`（技术守门）→ `java-backend-engineer`（Java 实现）∥ `frontend-engineer`（前端实现，可并行）/ `delivery-orchestrator`（交付编排），五岗四问人格 + 统一 handoff 契约 + 路由表，构成多智能体流水线 L0/L1 节点；`orchestrator`（调度官，meta 角色）用可运行引擎 `tools/orchestrator.py` 读 `contracts/routing-spec.json` 按信号自动派发、维护 append-only 状态机与幂等，把 L1 人工交接升级为 L2 条件编排；L3 追加 `plan/fanout/aggregate/run` 四命令：执行计划（stage-linear：stage 间串行聚合、stage 内并行派发）+ 原子 fan-out（硬停整批拒绝、确定性 id 幂等）+ 聚合 fan-in（全 done 才推进、产物自动汇聚、同路径冲突 escalate-user 转 user）+ 自治调度循环（四种停因让权，引擎不执行任务）。路由表、路由规格与交接契约来自单一事实源 `_shared/`，改后 `--all` 让所有专家同步。快速试用：

```bash
python plugins/orchestrator/tools/orchestrator.py init <workspace> --pipeline demo
python plugins/orchestrator/tools/orchestrator.py dispatch <workspace> "写 Spring 事务接口处理并发"
python plugins/orchestrator/tools/orchestrator.py list <workspace>
# L3 并行自治：编写执行计划后
python plugins/orchestrator/tools/orchestrator.py plan <workspace> <plan.json>
python plugins/orchestrator/tools/orchestrator.py run <workspace>
```

两个生成插件的 rules / tools / assets / drills 随插件复制，引用改写为 `${CLAUDE_PLUGIN_ROOT}/...`，换机零改动。规则按分组白名单筛选，不整包复制。两组均含三类专业层：**人格**（`output-styles/`，身份边界 / 路由 / 交付标准 / 硬约束 / 出处）、**量化裁决资产**（评分卡 / 优先级公式 / 可复用判定表 + 交付自检 + 出处对照）、**回归演练**（`drills/` 用例与断言 + `tools/_verify_<group>.py` 自校验）。`dev-workflow` 另带 `assets/doc-spec-quickref.md` 替代外链的 DOC_SPEC。外部数据根保留为逻辑变量，运行时解析：

| 变量 | 指向 | 说明 |
|---|---|---|
| `WIKI_ROOT` | `D:\storage\ai\libraries\Personal Wiki` | 知识沉淀区，可读写 |
| `PRODUCT_ROOT`（=`DOCS_ROOT`） | `D:\storage\ai\libraries\AI Notes\10-开发文档` | 过程产物，仅此分区可写 |
| `WORK_ARCHIVE` | `D:\note\vtc-docs` | 历史档案，只读回退；不迁移、不写入 |

在 `CLAUDE.md` 或 shell profile 设置同名环境变量即可覆盖本机默认值，插件本体无需改动。

## 本地使用（不建远端市场）

```bash
# Claude Code：直接加载单个插件目录（本地试跑）
claude --plugin-dir D:\storage\ai\marketplace\plugins\sinan-owner
# 或注册整个仓库为市场，按需安装
claude plugin marketplace add D:\storage\ai\marketplace
claude plugin install sinan-owner@scday-ai-marketplace --scope user
claude plugin install dev-workflow@scday-ai-marketplace --scope user
claude plugin install wiki-studio@scday-ai-marketplace --scope user
claude plugin install senior-engineer@scday-ai-marketplace --scope user
claude plugin install java-backend-engineer@scday-ai-marketplace --scope user
claude plugin install frontend-engineer@scday-ai-marketplace --scope user
claude plugin install fullstack-dev-engineer@scday-ai-marketplace --scope user
claude plugin install delivery-orchestrator@scday-ai-marketplace --scope user

# Codex
codex plugin add D:\storage\ai\marketplace\plugins\sinan-owner
```

装好后：Claude 用 `/sinan-owner:product-owner`、`/dev-workflow:routing-dev-tasks`、`/wiki-studio:auditing-wiki`、`/senior-engineer:senior-engineer`、`/java-backend-engineer:java-backend-engineer`、`/frontend-engineer:frontend-engineer`、`/fullstack-dev-engineer:fullstack-dev-engineer`、`/delivery-orchestrator:delivery-orchestrator`（插件名:技能名），或描述需求让 description 自动命中；`/output-style <插件名>` 切换对应人格。Codex 用 `$` 选技能，人格需并入 AGENTS.md。

## 推送 GitHub 后：原生 /plugin 安装

把本仓库 push 到 GitHub（私有仓库亦可）后，两端都走原生命令，不再需要 `--plugin-dir`。

**Claude Code**

```text
/plugin marketplace add git@github.com:scdays/marketplace.git   # SSH 地址注册市场
/plugin install sinan-owner@scday-ai-marketplace                   # 安装；@ 后是市场 name
/plugin install dev-workflow@scday-ai-marketplace
/plugin install wiki-studio@scday-ai-marketplace
/plugin list                                                     # 确认 Status: enabled
```

会话内命令等价的终端写法（CI / 脚本用）：

```bash
claude plugin marketplace add git@github.com:scdays/marketplace.git
claude plugin install sinan-owner@scday-ai-marketplace --scope user
claude plugin install dev-workflow@scday-ai-marketplace --scope user
claude plugin install wiki-studio@scday-ai-marketplace --scope user
claude plugin list
```

私有仓库须先完成 SSH（`ssh -T git@github.com`）或 `gh auth login` 认证。市场名固定为 `scday-ai-marketplace`（取自 `.claude-plugin/marketplace.json` 的 `name`），与 GitHub 仓库名无关。安装后**重启会话**再调用 `/sinan-owner:product-owner` 等技能，避免缓存未刷新。完整安装步骤、验证清单与故障排查见 `docs/安装手册.md`。

**Codex**

```text
/plugins                                    # 打开浏览器，添加市场 scdays/marketplace
/plugins                                    # 空格切换 sinan-owner / dev-workflow / wiki-studio 启停
```

终端：`codex plugin marketplace add scdays/marketplace --ref main`，再逐个 `codex plugin add <插件名>@scday-ai-marketplace`。Codex 装完同样需新开会话。

**私有仓库注意**：`/plugin marketplace add owner/repo` 拉取私有仓库依赖本机已登录的 GitHub 凭据（`gh auth login` 或 git credential）。未登录会报认证失败——先登录再添加。公开仓库无此步骤。

**版本更新**：仓库 push 新提交后，各消费端执行 `/plugin marketplace update scday-ai-marketplace`（Codex 对应命令查 `/plugins` 帮助）刷新，再逐个 `/plugin update dev-workflow@scday-ai-marketplace`、`/plugin update wiki-studio@scday-ai-marketplace`、`/plugin update sinan-owner@scday-ai-marketplace`。**同版本号不会重装**：改了生成插件内容必须同步升 `build_plugins.py` 中的 `version`。

## 持续维护

```bash
# 1. 改事实源：D:\storage\ai\claude-config 的 skills / rules / tools
cd D:\storage\ai\claude-config
python tools/build_plugins.py dev-workflow   # 或 wiki-studio / --all；改内容时先升脚本里的 version

# 2. 回发布仓库校验并提交
cd D:\storage\ai\marketplace
python tools/validate.py                     # 提交前必跑
python tools/new_plugin.py my-plugin         # 仅手工新建插件时用，自动登记双清单
```

详细流程见 `docs/维护指南.md`。新增/变更资产后在 `CHANGELOG.md` 记一行。

## 私有性

本仓库已配置私有远端 `git@github.com:scdays/marketplace.git`（分支 `main`）。清单与资产不含机器凭据；SSH/gh 认证归本机。团队共享时把 `marketplace.json` 的 `owner` 改为团队名，并单独授权成员访问远端。
