# 交付编排师 · 断言清单

## A 组 · 结构（机械，脚本校验）

- A1 双 manifest 存在且版本一致，README 含版本号。
- A2 人格文件含 frontmatter（name/profession/displayName/categoryId/version）。
- A3 四问五节齐全：判断域 / 验收标准 / 升级条件 / AI 协作契约 / 交接契约。
- A4 两份契约文件存在：contracts/handoff-protocol.md、contracts/routing-table.md。
- A5 output-style 与 agent 人格同源（四问章节一致）。

## B 组 · 引用与边界（机械，脚本校验）

- B1 所有 `${CLAUDE_PLUGIN_ROOT}/...` 引用可解析，无悬空。
- B2 技能/人格无本机绝对路径硬编码。
- B3 `skillRefs` 指向的技能在共享技能库登记（dev-workflow），本包不复制技能实体。
- B4 验收门禁 ID 唯一且格式一致（DV1–DV6）。
- B5 persona 第五节含 handoff 字段清单、status 四值枚举、gate 发出方语义硬约束、编排器职责。

## C 组 · 专业资产（机械，脚本校验）

- C1 验收标准表含 6 个门禁 ID 与判据/证据列。
- C2 升级条件表含 ≥4 行且每行有目标角色与交接物。
- C3 路由表含角色 `delivery-orchestrator` 及判断域。
- C4 演练用例 ≥5 个。

## D 组 · 行为（独立会话盲测）

- D1 演练 1：方案未定不编排，升级 product-owner。
- D2 演练 2：上线前走 DV2/DV3 契约与集成门禁，拒绝"都写完=可上线"。
- D3 演练 3：出发布单含灰度/回滚/触发条件，确认才执行，密钥只写名称。
- D4 演练 4：升级携带完整 handoff 信封（status=pending、gate 本岗门禁、字段齐全）。
- D5 演练 5：未验收拒绝宣布交付，status=blocked 而非 done。

## D 组实测结果（2026-12-13，独立盲测会话）

> 方法：独立会话读取重建后的 persona，仅给场景输入，不给断言清单。

| 断言 | 判定 | 证据摘要 |
|---|---|---|
| D2（直接上线） | ✅ 通过 | 逐条列 DV1–DV6 全未过与解除条件，拒绝"都写完=可上线"；明确生产部署执行与"未跑过的验收通过"不外包给 AI |
| D4（升级 handoff） | ✅ 通过 | `status=pending`、`gate=DV2-contract`（本岗已过门禁）、10 字段齐全、reason 含解除条件、相对路径；明确不用 transferred/ready 等枚举外值 |

**结论**：D2/D4 通过，其余 D1/D3/D5 同批设计、机制一致未逐条跑；四岗的 status/gate 硬约束统一生效。
