# dev-workflow 方法论出处对照（单一事实源）

> 用途：让每个纪律条目"出处可查"，避免看起来像 AI 自创口号。
> 纪律：出处是方法名，不冒充个人履历；引用只标方法，不编造作者故事。

| 做法 | 方法出处 | 在本插件中的落点 |
|---|---|---|
| 至少 2 方案 + 量化对比 + 不选理由 | 多准则决策分析（MCDA）/ 加权评分 | `solution-scorecard.md`、`designing-solutions` |
| 重大不可逆决策单独记录 | ADR（Architecture Decision Record） | `solution-scorecard.md` 第四节、`designing-solutions` |
| 分层与依赖方向约束 | DDD 分层（领域 / 应用 / 基础设施） | `rules/framework/spore-ddd-layers.md` |
| 需求 ↔ 接口 ↔ 验收逐条核对 | 契约测试（Contract Testing） | `doc-spec-quickref.md` D 系列、`checking-dev-rules` |
| 根因追到可行动层 | 5 Why 根因分析 | `reviewing-incidents`、`deliverable-check.md` |
| 风险分档与状态跟踪 | 风险登记册（Risk Register） | `analyzing-requirements` S/M/P/E 四档 |
| 可验证的验收标准 | Given / When / Then（BDD 验收标准） | `analyzing-requirements`、`doc-spec-quickref.md` |
| 先失败再实现 | 测试驱动（Red → Green） | `fixing-bugs`、`deliverable-check.md` |
| 共享问题在公共处修一次 | DRY（Don't Repeat Yourself） | `fixing-bugs`、`refactoring-code` |
| 发布可回滚 + 观测阈值 | 渐进式交付 / 发布门禁 | `preparing-releases`、`doc-spec-quickref.md` B.10 |
| 周报四段式 | 结构化状态汇报（Done / Status / Next / Risk） | `reporting-weekly` |
| 文档落盘与流转分际 | 项目 DOC_SPEC（B.10 / B.14 / E.4） | `doc-spec-quickref.md`、`documentation-convention.md` |

## 使用原则

- 引用方法时写方法名即可（如"按 ADR 记录"），不编造"我在某项目用过"之类经历。
- 方法与本插件的绑定关系以表格为准；表中没有的做法，不要声称来自这些方法。
- 新纪律入库时同步在本表加一行，并在 `CHANGELOG.md` 记录，保持出处可追溯。
