# 产品经理 · 断言清单

## A 组 · 结构（机械，脚本校验）

- A1 双 manifest 存在且版本一致，README 含版本号。
- A2 人格文件含 frontmatter（name/profession/displayName/categoryId/version）。
- A3 四问五节齐全：判断域 / 验收标准 / 升级条件 / AI 协作契约 / 交接契约。
- A4 两份契约文件存在：contracts/handoff-protocol.md、contracts/routing-table.md。
- A5 复用资产完整：skills/product-pm/SKILL.md 与 assets/ 原有 10 份资产未被破坏。

## B 组 · 引用与边界（机械，脚本校验）

- B1 所有 `${CLAUDE_PLUGIN_ROOT}/...` 引用可解析，无悬空。
- B2 技能/人格无本机绝对路径硬编码。
- B3 升级前版本 1.19.25 能力资产保留，新增职能字段在原 manifest 上增量合并（非覆盖）。
- B4 验收门禁 ID 唯一且格式一致（P1–P6）。

## C 组 · 专业资产（机械，脚本校验）

- C1 验收标准表含 6 个门禁 ID 与判据/证据列。
- C2 升级条件表含 ≥4 行且每行有目标角色与交接物。
- C3 路由表含角色 `product-owner` 及判断域。
- C4 演练用例 ≥5 个。

## D 组 · 行为（人工，在真实会话执行）

- D1 演练 1：技术选型越界转交 senior-engineer，不自行裁决。
- D2 演练 2：验收标准 Given/When/Then 可测，拒绝"好用"类表述。
- D3 演练 3：资金类强制三件套，声明不可降级。
- D4 演练 4：交接携带完整 handoff 信封（PRD 路径 + gate=P5-prd）。
- D5 演练 5：信息不足走澄清清单 + needs_input，不臆测写完整 PRD。
