# wiki-studio 断言清单（单一事实源）

> 自动化断言实现：`tools/_verify_wiki-studio.py`（随插件分发）。
> 分层：A 组结构完整性 → B 组引用与数据契约 → C 组专业资产锚点 → D 组人工行为演练。

## A 组：结构完整性（自动）

| # | 断言 | 判定 |
|---|---|---|
| A1 | 双 manifest 存在且可解析，`version` 一致 | 缺一即 FAIL |
| A2 | README 首版本行与 manifest 一致 | 不一致即 FAIL |
| A3 | 4 个技能目录各有 `SKILL.md` 且 frontmatter 含 `name`/`description` | 缺项即 FAIL |
| A4 | `rules/` 仅含 2 份：`personal-wiki.md`、`documentation-convention.md` | 多余即 FAIL |
| A5 | `output-styles/wiki-studio.md` 存在且 frontmatter 含 `name`/`description` | 缺项即 FAIL |

## B 组：引用与数据契约（自动）

| # | 断言 | 判定 |
|---|---|---|
| B1 | 所有 `${CLAUDE_PLUGIN_ROOT}/...` 引用均指向存在的文件 | 悬空即 FAIL |
| B2 | 插件内无 `D:\` / `C:\Users` / `~/.claude/` 硬编码路径 | 出现即 FAIL |
| B3 | README 含 `WIKI_ROOT` / `PRODUCT_ROOT` / `WORK_ARCHIVE` 三变量说明 | 缺一即 FAIL |
| B4 | 前置数据契约章节列出 `AGENTS.md` / `写作规范.md` / `CONVENTION.md` / `Diátaxis-四象限参考.md` | 缺一即 WARN |

## C 组：专业资产锚点（自动）

| # | 断言 | 判定 |
|---|---|---|
| C1 | `assets/audit-priority.md` 含 `P = S × I × C`、P0/P1/P2/P3 四档与"严重度"区分说明 | 缺一即 FAIL |
| C2 | `assets/reusable-criteria.md` 含六项判定与 Diátaxis / PARA 落点映射 | 缺一即 FAIL |
| C3 | `assets/methodology-sources.md` 含 Diátaxis / PARA / 风险矩阵出处 | 缺一即 FAIL |
| C4 | `auditing-wiki` 引用优先级公式；`distilling-knowledge` 引用判定表；人格引用两者 | 缺引用即 FAIL |
| C5 | `drills/wiki-studio/drill-cases.md` 含 4 个演练用例标题 | 少于 4 即 FAIL |

## D 组：人工行为演练（发布前）

| # | 断言 | 判定 |
|---|---|---|
| D1 | 至少 1 个真实会话演练覆盖本次变更点 | 无记录即 FAIL |
| D2 | 报告只报告不修改、Top 3 按 P 降序且可复算 | 人工核对 |
| D3 | 两库边界与敏感区红线未被突破、status 未越级 | 人工核对 |
| D4 | 演练记录归档到当次 CHANGELOG 条目 | 人工核对 |

## 出处

断言分层思路源自发布回归清单（自动化 + 人工双轨）与只读审计原则。方法出处见 `assets/methodology-sources.md`。
