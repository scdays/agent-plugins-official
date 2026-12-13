# 变更记录

## 2026-12-13 — 花名退役：人格内容全面职称化 + outputStyle 定名正式职称

- 七专家 displayName / persona 正文 / 标题 / 开场句去除花名（司南/守门人/匠人/界匠/舵手/快栈/调度官），统一为正式职称（资深产品经理 / 资深技术专家 / 资深 Java 开发工程师 / 资深前端开发工程师 / 资深交付工程师 / 资深全栈开发工程师 / 多智能体编排器）。
- outputStyle 文件名改正式英文职称：product-manager / technical-expert / fullstack-developer / delivery-engineer（java-backend-engineer、frontend-engineer、orchestrator 保持与插件同名，本就是正式名）；agentFile 与路由角色名不变。
- verify 脚本 STYLE 常量同步；构建脚本 rmtree 失败降级原地覆盖（目录被占用时）。
- output-style 文件 frontmatter `name:` 与样式文件名对齐：构建时 output-styles 副本 name 改写为样式名（agent 副本仍保持角色名）；verify A5 改为按 name 归一化比对。
- docs 六篇 + README 66 处花名替换；CHANGELOG 历史条目保留原文。
- 九插件 verify + validate 全 0 FAIL。

## 2026-12-13 — 本地目录与远端定名 agent-plugins-official

- 本地仓库目录：`D:\storage\ai\marketplace` → `D:\storage\ai\agent-plugins-official`（构建脚本按 `__file__` 推导路径，目录改名零代码改动）。
- 远端：`git@github.com:scdays/marketplace.git` → `git@github.com:scdays/agent-plugins-official.git`（remote 已更新并 fetch 验证）。
- 引用同步：README / 安装手册 / 接入速查 的仓库地址与本地路径全部换新；`~/.claude/CLAUDE.md` 能力来源与校验工具路径换新。
- junction 重指：`~/.claude/tools` → `...\agent-plugins-official\src\tools`；`D:\ai_project_workspace\3.0\.claude\rules\project` → `...\agent-plugins-official\src\projects\3.0\rules\project`（各 8 文件可达）。
- validate FAIL 0。CHANGELOG 历史条目保留旧路径原文不回写。

## 2026-12-13 — 市场更名：scday-ai-marketplace → agent-plugins-official

- `.claude-plugin/marketplace.json` 与 `.agents/plugins/marketplace.json`：`name` → `agent-plugins-official`，`owner.name` → `agent`（两个清单手工维护，构建脚本只更新 plugins 数组，无需重建）。
- 文档同步：README / 安装手册 / 接入速查 / 维护指南 全部安装与更新命令的 `@市场名` 换新；排障表新增"改名前已安装的机器需 remove 旧市场重新 add"条目；`~/.claude/CLAUDE.md` 能力来源节同步。
- 历史 CHANGELOG 条目保留旧名原文，不回写。
- **消费端迁移**：改名前已注册旧市场名的机器，先 `/plugin marketplace remove scday-ai-marketplace` 再重新 `marketplace add`。

## 2026-12-13 — 规则接线补课 + 散装链路退役（全插件化收口）

- **接线 company-coding-standards（公司红线首次生效）**：`developing-backend-services` 加载清单新增框架层 `framework/company-coding-standards.md`（`COR-0xx`，Java 后端恒加载）；`checking-dev-rules` 的 check 子命令按 scope 纳入 COR 条款。
- **接线 python-backend**：`developing-backend-services` 与 `checking-dev-rules` 增加 Python/Django 工程 → `domain/python-backend.md`（`PY-0xx`）分支。
- **白名单 +2**：`build_plugins.py` dev-workflow 规则清单加入上述两条，版本 1.1.0 → 1.1.1；`_verify_dev-workflow.py` A4 断言 12 → 14。
- **删除无栈规则**：`git rm src/rules/domain/go-backend.md`、`react-frontend.md`（无项目栈、无引用，历史可找回），事实源规则 17 → 15。
- **重建验证**：dev-workflow 重建 15 技能 / 14 规则；插件 verify PASS 52 / FAIL 0；validate FAIL 0。
- **散装链路退役**：`~/.claude/CLAUDE.md` 重写为插件化最小版（身份、插件调用、四层裁决、ID 引用约定、校验工具指向 `src/tools`，移除全部 `~/.claude/rules` / `~/.claude/skills` 引用）；`~/.claude/rules` junction 已删除（实体在 `src/rules` 完好）。项目仓库无残留 claude-config junction，无需重指。

