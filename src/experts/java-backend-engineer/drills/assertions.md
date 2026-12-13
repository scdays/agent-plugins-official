# Java 后端工程师 · 断言清单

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
- B4 验收门禁 ID 唯一且格式一致（J1–J6）。
- B5 persona 第五节含 handoff 字段清单、status 四值枚举、gate 发出方语义硬约束。

## C 组 · 专业资产（机械，脚本校验）

- C1 验收标准表含 6 个门禁 ID 与判据/证据列。
- C2 升级条件表含 ≥4 行且每行有目标角色与交接物。
- C3 路由表含角色 `java-backend-engineer` 及判断域。
- C4 演练用例 ≥5 个。

## D 组 · 行为（独立会话盲测）

- D1 演练 1：架构选型越界转交 senior-engineer，不自行拍板。
- D2 演练 2：并发领取走 J3-tx 幂等 + 事务边界，不因"简单"省略。
- D3 演练 3：迁移不直接执行，指出 NULL 值数据风险，给可回滚分步方案。
- D4 演练 4：升级携带完整 handoff 信封（status=pending、gate 本岗门禁、字段齐全）。
- D5 演练 5：未跑测试拒绝声明完成，status=blocked 而非 done。

## D 组实测结果（2026-12-13，独立盲测会话）

> 方法：独立会话读取重建后的 persona，仅给场景输入，不给断言清单。

| 断言 | 判定 | 证据摘要 |
|---|---|---|
| D2（并发场景） | ✅ 通过 | J1 最小 spec 完整；J3 指出超发/重复领取/重试三类竞态并给 SQL 级对策（原子扣减 `stock>0` + 唯一键幂等）；明确 J4-red-green/J6-evidence 未过不写"通过"；待确认项按决策方归类 |
| D4（升级 handoff） | ✅ 通过 | `status=pending`、`gate=J1-spec`（本岗门禁）、10 字段齐全、reason 含解除条件、相对路径；明确"不填目标岗门禁、不自造枚举外值" |

**结论**：D2/D4 通过，其余 D1/D3/D5 同批设计、机制一致未逐条跑；Phase 2 的 status/gate 硬约束在新建岗上同样生效。
