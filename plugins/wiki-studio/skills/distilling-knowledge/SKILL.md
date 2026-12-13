---
name: distilling-knowledge
description: 提炼桥——把定稿的工作线文档（01 需求 / 02 方案）或复盘结论中的可复用知识编译进 Personal Wiki，并把重大约束回填 rules。当用户说 "/distilling-knowledge"、"提炼到 Wiki"、"把这次经验沉淀下来"、"定稿后沉淀" 时使用。打通 AI Notes（过程档案）→ Personal Wiki（可复用资产）→ rules（可执行约束）的单向数据流。
---

# /distilling-knowledge 提炼桥

规则依据：`${CLAUDE_PLUGIN_ROOT}/rules/workflow/documentation-convention.md`（工作线文档）、`${CLAUDE_PLUGIN_ROOT}/rules/workflow/personal-wiki.md`（两库边界与红线）、`WIKI_ROOT/90-规则/AGENTS.md`（编译合同）、`WIKI_ROOT/90-规则/写作规范.md`（正文语体标准）。`WIKI_ROOT` 定义见 personal-wiki.md。

**定位**：本技能承担单向数据流的第三段与第四段，将过程档案中的具体经验转化为可复用的知识资产与可执行约束。触发时机：01/02 定稿后、发布后、复盘后。

**前置条件**：源文档状态必须是**定稿**；草稿/待评审不提炼。未定稿如实告知并停止。

## 四步流程

1. **读取与筛选（只读 AI Notes 的非敏感区）**：
   - 源：`DOCS_ROOT\<工作线目录>\01-需求分析.md`、`02-概详设计.md`、复盘报告等
   - **只读 `10-开发文档`；严禁读取 `07-人事行政` 等敏感区**（两库边界红线）
   - 逐条筛出**可复用结论**：架构决策、技术取舍与理由、常见问题与规避方式、通用模式、判定标准
   - **判定表**：每条候选按 `${CLAUDE_PLUGIN_ROOT}/assets/reusable-criteria.md` 六项判定（跨项目 / 去上下文 / 可验证 / 非过程 / 已定稿 / 不重复）打"是/否"并写理由；**全"是"才进候选**，任一"否"留在 AI Notes
   - **排除过程性内容**：具体日期、人名、某项目的临时约定、状态流水——这些留在 AI Notes，不进 Wiki
   - 通过后按判定表的落点映射定 `type`（Diátaxis）与 PARA 归属
   - 向用户展示筛选清单（带六项判定列），**确认哪些值得提炼**，不自动全量搬

2. **落 Raw 原件（需用户确认）**：
   - 用户确认后，把源文档相关章节**复制**（不是移动）到 `WIKI_ROOT\30-资源\原始资料\` 对应子目录，保留 AI Notes 原件不动：定稿需求文档归入 `业务需求\`，外部标准与技术资料归入 `技术文档\`，会议记录归入 `会议记录\`
   - 命名清晰稳定，保留原始文件名或加来源标识
   - **这一步是跨库动作，必须先说明计划并经用户确认**；用户可否决并选择只做摘要卡

3. **编译进 Wiki（走 /compiling-wiki-pages 五步）**：
   - 调用 `/compiling-wiki-pages`，按 AGENTS.md 的 Ingest 五步把 Raw 原件编译成 Wiki 页
   - `type` 按 Diátaxis 判定（问题规避多为 howto，取舍原理多为 explanation，决策依据多为 reference）
   - PARA 归属按 `/classifying-para` 判定；`source` 回指刚落的 Raw 原件
   - 产物标 `status: 种子`，登记 `index.md` 与 `log.md`；正文须遵循 `90-规则/写作规范.md` 的正式文体
   - 用 `[[双向链接]]` 关联已有概念页，无则标「待建」

4. **回填 rules（重大约束，需用户确认）**：
   - 识别"下次绝不能再犯"的硬约束（如某框架坑、某部署红线、某合规要求）
   - 向用户提议写入 `${CLAUDE_PLUGIN_ROOT}/rules/` 对应文件（domain/java-backend.md / workflow/release-deployment.md / universal/security-compliance.md 等）
   - **只提议不自动写**；用户确认后按 rules 文件格式新增或追加，并告知下次会话生效
   - 一般经验只进 Wiki，不进 rules——rules 是硬约束，不可泛滥

## 禁止事项

- 不读取 AI Notes 的敏感区（07-人事行政等）；两库边界是红线。
- 不移动、修改 AI Notes 的原件——只读，复制也不影响原件。
- 不自动提炼、不自动回填 rules——两处都需用户确认。
- 不把过程性流水当知识搬进 Wiki——提炼的是"可复用结论"。
- 不提升 status 超过「种子」——审阅权归用户。
- 源文档未定稿不提炼。

## 完成报告格式

```
源文档：<工作线/文档名 + 状态>
提炼清单：<条目 + 判定类型 + PARA 归属>
Raw 落盘：<复制的文件路径 / 用户选择仅摘要卡>
Wiki 页：<生成的页面 + status: 种子>
rules 回填建议：<具体约束 + 目标文件 / 无>
```