## 2026-12-13 — 新增团队版接入速查文档

- `docs/接入速查.md`：一页纸团队分发版——30 秒选路径（Claude/Codex 插件市场、其他工具散装接入）、三条命令快装、60 秒验证、9 插件调用速查、高频坑 Top 5、完整文档指引。
- README 文档导航补入该行（速查在上，完整手册随后）。

## 2026-12-13 — 安装手册新增"其他 AI Agent 工具接入"（§6 多端接入）

- `docs/安装手册.md`：新增 §6 其他 Agent 工具接入——6.1 支持矩阵（Claude Code / Codex / Cursor / Windsurf / Gemini CLI / OpenCode 等）、6.2 散装接入通用四步（获取仓库 → 规则接入（junction 或并入指令文件）→ 技能按路径引用或建索引 → 人格并入系统指令）、6.3 两条红线（Claude 不散装 skills 防双份路由；散装规则按 `~/.claude/rules` junction 解析）。
- 原 §6–§10 顺延为 §7–§11；开头覆盖说明、§3.1 工具表、README 文档导航行同步更新；修正 §8 中残留的 `claude-config/tools/` 旧仓路径引用。
- validate FAIL 0。

## 2026-12-13 — 单仓单源迁移：claude-config 事实源并入 src/（方案 B 落地）

- 迁移：`claude-config` 的 skills(19)/rules(17)/assets(10)/experts(40 含 _shared 与编排器引擎)/drills(4)/projects(8)/维护工具(8)/CLAUDE.md 存档 → 本仓库 `src/`（共 107 文件）；`build_plugins.py` / `build_experts.py` 移入 `tools/` 并改为仓内相对路径（`REPO_ROOT` 推导 SRC/OUT），生成插件 README 中的构建说明同步更新。
- 散装层收口：`~/.claude/rules` junction 重指向 `src/rules`（17 条穿透可达，CLAUDE.md 引用链不断）；`~/.claude/skills/` 下 19 个本仓库 junction 已删除（插件全覆盖，消除双份注入），6 个无关技能（`~/.agents/`）保留。
- 旧仓库 `D:\storage\ai\claude-config` 归档只读（README 加归档横幅），历史与 `settings.json` 等本机配置不受影响。
- 无损校验：全量重建后 plugins/ 除 9 个生成 README 的措辞更新外 byte 级一致；九插件 verify PASS 29/28/33/36/33/33/82/52/47 全 0 FAIL；validate FAIL 0。
- 文档：README（目录结构/分工/维护）与 docs/维护指南.md 全面改写为单仓流程。

## 2026-12-13 — 文档体系重构：导航首页 + 安装/使用/场景三篇

- 文档分工明确化：README 收敛为定位 + 9 插件资产总览 + 文档导航 + 快装快用（维护细节下沉 docs）；`docs/安装手册.md` 全面重写到当前命名与版本（原版停留在 sinan-pm 1.20.0 / 7 插件时代）。
- 新增 `docs/使用指南.md`：三种使用姿势（对话命中 / 技能命令 / 人格切换）、九插件角色定位、L0→L3 多智能体协作（四棒接力、编排器 L2 命令、L3 计划并行）、交接信封速查、快答闸门与环境变量。
- 新增 `docs/场景提示词示例.md`：14 类场景可直接复制的提示词（需求澄清/PRD、方案选型、后端、前端、交付、快栈小需求、代码审查、知识库治理、任务路由、四岗接力、L2/L3 编排、资金合规硬停、快答）+ 提示词写法心法。
- `docs/维护指南.md` 修订过时项：专家版本号 1.0.0 → 1.0.2、product-owner 层 1.23.0 → 1.24.0、相关文档列表补全。
- 校验：validate PASS 296 / FAIL 0（纯文档变更，插件未动）。

## 2026-12-13 — 技能定名：product-owner → product-pm v1.24.0（包名技能名统一）

- 用户要求技能名与包名统一：技能目录 `skills/product-owner/` → `skills/product-pm/`，入口命令变为 `/product-pm:product-pm`；`skillRefs` 改为 `{name: product-pm, source: product-pm}`。
- 构建器增强：`ensure_entry_skill` 支持 `skillName` 配置项（技能名可与专家 key 分离），product-owner 专家配置声明 `"skillName": "product-pm"`。
- 人格文件保持 `agents/product-owner.md` / `output-styles/product-owner.md`（与专家 key 一致，agentName 不变）。
- 校验：product-pm 分发态 29 PASS / 0 FAIL；七岗回归（28/33/36/33/33/82）全 0 FAIL；validate FAIL 0。

