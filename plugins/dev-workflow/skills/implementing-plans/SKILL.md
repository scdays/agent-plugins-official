---
name: implementing-plans
description: 实施段多代理自动化编排。当用户说 /implementing-plans、"开始实施"、"进入实施"、"自动化开发这条线"、对已定稿工作线说开始编码时使用。前提：该线 01/02/03 已定稿（方案门已过）；未定稿先走 /analyzing-requirements 与 /designing-solutions。主会话任编排者，派编码/校验/测试代理，人守需求门、方案门、合入门。
---

# /implementing-plans 实施段多代理编排

规划段编排（从一句话需求开始）走 `/orchestrating-automated-development`；本技能承接设计定稿之后的实施段。

## 前置检查（任一不过即停并说明）
1. 单写手确认：向用户确认当前没有其他会话在同仓库工作，避免工作区互踩。
2. 01/02/03 均已定稿（frontmatter status=已定稿）；读 02 的落点清单、兼容性节（零修改清单）、待补清单，读 03 的 D/C/用例系列。
3. 02/03 待补清单逐条安排：能由编码代理首任务核实的列入第 0 步；需要用户拍板的（配置 key 等）先取得拍板，拍板结果回灌文档并记 README 阶段日志。
4. 预存红灯基线定位（${CLAUDE_PLUGIN_ROOT}/rules/workflow/unit-testing.md 口径 + 该仓库既有基线）。

## 角色与规则
- **主会话 = 编排者 + 单写手**：README 阶段日志、frontmatter、状态推进、04/05/06 文档只由主会话写；子代理一律不写档案。
- **编码代理（串行，一批次一个）**：brief 四要素 = 任务书（02 落点清单，精确到方法签名与文件路径）+ 规则文件路径（domain/java-backend.md / domain/vue-frontend.md / universal/general-conduct.md）+ 03 的 C 系列自检清单 + 禁止事项；出口物 = 代码 + 单测 + 自检逐条结果。
- **校验代理（只读，可并行多维）**：规则符合性（java-backend/vue-frontend 逐条）｜契约符合性（03 D 系列逐条核对实现）｜需求追溯（FR↔落点↔AC 无空行）；涉整单事务时加"事务传播与回滚"专项。
- **测试代理（两段式）**：先 `-Dtest` 定向跑新用例 → 后全量 `-DskipTests=false` 回归；brief 必带预存红灯清单与分开列报口径；损坏样例按 03 构造约定生成。

## 禁止事项（逐条写入每个子代理 brief）
- 旧接口与复用段零修改（按 02 兼容性节清单执行，git diff 验证）。
- 中文 .vue 一律 Edit 精确修改，禁 Write 整文件直写。
- 不碰约定范围外模块与文件；git add 精确到文件。
- 接口与字段以代码事实为准，禁止编造；查不到标【未核实】并停下报告。
- 子代理不写 README / frontmatter / 规则文件。
- 子代理不执行 git commit / push：改动留工作区，主会话在测试报告经用户确认后按提交规范提交。

## 流水线
1. 第 0 步：待补项兑现（编码代理首任务），结果回灌 02/03 待补清单。
2. P1 后端：按 02 落点顺序执行（领域组件 → service 编排 → UI 端点 → DDL/groovy → U 系列单测）。
3. 校验（并行多维）→ 违规清零；未清零退回编码代理修复并记录轮次。
4. 测试（两段式）→ 按 ${CLAUDE_PLUGIN_ROOT}/rules/workflow/unit-testing.md 口径报告。
5. P2 前端：同构一轮（校验 → 测试）。
6. 主会话过门：出 04-评审报告（D 系列转 ☑ + C 系列结果 + 问题清单 S1-S4）→ 05-测试报告 → 06-待联调清单（E 系列与环境依赖项）→ README 阶段日志 + 状态推进（实施中→待合入）→ 执行 ${CLAUDE_PLUGIN_ROOT}/assets/doc-spec-quickref.md#E.4 自检。
7. 合入门：交用户终审 04/05；放行后按提交规范 commit（精确 add），再走 /preparing-releases。

## 失败即停
任一环节连续 2 轮未过即停，向用户报告卡点与证据，不静默降级、不跳过门禁。

## 记录
每代理轮次记入工作线 README 阶段日志（代理数、返工轮次、时长/token 若可得）。
