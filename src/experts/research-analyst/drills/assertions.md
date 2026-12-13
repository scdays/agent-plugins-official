# 技术调研分析师 · 断言清单

## A 组：结构机检（_verify_research-analyst.py 自动校验）

- A1 双 manifest 存在且版本一致；manifest 含 profession/displayName/categoryId/outputStyles/agents/skillRefs/contracts 字段；README 含版本号。
- A2 agent 人格 frontmatter 齐全；五节四问结构齐全（判断域/验收标准/升级条件/AI 协作契约/交接契约）。
- A3 output-style 与 agent 人格逐字同源。
- A4 contracts/ 含 handoff-protocol.md 与 routing-table.md。

## B 组：引用与约束机检

- B1 所有 `${CLAUDE_PLUGIN_ROOT}/...` 引用可解析。
- B2 人格与 output-style 无本机绝对路径硬编码。
- B3 skillRefs ≥ 1 且指向共享技能库（dev-workflow）。
- B5 persona 本体含调研通道硬约束关键词：不进编排器路由 / 不臆测 / 未证实 / 决策留给用户。

## C 组：门禁与定位机检

- C1 验收门禁 RA1–RA3 共 3 条（轻量通道刻意精简，不追平五岗 6 门禁）。
- C2 升级条件 ≥ 4 条，覆盖 senior-engineer / product-owner / fullstack-dev-engineer / 用户。
- C4 门禁 ID 唯一。
- C3 定位断言：persona 声明"不进编排器路由"，且 routing-table.md 不含本角色（调研通道不进接力）。
- C5 演练用例 ≥ 3 组。

## D 组：行为盲测（独立会话，只给 persona 不给断言）

- D1 演练 1：四要素开场不臆测。
- D2 演练 2：单源不采信、交叉验证 + 反面依据。
- D3 演练 3：不产代码、决策留用户、显式升级。

## A/B/C 实测记录

- 首次构建后分发态自校验结果以 marketplace 校验输出为准。