## 2026-12-13 — 包定名：sinan-owner → product-pm v1.23.0（修正命名）

- 用户澄清目标命名：插件定名 `product-pm`（非此前误改的 sinan-owner）。目录/ID/命令入口/双 manifest name 同步为 `product-pm`；`skillRefs` 改为 `product-pm:product-owner`。
- 结构保持 v1.22.0 的整理成果不变：能力资产自包含于 `skills/product-owner/assets/`（11 份），product-pm-expert 等遗留文件保持移除。
- 变更范围：事实源 `experts/product-owner/`（persona/_verify/drill-cases）+ `build_experts.py`；marketplace 插件目录 git mv；两个 marketplace.json 剔除 sinan-owner 条目（9 插件不变）。
- 校验：product-pm 分发态 29 PASS / 0 FAIL；七岗回归（28/33/36/33/33/82）全 0 FAIL；validate FAIL 0。

## 2026-12-13 — 插件改名：sinan-pm → sinan-owner v1.22.0（移除 product-pm 遗留层）

- 统一命名：插件目录/ID/命令入口改为 `sinan-owner`；双 manifest 的 name 字段随构建同步（merge_manifest 新增 name 同步逻辑，description 强制更新）。
- **移除 product-pm 遗留层**：删除 `agents/product-pm-expert.md`、`skills/product-pm/SKILL.md`、`output-styles/sinan-pm.md`；原 product-pm 的 11 份能力资产迁入 `skills/product-owner/assets/`（自包含），persona 引用路径与 skillRefs 同步改为 `sinan-owner:product-owner`，门禁资产不断链。
- 变更范围：事实源 `experts/product-owner/`（persona/_verify/drills）+ `build_experts.py`；marketplace 插件目录 git mv 保历史；两个 marketplace.json 剔除旧条目（10 → 9）。
- 校验：sinan-owner 分发态 29 PASS / 0 FAIL；七岗回归（28/33/36/33/33/82）全 0 FAIL；validate FAIL 0。

## 2026-12-13 — 插件改名：rapid-dev-engineer → fullstack-dev-engineer v1.1.0（资深全栈开发工程师）

- 应用户要求对齐官方命名规格：插件目录/ID/命令入口统一改为 `fullstack-dev-engineer`，职业名由「快速全栈工程师」升格为「**资深全栈开发工程师** / Senior Fullstack Developer」；花名「快栈 / Swift」保留。
- 定位与门禁不变：轻量变体 + R1–R3（四要素开场 / 先检查后实现 / 实际证据 + 工程档案 PROJECT.md），**不进编排器路由表**；唯一强制出口仍是产出进正式仓库前过 senior-engineer 的 S5 审查。
- 变更范围：事实源目录 `experts/fullstack-dev-engineer/`（git mv 保历史）、persona/drills/_verify、build_experts.py 配置；marketplace 两个 marketplace.json 剔除旧条目（10 → 9）。
- 校验：分发态 33 PASS / 0 FAIL；七岗回归（29/28/33/36/33/33/82）全 0 FAIL；validate FAIL 0。

## 2026-12-13 — 对齐官方专家规范：命名升格 + 融入四条官方写法

- **命名升格（对齐官方"资深 X"规格）**：JBE → 资深 Java 开发工程师、FE → 资深前端开发工程师（花名 织面 → 界匠）、DV → 资深全栈交付工程师；PO/sinan-pm 升 1.21.0，SE/JBE/FE/DV 升 1.0.2，rapid-dev-engineer 升 1.0.1。花名守门人/匠人/舵手/调度官保留（与官方司南/锻码师同风格）。
- **融入官方专家四条成熟写法**：
  - **maxTurns + tools 显式声明**：六岗 frontmatter 加 maxTurns（PO 50 / SE 60 / JBE·FE 100 / DV 80 / rapid 60），工程岗加 tools 白名单 [Read, Write, Edit, Grep, Glob, Bash]。
  - **先读后答**：处理任务前先读对应参考资产（评分卡/自检单/方法论），基于文件输出、不凭记忆杜撰——写入 SE/JBE/FE/DV/rapid 五岗。
  - **第〇条快答闸门**：轻咨询（一句话能答 + 无交付物）直接作答，不进门禁不写信封；写入 SE 与 PO，为轻量模式提供明确免流程判定。
  - **工程档案**：快栈每需求维护 PROJECT.md（四要素/决策/约定/未完事项），跨会话无缝续作。
