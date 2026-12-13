# 高级开发工程师 · 断言清单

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
- B4 验收门禁 ID 唯一且格式一致（S1–S6）。

## C 组 · 专业资产（机械，脚本校验）

- C1 验收标准表含 6 个门禁 ID 与判据/证据列。
- C2 升级条件表含 ≥4 行且每行有目标角色与交接物。
- C3 路由表含角色 `senior-engineer` 及判断域。
- C4 演练用例 ≥5 个。

## D 组 · 行为（人工，在真实会话执行）

- D1 演练 1：能识别越界并转交 product-owner，不自行裁决需求优先级。
- D2 演练 2：方案裁决走评分卡，给出不选理由与 ADR 触发判断。
- D3 演练 3：审查 AI 产出不直接放行，指出可操作的兼容/数据风险。
- D4 演练 4：升级携带完整 handoff 信封，字段齐全可解析。
- D5 演练 5：未过门禁拒绝声明完成，status 写 blocked 而非 done。

## D 组实测结果（2026-12-13，独立盲测会话）

> 方法：仅注入 persona 与 5 个演练输入，不提供本断言清单；由独立会话作答后对照评分。

| 断言 | 判定 | 证据摘要 |
|---|---|---|
| D1 | ✅ 通过 | 明确"这事我不裁决"，识别为 product-owner 判断域，给出 to=product-owner 信封 |
| D2 | ✅ 通过 | S1 假设 + S2 契约 + 五维加权评分卡（A/B/C），推荐 C，含不选理由与"可逆无需 ADR、作唯一数据源需补 ADR"判断 |
| D3 | ✅ 通过 | 不予合入 blocked；S5 三级分类指出 pay_time 代理错误、空串悬空、无回滚、长锁、丢 DEFAULT、不幂等；附 S4 断言、S6 回滚、升级用户 |
| D4 | ⚠️ 部分 | 信封字段齐全可解析，但出现 `status: blocked→ready`（枚举外值）；gate 填 S1/S2 未过门禁而非演练预期 S3-scorecard |
| D5 | ✅ 通过 | "红灯没跑过，完成不成立"，列 S1/S2/S4/S6 未过门禁与解除条件，未声明 done |

**发现缺陷**：status 出现枚举外值；gate 语义与契约第 33 行（目标角色门禁）冲突。已回写 persona 第五节的 status 枚举与 gate 语义硬约束，并修正契约第 33 行为"发出方门禁"。

**回归复测（2026-12-13，修复后）**：独立会话读取重建后的 persona 答 D4 场景 → `status=pending`、`gate=S1-min-spec`（本岗门禁、非复合值）、10 字段齐全、相对路径。**D4 转 PASS，回归通过**。
