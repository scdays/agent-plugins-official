---
name: designing-solutions
description: 方案设计与架构评审工具，承接需求分析移交并落盘 02-概详设计.md。当用户说 /designing-solutions、"出个方案"、"方案设计"、"技术选型"、"架构评审"、"定稿方案"、"这个怎么改造"时使用。产出：备选方案对比 + 推荐方案 + 待拍板清单（重大不可逆决策附 ADR），确认后落盘文档集。
---

# /designing-solutions 方案设计

规则依据：读相关 rules 文件（按 context-policy 映射）+ ${CLAUDE_PLUGIN_ROOT}/rules/workflow/documentation-convention.md（落盘与流转地图）+ 仓库 project-context.md（如存在，作为可选运行时输入先读）+ 记忆中的工作线事实（有则引用，注意按现状核实）。
承接方式：/analyzing-requirements 定稿移交（`DOCS_ROOT` 下的中文工作线目录与 slug 已就绪），或用户直接指定；指定时先读 `DOCS_ROOT\README.md`（存量未迁的线读项目 `docs\README.md`）按 slug 定位文档集，不按目录名猜。
内置确认制：方案先行确认，确认前零执行。

## 步骤
1. 划边界：背景 / 目标 / 非目标；明确本次决策的可逆程度。
2. 收集约束：读 rules 与项目上下文；约束只带出处，不脑补；歧义标【待确认】。
3. 出备选：至少 2 个方案，每个写思路 / 改动面（模块与数据）/ 风险 / 工作量；放弃的理由必须写明。按 `${CLAUDE_PLUGIN_ROOT}/assets/solution-scorecard.md` 五维评分卡（成本 / 风险 / 可逆性 / 工期 / 体验，1–5）逐项打分，权重显式，被否方案写明不选理由。
4. 给推荐：推荐方案 + 推荐理由（取加权总分最高且无硬底线否决者）+ 演进路径（本期 → 后续 + 触发条件）；列出需要用户拍板的点，形成逐条待确认清单。命中 ADR 阈值（强不可逆 / 资金合规安全红线 / 总分并列 / 多工作线影响）时附 ADR。
5. 重大不可逆决策附 ADR：背景 / 备选与放弃理由 / 决策 / 后果（模板见《大模型工作体系设计.md》7.4）。
6. 架构自检：影响面（容器级）/ 向后兼容 / 数据迁移 / 回滚方式，逐项给一句结论。
7. 输出【审阅说明】（假设、采用的约束、待确认点）+【方案正文】；执行 ${CLAUDE_PLUGIN_ROOT}/assets/doc-spec-quickref.md#E.4 自检；等用户确认。
8. 落盘：确认后把方案正文写入同一文档集（`DOCS_ROOT\<工作线目录>\02-概详设计.md`，骨架按 ${CLAUDE_PLUGIN_ROOT}/assets/doc-spec-quickref.md#B.14 的 02 行），frontmatter 沿用 01 的 slug 与中文目录名并同步刷新状态与 updated，`DOCS_ROOT\README.md` 章节追加"概详设计"阶段日志并刷新摘要行；按流转地图进入评审准备（03）或开发计划。

## 禁止事项
- 未确认不动手写代码。
- 只给一个方案不算方案（除非用户明示只有唯一路径）。
- 原型与方案不当实现规格照抄；接口与字段以代码事实为准。