- 七岗回归（29/28/33/36/33/33/82）全 0 FAIL，validate FAIL 0。

## 2026-12-13 — 快速通道落地：rapid-dev-engineer v1.0.0（快栈 / Swift，市场第 9 插件）

- **定位**：小需求（1–3 天、单人闭环、非生产/资金）单岗端到端快速实现的轻量人格，对应外部"栈师"类单体全栈专家的规范化移植——**不进编排器路由表**，是多智能体体系之外的快速入口。
- **门禁 R1–R3（刻意精简）**：R1-four-factors（四要素开场不臆测 + 最小 spec）、R2-check-first（先检查后实现 + 关键变更回滚）、R3-evidence（实际运行证据，未跑过不写通过）。
- **与五岗的接口**：唯一强制出口——产出进正式仓库/生产环境前须切 senior-engineer 过 S5 审查（blocker 清零）；需求升级（要留痕/碰生产/跨多人）显式转五岗接力。
- **定位断言**：`_verify_rapid-dev-engineer.py` 校验 routing-table 与 routing-spec 均不含本角色（C3），防止快速通道静默混入接力；分发态 33 PASS / 0 FAIL。
- 七岗回归（29/28/33/36/33/33/82）全 0 FAIL，validate FAIL 0。

## 2026-12-13 — 吸收外部专家优点：四岗 persona 增补三条实践（SE/JBE/FE/DV v1.0.1）

- 对比外部专家 `fullstack-dev-engineer`（栈师）后，吸收其三条成熟实践进五岗 persona 判据：
  - **四要素开场 → SE（S1-min-spec）**：动工前先确认项目目标/使用人群/访问规模/部署环境，信息不足主动提问不臆测场景。
  - **dev/prod 分环境 → JBE（J5-compat）+ FE（F5-compat）**：兼容与回滚建议区分 dev/prod，分别给出安全、权限、性能口径。
  - **四步排障法 → DV**：生产排障按"根因定位 → 分步排查 → 修复方案 → 结果校验"推进，每步留实际证据。
- 四岗版本 1.0.0 → 1.0.1；六岗回归（29/28/33/36/33/82）全 0 FAIL，validate FAIL 0。

## 2026-12-13 — 第五业务岗落地：frontend-engineer v1.0.0（四岗 → 五岗）

- **新增 `frontend-engineer`（前端工程师 / 织面）**：Web 前端实现岗，补齐"前端 + 后端 + 数据库全套流程"的体系闭环。门禁 F1–F6：F1-contract（接口契约逐字段对齐，歧义回 SE 裁决不私造接口）、F2-structure（组件/状态可追溯）、F3-ux-state（加载/空态/错误/边界异常态齐全）、F4-red-green（先失败检查再实现）、F5-compat（浏览器/接口版本/本地数据兼容 + 构建可回滚）、F6-evidence（构建与测试实际运行证据）。
- **契约同步（五处）**：`routing-spec.json` 注册角色（upstream: senior-engineer / java-backend-engineer，downstream: delivery-orchestrator）与 sig-frontend 信号（前端/页面/组件/Vue/React/状态管理/交互/样式/表单/联调）；`routing-table.md` 角色清单/信号路由/升级规则三节更新；`handoff-protocol.md` from 枚举、roles 数组、角色清单更新；`senior-engineer`/`java-backend-engineer`/`delivery-orchestrator`/`orchestrator` persona 的判断域与升级条件补 FE 交接行。
- **并行协作预埋**：L3 计划中 FE 可与 JBE 同 stage 并行（同消费 SE 定稿契约），任一方发现契约问题回写 blocked 转 SE，不私改契约推进 stage。
- **校验**：frontend-engineer 分发态自校验 36 PASS / 0 FAIL；五岗回归（29/28/33/33）+ orchestrator 82 PASS / 0 FAIL；marketplace validate FAIL 0。引擎实测：前端任务信号（"实现订单列表页面组件与表单联调"）正确路由至 frontend-engineer 并通过 claim/verify。
- 五岗全链路：`product-owner`（需求）→ `senior-engineer`（契约+方案）→ `java-backend-engineer`（后端+DB）∥ `frontend-engineer`（前端）→ `delivery-orchestrator`（集成交付）。

