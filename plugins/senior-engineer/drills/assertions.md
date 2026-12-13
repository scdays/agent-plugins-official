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
