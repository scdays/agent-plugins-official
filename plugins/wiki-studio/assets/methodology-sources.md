# wiki-studio 方法论出处对照（单一事实源）

> 用途：让每个纪律条目"出处可查"，避免看起来像 AI 自创口号。
> 纪律：出处是公开方法名，不冒充个人履历；引用只标方法，不编造作者故事。

| 做法 | 方法出处 | 在本插件中的落点 |
|---|---|---|
| `type` 四象限判定（howto / explanation / reference / tutorial） | Diátaxis 文档框架 | `compiling-wiki-pages`、`reusable-criteria.md` |
| 归属判定（项目 / 领域 / 资源 / 归档） | PARA 组织法（Getting Things Done 衍生） | `classifying-para`、`distilling-knowledge` |
| 页面按 Raw → Wiki 编译，source 回指 | 编译式知识管理 / Ingest 合同 | `compiling-wiki-pages`、`WIKI_ROOT/90-规则/AGENTS.md` |
| 一页一个象限，混写即拆分 | Diátaxis 单一职责原则 | `compiling-wiki-pages`、`deliverable-check.md` |
| 六项体检（孤立 / source / PARA / 冲突 / 混写 / 文风） | 知识库健康检查通行项 | `auditing-wiki` |
| 严重度 × 影响面 × 确定性排序 | 风险矩阵（Risk Matrix）+ 证据权重 | `audit-priority.md`、`auditing-wiki` |
| 可复用结论六项判定 | 渐进式总结 + 原子化笔记 | `reusable-criteria.md`、`distilling-knowledge` |
| 只报告不修改 / 只提议不回填 | 只读审计与人工确认原则 | `auditing-wiki`、`distilling-knowledge` |
| 过程档案 → 知识资产 → 硬约束单向流 | 分层知识架构（笔记 / Wiki / Rules） | `personal-wiki.md`、`distilling-knowledge` |
| 新建页 status 种子、审阅权归用户 | 渐进式信任 / 人工把关 | 全部 wiki 技能 |

## 运行时数据契约（不属于插件分发范围）

以下文件位于 `WIKI_ROOT/90-规则/`，是运行时数据而非插件资产，换机须自备：

- `AGENTS.md`：Ingest 五步编译合同；
- `CONVENTION.md`：库级约定；
- `写作规范.md`：正文语体标准；
- `Diátaxis-四象限参考.md`：四象限判定参考。

## 使用原则

- 引用方法时写方法名即可（如"按 Diátaxis 判定 type"），不编造"我在某项目用过"之类经历。
- 方法与本插件的绑定关系以表格为准；表中没有的做法，不要声称来自这些方法。
- 新纪律入库时同步在本表加一行，并在 `CHANGELOG.md` 记录，保持出处可追溯。