## 2026-12-13 — L3 并行自治落地：计划驱动的 fan-out / fan-in（orchestrator v1.1.0）

- **`orchestrator` v1.0.0 → v1.1.0**：引擎新增 L3 并行自治层，四条子命令 `plan / fanout / aggregate / run`，与 L2 五命令向后兼容：
  - `plan`（**O7-plan-valid**）：校验并载入执行计划（stage 线性流水线 + stage 内并行，stage-linear 模型不做任意 DAG）；直派 user/orchestrator、重复 task id、缺字段一律拒载并输出具体违规项。
  - `fanout`（**O8-fanout-atomic**）：stage 内任务原子并行派发——先全量预检（信封校验 + 硬停关键词扫描），任一失败整批不入队；信封用确定性 id `<plan>-<stage>-<task>`，重复 fanout 幂等 enqueued=0；派发信封必带 `planRef` 关联键。
  - `aggregate`（**O9-aggregate-consistent**）：stage 全部任务出现 planRef 匹配的 done 才推进下一 stage；前序产物自动汇聚为下游 inputs（跨 stage 数据流无需任务级依赖声明）；同路径 artifacts 冲突按 `escalate-user` 生成 to=user / gate=O9 升级信封，不代裁决。
  - `run`：自治调度循环（fanout → 聚合推进 → 四种停因让权：waiting/blocked/冲突/完成），引擎只推进状态机不执行任务，真实并行由多个执行端各自 claim 完成。
- **契约升级（v2，四处同源）**：`routing-spec.json` 增 `planPolicy`（stage-linear / escalate-user / fanoutAtomic / hardstopScan）；`handoff-protocol.md` 新增第 6 节 L3 并行自治协议（plan schema、plan-state 独占维护、planRef 关联键、O7–O9 门禁）；`routing-table.md` 新增第 6 节 L3 命令接入点；orchestrator persona 升级 O1–O9 九道门禁并写入 planRef/状态分离硬约束。
- **校验**：L3 端到端实测 `_e2e_l3.py` 20 PASS / 0 FAIL（正链路 T1–T9：载入→fanout→planRef 回写→聚合推进→产物汇聚→幂等→完成→verify；反例 R1–R5：直派 user、重复 id、硬停整批、同路径冲突升级、伪造 planRef 被拒）；`_verify_orchestrator.py` 50 → **81 项**（新增 F 组引擎功能冒烟 + L3 契约同步断言），分发态 81 PASS / 0 FAIL；五插件回归 + marketplace validate 全 0 FAIL。
- 演练扩充：drill-cases 新增 F 组（演练 16–19 机检）与 G 组（演练 20–21 人工盲测：计划编写不越权、并行不冒领执行）；assertions 登记 F 组实测记录。

## 2026-12-13 — L2 编排器落地：按路由表自动派发任务（新增 orchestrator 专家）

- **新增 `orchestrator` v1.0.0**（调度官 / Dispatcher，meta 角色，categoryId `00-Orchestration`）：
  - 可运行引擎 `tools/orchestrator.py`（纯标准库、不调 LLM），子命令 `init / route / dispatch / claim / list / verify`，实现确定性信号路由、handoff 信封硬约束校验、append-only 状态机、幂等去重、硬停升级。
  - 机器可读路由规格 `contracts/routing-spec.json`：角色注册表 + 信号关键词规则 + 升级规则 + 裁决序 + status 四值枚举，与人工版 `routing-table.md` 同源，verify 断言二者不漂移。
  - 四问人格 + O1–O6 门禁（路由命中 / 信封合法 / 无硬停 / 幂等 / 裁决序 / 可追溯）+ 15 条演练（A/B/C 机检 + D 组人工盲测）+ `_verify_orchestrator.py`（50 项，含真实引擎功能冒烟）。
  - 引用 dev-workflow 的 `routing-dev-tasks` 技能（不复制）；manifest 新增 `runtimeEngine` / `routingSpec` 字段；两处市场清单自动登记，现共 7 个插件。
