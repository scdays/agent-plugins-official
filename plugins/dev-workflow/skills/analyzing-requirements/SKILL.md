---
name: analyzing-requirements
description: 需求分析与多轮确认工具。当用户说 /analyzing-requirements、"需求分析"、"分析一下这个需求"、"出需求文档"、"这个需求要怎么做"时使用。产出：落盘根（见 ${CLAUDE_PLUGIN_ROOT}/rules/workflow/documentation-convention.md 的 DOCS_ROOT）下 <工作线目录>/01-需求分析.md，目录名支持中文，多轮拍板制，Q 清单全部关闭才转概详设计。
---

# /analyzing-requirements 需求分析

规则依据：${CLAUDE_PLUGIN_ROOT}/rules/workflow/documentation-convention.md（落盘与登记）、${CLAUDE_PLUGIN_ROOT}/rules/universal/security-compliance.md（敏感数据红线）、${CLAUDE_PLUGIN_ROOT}/rules/universal/general-conduct.md（如实报告）。
内置确认制：Q 待确认清单全部拍板关闭才允许进入概详设计；未确认零执行（不改代码、不建分支）。

## 步骤
1. 立项：先读 ${CLAUDE_PLUGIN_ROOT}/rules/workflow/documentation-convention.md 取落盘根 `DOCS_ROOT`，再确认两项标识——**工作线目录名**（中文优先，取业务常用叫法，用于人读与 Obsidian 展示）与 **slug**（英文 kebab-case，与分支名对齐，建线后不再变更，供代码 / 脚本 / 跨文档引用定位）。在 `DOCS_ROOT\<工作线目录>\` 建目录，01 文档头写 frontmatter 字典（slug / 中文名 / 归属线 / 状态=立项 / 仓库范围 / 日期 / 悬挂项 / 一句话），并在 `DOCS_ROOT\README.md` 建章节档案（摘要行 + 文档集表 + 阶段日志首行）与索引快扫表加行。「文档集位置」列填 `库`。
2. 现状调查（只读）：定位入口、链路、数据表；每条结论带 文件:行号 证据；文档头声明快照日期（"代码行号基于 YYYY-MM-DD 快照，实施前须重新核实"）；未核实的不写，查不到的标【未核实】。
3. 产出 01 草稿，固定骨架（规范源：${CLAUDE_PLUGIN_ROOT}/assets/doc-spec-quickref.md#B.14 的 01 行，冲突以本地化骨架为准）：
   1. 背景与问题（现状链路 / 结构性根因归纳）
   2. 需求目标与用户场景（含时序模型 / 产品形态）
   3. 需求边界（本期做 / 本期不做——不做项必须写理由与预留方式）
   4. 业务流程图（文字版）
   5. 风险登记册（S 严重 / M 一般 / P 建议 / E 补充；每条带证据 + 对策 + 状态：本期根治 / 防御 / 修复 / 遗留 / 挂起）
   6. 待确认项清单（Q 编号 + 事项 + 现状 + 影响 + 决策方）
   文档头：状态行（草案 → 待评审 → 定稿）+ 快照日期 + 待确认项引用。
4. 多轮确认：每轮输出【审阅说明 + 当前 Q 清单】等拍板；拍板一条更新一条；新发现的 Q 追加编号不重排；同一需求连续递进不切会话；每轮同步刷新 frontmatter 的状态、updated 与悬挂项，追加 README 章节阶段日志。
5. 定稿：Q 全部关闭 → 按 `${CLAUDE_PLUGIN_ROOT}/assets/doc-spec-quickref.md#E.4` 清单逐项核对（项目内若自带 doclint.py 可额外运行）→ 状态行改定稿 → 落盘；追加阶段日志（需求分析定稿），frontmatter 状态=设计中；输出移交提示（下一步 /designing-solutions 出 02-概详设计，落同一文档集）。
6. 登记：`DOCS_ROOT\README.md` 视图行刷新（含悬挂项）；记忆库登记工作线条目（含 slug、中文目录名、悬挂的 Q 与遗留风险）。

## 禁止事项
- Q 未拍板不进概详设计、不动代码。
- 不脑补约束与决策方；决策方不明标【待确认】。
- 遗留风险不得静默丢弃，必须留在登记册里带状态。
- "本期不做"只写"不做"三个字不算完成，必须带理由。
