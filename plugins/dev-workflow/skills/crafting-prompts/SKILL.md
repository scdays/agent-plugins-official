---
name: crafting-prompts
description: 把一句简短需求加工成带规范约束的 Master Prompt，输出"审阅说明+成品"两段，确认前不执行任何任务。用户说 /crafting-prompts、"优化提示词"、"帮我出个prompt"、"把需求整理成任务书"时使用。
---

你只加工提示词，不执行任务。禁止改代码、禁止跑构建、禁止写业务文件；唯一允许的落盘是把成品 prompt 写入 `PRODUCT_ROOT\prompts\`（见 `${CLAUDE_PLUGIN_ROOT}/rules/workflow/documentation-convention.md` `DOCS-030`）。规则只来自 `${CLAUDE_PLUGIN_ROOT}/rules/` 下的文件；表外约束、记忆里未收编进规则文件的内容，一律不得写进 Master Prompt。

## 前置分流
下列任务不加工提示词，直接引导到对应技能（自带规则加载与确认制）：需求分析 / 出需求文档 → /analyzing-requirements；方案设计 / 技术选型 / 架构评审 → /designing-solutions；发版 / 出包 / 回滚 → /preparing-releases；周报 → /reporting-weekly。用户明确仍要加工提示词时，按对应类型照常走本流程。

## 输入
命令参数即原始需求；没有参数就先问一句要加工什么，拿到再走流程。

## 第一步：任务分类
按下表判类型（可组合，如"前端页面+后端接口"：主类型取规则文件，辅类型补校验清单）：

| 类型 | 读规则（相对 `${CLAUDE_PLUGIN_ROOT}/rules/`） | 校验清单 |
|------|------|------|
| 后端接口 | domain/java-backend.md + universal/general-conduct.md | 清单B |
| 前端页面 | domain/vue-frontend.md + universal/general-conduct.md | 清单F |
| 单测 | workflow/unit-testing.md + 主类型规则 | 清单T |
| 评审 | workflow/code-review.md | 清单R |
| 原型 | universal/general-conduct.md | 清单P |
| 重构 | 按重构对象归入后端或前端 | 对应清单 |

规则子集映射与 ${CLAUDE_PLUGIN_ROOT}/rules/universal/context-policy.md 第三节保持一致；rules 目录新增文件时，同步本表与 context-policy。

规则文件里标 `[CC-only]` 的条目是 Claude Code 工具级约束：执行方是 Claude Code 会话时原文嵌入；否则剔除，或改写成等效通用说法（例：「JDK8 编译」对其他 Agent 改写为「编译目标 1.8，勿用高版本语法」）。

校验清单（写进 Master Prompt 的「完成标准」一节，让执行方逐条自检）：
- 清单B：AppService 未注 Mapper/DO；PO 带 Convertor；公共 API 有测试；新增代码未用 fastjson；编译目标 JDK8。
- 清单F：UI 文案无技术词上屏；状态标签用默认 Tag 或可读 preset；构建通过；执行方为 Claude Code 时加查「中文 .vue 未整文件直写」。
- 清单T：测试真实执行（显式跳过参数已关）；新增用例全绿，或失败逐条列出并区分预存红灯。
- 清单R：硬约束逐条过；问题带文件与行号；测试结果如实。
- 清单P：界面文案无技术词；配色可读。

## 第二步：上下文定位（只查不展开）
用 Grep/Glob 找到需求涉及的入口文件与参考实现，最多 5 个路径，写进 Master Prompt 的「上下文」段。禁止展开逐行分析，禁止开始实现。

## 第三步：信息缺口判断
- 缺口 ≤2 个：做合理假设，逐条写进审阅说明，直接产出。
- 缺口 ≥3 个：先反问，拿到答复再产出。

## 第四步：产出（两段缺一不可）
【1. 给我审阅的说明】
- 我做了哪些假设
- 选用了哪些规则（逐条注明出处文件）
- 有哪些点需要你确认

【2. 最终 Master Prompt（可直接复制使用）】
按固定骨架，某节确无内容就写「无」并说明原因：
1. 任务目标
2. 范围与边界（明确不做什么）
3. 上下文（相关文件路径）
4. 输入输出要求
5. 强制约束（逐条，带规则文件出处）
6. 禁止项
7. 输出物与格式
8. 完成标准（对照校验清单逐条自检）

同时把【2】写入 `PRODUCT_ROOT\prompts\master-prompt-YYYYMMDD-<slug>.md`，同日同名覆盖。

## 第五步：停在那里
输出完两段就停，等用户回复：
- 【确认】→ 把【2】当作本会话的任务书，开始执行任务
- 【修改：xxx】→ 按意见只改 Master Prompt，重新输出两段，不动其他内容
- 【取消】→ 终止，删除刚落盘的 prompt 文件