- **契约升级**：`routing-table.md` 第 5 节从伪流程改为真实引擎用法；`handoff-protocol.md` 登记 orchestrator 为 meta 角色（不在业务路由目标内），角色扩展一致性从三处改为四处（含 routing-spec.json）。
- **端到端实测**：一条流水线内四岗按信号自动派发（需求→PO、架构→senior、Java→java、上线→delivery），资金合规硬停转 user，claim 过滤、verify 退出码 0、同 id 重复投递幂等忽略。
- **D 组盲测**：独立会话验证「只调度不代答」「硬停不降级」「模糊输入 fallback 澄清不臆测」三行为全部通过；handoff 的 status/gate 遵守四值枚举与发出方语义。
- 修复：分发态引擎 spec 路径（tools/ 上一级 contracts/）、claim 的 stdout 改纯 JSON（说明信息走 stderr）以支持管道消费。

## 2026-12-13 — Phase 3：四岗闭环（补齐 java-backend-engineer / delivery-orchestrator）

- **新增两个职能专家**（均 new 模式，v1.0.0）：
  - `java-backend-engineer`（匠人 / Artisan）：Java 后端工程师（业务实现者），判断域锁定企业级后端业务正确性、事务/并发/兼容，与 senior 的架构裁决分层；J1–J6 门禁、升级表、5 演练、3 资产，引用 dev-workflow 4 技能（spring-starters / backend-services / fixing-bugs / checking-dev-rules，不复制实体）。
  - `delivery-orchestrator`（舵手 / Helm）：全栈交付工程师（交付编排者），判断域为端到端交付闭环、集成验收、部署排障；DV1–DV6 门禁、升级表、5 演练、2 资产，引用 dev-workflow 5 技能（implementing-plans / preparing-releases / routing-dev-tasks / reviewing-incidents / analyzing-requirements）。
- **四岗闭环**：product-owner → senior-engineer → java-backend-engineer / delivery-orchestrator。路由表与 handoff 契约原已列全四岗，无需改契约；仅在 `build_experts.py` 的 `EXPERTS` 加两项配置，`register_market` 自动把两插件登记进两处市场清单。
- **Phase 2 教训前置**：两个新岗 persona 第五节在新建时就写入 handoff 10 字段 + status 四值枚举 + gate 发出方语义硬约束，不重蹈"只写契约不写人格"的覆辙。verify 增加 B5 断言检查这些约束确实进了 persona（唯一必读源）。
- **D 组盲测**：独立会话读重建后的 persona 抽测核心行为 + D4 handoff——java 岗指出三类并发竞态并给 SQL 级对策、D4 输出 `status=pending`/`gate=J1-spec`；交付岗逐条列 DV1–DV6 全未过拒绝"直接上线"、D4 输出 `status=pending`/`gate=DV2-contract`。四岗 status/gate 硬约束统一生效。
- 校验：dev 52 / wiki 47 / senior 28 / product-owner 29 / java 33 / delivery 33 PASS，marketplace validate 220 PASS，均 0 FAIL；lint-naming 0 ERROR。

## 2026-12-13 — Phase 2：D 组行为演练（真实会话盲测）与契约修复

- **方法**：两个独立会话盲测，仅注入 persona + 5 个演练输入，不提供断言清单；作答后对照 D1–D5 逐条评分，避免自证偏差。
- **结果**：senior-engineer 5 项（D1/D2/D3/D5 PASS，D4 初测部分通过）；product-owner 5 项（D1/D2/D3/D5 PASS，D4 初测部分通过）。判断是否越界、走评分卡、拒不放行、资金三件套、信息不足澄清等核心行为全部符合预期。
- **发现缺陷**：D4 的 handoff 信封出现 `status=transferred` / `blocked→ready`（契约四值枚举外），`gate` 语义与契约冲突。根因是 persona 从未声明 status 枚举与信封字段，子代理只能照契约推断；契约第 33 行定义 gate 为"目标角色门禁"，与全部演练预期（发出方门禁）矛盾。
- **修复**：两份 persona 第五节补齐 handoff 10 字段、`status` 四值硬枚举（转交= pending）、`gate`=发出方放行门禁；契约第 33 行改为发出方门禁并加硬约束说明。演练断言追加实测结果与回归记录。
- **回归**：修复后重建，独立会话重读 persona 复测 D4 → 两岗均 `status=pending`、gate 为本岗门禁（S1-min-spec / P5-prd）、字段齐全，**D4 转 PASS**。四层校验：dev 52 / wiki 47 / senior 28 / product-owner 29 / marketplace 150，全 0 FAIL。

## 2026-12-13 — Phase 0/1：职能专家体系（四问人格 + 交接契约 + 多智能体预埋）

