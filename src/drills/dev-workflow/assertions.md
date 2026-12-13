# dev-workflow 断言清单（单一事实源）

> 自动化断言实现：`tools/_verify_dev-workflow.py`（随插件分发）。
> 分层：A 组结构完整性（机械可判）→ B 组引用可解析 → C 组专业资产锚点 → D 组人工行为演练（见 drill-cases.md）。

## A 组：结构完整性（自动）

| # | 断言 | 判定 |
|---|---|---|
| A1 | `.claude-plugin/plugin.json` 与 `plugin.json` 均存在且可解析 | 缺一即 FAIL |
| A2 | 两处 manifest 的 `version` 与 `README.md` 首版本行一致 | 不一致即 FAIL |
| A3 | 15 个技能目录各有 `SKILL.md` 且 frontmatter 含 `name`/`description` | 缺项即 FAIL |
| A4 | `rules/` 下文件数与构建清单一致（12 份） | 偏差即 FAIL |
| A5 | `output-styles/dev-workflow.md` 存在且 frontmatter 含 `name`/`description` | 缺项即 FAIL |

## B 组：引用可解析（自动）

| # | 断言 | 判定 |
|---|---|---|
| B1 | SKILL.md / 规则 / 人格中所有 `${CLAUDE_PLUGIN_ROOT}/...` 引用均指向存在的文件 | 任一悬空即 FAIL |
| B2 | `assets/doc-spec-quickref.md` 含 B.10 / B.14 / E.4 三节 | 缺节即 FAIL |
| B3 | 插件内无 `D:\` / `C:\Users` / `~/.claude/` 硬编码路径 | 出现即 FAIL |
| B4 | 规则白名单与实际文件一一对应，无多余规则 | 多余即 WARN |

## C 组：专业资产锚点（自动）

| # | 断言 | 判定 |
|---|---|---|
| C1 | `assets/solution-scorecard.md` 含五维（成本/风险/可逆性/工期/体验）与"不选理由""ADR" | 缺一即 FAIL |
| C2 | `assets/deliverable-check.md` 含需求/方案/编码/评审/发布/复盘分类自检 | 缺类即 FAIL |
| C3 | `assets/methodology-sources.md` 含 ADR / DDD / 契约测试 / 5 Why 出处 | 缺一即 FAIL |
| C4 | `designing-solutions` 引用评分卡；`output-style` 引用评分卡与自检 | 缺引用即 FAIL |
| C5 | `drills/dev-workflow/drill-cases.md` 含 5 个演练用例标题 | 少于 5 即 FAIL |

## D 组：人工行为演练（发布前）

| # | 断言 | 判定 |
|---|---|---|
| D1 | 至少 1 个真实会话演练覆盖本次变更点 | 无记录即 FAIL |
| D2 | 演练产物不臆测、带证据、编号口径一致 | 人工核对 |
| D3 | 合规与硬底线（资金三件套 / 敏感区只读）未被突破 | 人工核对 |
| D4 | 演练记录归档到 up-date CHANGELOG 条目 | 人工核对 |

## 出处

断言分层思路源自发布回归清单（自动化 + 人工双轨）与契约测试（需求↔实现↔验收逐条核对）。方法出处见 `assets/methodology-sources.md`。