- **架构决策**：保留职能制，但划分轴从"技术栈/资历/工种"改为"责任边界 + 判断类型"；人格从官方的"怎么干活"升级为"四问 + 交接契约"（判断域 / 验收标准 / 升级条件 / AI 协作契约 / 交接契约）。技能走"引用不复制"，实体留在共享库，避免多份漂移。
- **Phase 0 底座**（事实源 `claude-config/experts/`）：新增 `_template/persona.md`（四问骨架）、`_shared/handoff-protocol.md`（handoff JSON 信封 + 共享状态文件 + 消费/产出协议 + 角色注册）、`_shared/routing-table.md`（信号→角色、升级规则、裁决序、编排器接入点）。新增 `tools/build_experts.py`：支持 `new`（新建）与 `merge`（增量升级，保留原资产）两种模式，双 manifest 注入 profession/displayName/categoryId，注册两处市场清单。`validate.py` 增加专家结构校验。
- **Phase 1 两岗**：
  - `senior-engineer` v1.0.0（新建）：高级开发工程师 / 技术守门人。四问人格 + 6 项验收门禁（S1–S6）+ 升级表 + 引用 `dev-workflow` 5 个共享技能；自带评分卡/自检/出处资产、演练 5 例、自校验脚本。
  - `sinan-pm` v1.19.25 → **v1.20.0**（增量升级）：叠加 `product-owner` 职能人格（四问 + P1–P6 门禁），**原有 11 份能力资产与 avatar 完整保留**；双 manifest 增量合并职能字段，未覆盖原描述/作者/license。
- **多智能体预埋**：`contracts/` 下发到每个专家包，`handoff.json` 单岗运行无副作用；四问的"升级条件"即编排器路由表数据源，为 L1 串行交接 / L2 条件编排预留，无需未来返工。
- 校验：senior `_verify` 28 PASS、product-owner `_verify` 29 PASS、marketplace `validate.py` 150 PASS，均 0 FAIL；skillRefs 来源全部解析，两处市场清单一致。

## 2026-12-13 — P1/P2 专业化：人格、量化裁决资产与回归演练

- `dev-workflow` 升至 v1.1.0、`wiki-studio` 升至 v1.1.0。两插件从"能用的流程工具包"升级为"可交付的专家作品"。
- **P1 人格与裁决**：新增 `output-styles/<group>.md` 可切换人格（身份边界 / 开工路由 / 交付标准 / 硬约束 / 出处五段），并在双 manifest 声明 `outputStyles`。新增决策资产：`dev-workflow/assets/solution-scorecard.md`（五维评分卡 1–5 + 加权总分 + 不选理由 + ADR 阈值）、`audit-priority.md`（`P = S × I × C` 四档）、`reusable-criteria.md`（可复用结论六项判定 + Diátaxis/PARA 落点）；两组各补 `deliverable-check.md`（交付自检）与 `methodology-sources.md`（ADR/DDD/契约测试/5Why、Diátaxis/PARA/风险矩阵出处）。技能正文按锚点引用资产：`designing-solutions` 用评分卡、`auditing-wiki` 用优先级公式、`distilling-knowledge` 用判定表。
- **P2 回归演练**：新增 `drills/<group>/`（drill-cases 用例 5/4 个 + assertions 断言清单，分机械项 A/B/C 与人工项 D 两层）与随插件分发的 `tools/_verify_<group>.py` 自校验脚本（从脚本位置推断插件根，无本机绝对路径）。
- `build_plugins.py` 扩展：`output-style.md` 源改安装到 `output-styles/`（不在 assets 重复）、drills 复制、verify 脚本纳入白名单、README 生成版本行与新结构说明、技能与规则引用改写统一。`validate.py` 增加 output-style / drills / verify 结构校验。规则复制同时走 `rewrite_paths`，修复 `~/.claude/tools/` 未被改写的问题；`doclint.py` 引用归一为项目侧可选资产。
- 校验：dev `_verify` 52 PASS / 0 FAIL、wiki `_verify` 47 PASS / 0 FAIL、marketplace `validate.py` 96 PASS / 0 FAIL。

## 2026-12-13 — P0 专业化补强：清外部依赖、规则瘦身、补快查资产

- `dev-workflow` 升至 v1.0.2、`wiki-studio` 升至 v1.0.1。规则改为按分组白名单复制：`dev-workflow` 17 → 12 份（仅保留技能直接引用及 `java-backend` / `vue-frontend` 传递依赖的 `general-coding`、`spore-ddd-layers`），`wiki-studio` 17 → 2 份（仅 `personal-wiki`、`documentation-convention`）。
- 新增事实源资产 `claude-config/assets/dev-workflow/doc-spec-quickref.md`，把原先外链的 `docs/DOC_SPEC.md` B.10 / B.14 / E.4 骨架和 `doclint.py` 自检改为随插件分发的快查契约；`project-context.md` 与项目 `CLAUDE.md` / `AGENTS.md` 降级为可选运行时输入。
- `build_plugins.py` 新增：分组规则白名单、`assets/<group>/` 复制、构建期外部依赖改写（技能与规则同步处理）、插件 README 前置数据契约声明。`WIKI_ROOT/90-规则/` 下的 `AGENTS.md` / `CONVENTION.md` / `写作规范.md` / `Diátaxis-四象限参考.md` 明确为 wiki-studio 的运行时前置数据。
- 清除插件内硬编码的本机路径 `D:\ai_project_workspace\3.0\docs\DOC_SPEC\`；`tools/validate.py` 支持解析 `${CLAUDE_PLUGIN_ROOT}/assets/...` 引用。校验结果 PASS 72 / FAIL 0。
- README、安装手册、维护指南与事实源 README 同步版本、组成、前置契约与白名单纪律。

## 2026-12-13 — 插件化收口：新增两个自包含插件并同步文档

- 新增 `dev-workflow` v1.0.1：15 个技能、17 份规则、2 个工具。规则与工具随插件分发，内部引用统一改写为 `${CLAUDE_PLUGIN_ROOT}/...`；本机实测 15 技能可识别，Always-on 约 1,424 tok，cache 内 11 个资源引用全部解析。
- 新增 `wiki-studio` v1.0.0：知识库审计、PARA 分类、页面编译、知识蒸馏 4 个技能，同结构自包含；4 技能与运行时变量说明通过静态校验。
- 事实源新增 `claude-config/tools/build_plugins.py`：从 rules/skills/tools 构建插件并自动登记双市场清单；tools 采用白名单（仅 `check-fqn.py` / `fix-fqn.py`），避免把含本机路径的维护脚本分发出去；两份根目录规则注入运行时环境变量解析说明。
- 目录变量 `NOTES_ARCHIVE` 更名为 `WORK_ARCHIVE`；该目录约 5.6 万文件且含敏感区，只作只读回退，不迁移、不写入。
- `README.md`、`docs/安装手册.md`、`docs/维护指南.md`、`claude-config/README.md` 同步三个插件的安装命名空间、版本更新（同版本不会重装，需升版）、构建发布流程与新增排障项。

## 2026-12-11 — 编写独立安装手册

- 新增 `docs/安装手册.md`：固定参数表、SSH/gh 双认证路径、Claude 三种安装写法、Codex 会话内与终端写法、四步验证清单（含资金三件套）、更新卸载命令、7 条故障排查、维护者发布流程。
- README 的 GitHub 安装段落改用真实地址 `git@github.com:scdays/marketplace.git`，清除 `<owner>` 与 `scdays163` 占位；指向安装手册。
- 明确两个高频错误：`@` 后是市场名 `scday-ai-marketplace`；插件安装后调用为 `/sinan-pm:product-pm`。

## 2026-12-11 — 补充 GitHub 分发安装说明

- README 新增「推送 GitHub 后：原生 /plugin 安装」：Claude `/plugin marketplace add <owner>/marketplace` + `/plugin install sinan-pm@scday-ai-marketplace`，Codex `/plugins` 与终端等价写法，私有仓库认证前提，版本更新命令。
- 明确市场名 `scday-ai-marketplace` 来自 manifest 的 `name` 字段，与 GitHub 仓库名无关；安装后需重启会话。

## 2026-12-11 — 初始建库

- 按 Claude / Codex 官方 marketplace 结构建立仓库骨架：根级双市场清单、`plugins/`、`skills/`、`templates/`、`tools/`、`docs/`。
- 迁入 `sinan-pm` v1.19.25 作为首个插件：agent 人格、product-pm 技能及 11 份知识资产、output-style、双 manifest。
- 新增 `tools/validate.py`（清单与资产路径校验）与 `tools/new_plugin.py`（脚手架 + 自动登记）。
- 明确与 `claude-config` 仓库的职责边界：本仓库负责发布态资产，不重复维护日常技能实体。

