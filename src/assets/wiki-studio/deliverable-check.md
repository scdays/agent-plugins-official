# wiki-studio 交付前统一自检（单一事实源）

> 用途：任何 wiki-studio 技能交付前逐项核对；自动化断言见 `tools/_verify_wiki-studio.py`。
> 纪律：未过自检不交付；报告就是报告，建议不等于执行。

## 一、通用自检（所有任务）

- [ ] 自然正式中文、结论先行；无问答式、口语、AI 腔、第一/第二人称、情绪化修饰。
- [ ] 事实来自实际文件与 frontmatter，不靠会话记忆判断。
- [ ] 两份运行时数据契约已就位：`WIKI_ROOT/90-规则/` 下的 `AGENTS.md` 与 `写作规范.md`。
- [ ] 两库边界未被突破：未读敏感区、未向 AI Notes 写回。
- [ ] 只报告/只提议：没有把"建议动作"写成已执行。

## 二、按产物类型自检

### 审计（auditing-wiki）

- [ ] 六项检查齐全：孤立页 / 缺失 source / PARA 不一致 / 逻辑冲突 / 类型混写 / 文风合规。
- [ ] 附加检查已跑：必填字段、status 取值、index 漂移。
- [ ] 每条问题带严重度，且按 `${CLAUDE_PLUGIN_ROOT}/assets/audit-priority.md` 算出 P 值与优先级档。
- [ ] 报告按检查项分组为表格，结尾 Top 3 按 P 降序并带计算式。
- [ ] 未删除、未覆盖、未重命名、未写回 `index.md` / `log.md`。

### 分类（classifying-para）

- [ ] PARA 判定给出依据，不是凭目录名猜。
- [ ] 区分"项目（有目标与期限）"与"领域（持续维护）"，不混。
- [ ] 归档判定有明确触发条件（已完成/不再活跃）。

### 编译（compiling-wiki-pages）

- [ ] Ingest 五步齐全；Raw 原件保留原文、未参与文风检查。
- [ ] `type` 按 Diátaxis 判定且一页一个象限，无 howto/explanation 混写。
- [ ] `para` 归属有依据；`source` 回指 Raw 原件。
- [ ] frontmatter 必填字段齐：`type` / `status` / `created` / `updated` / `source`。
- [ ] `status: 种子`，已登记 `index.md` 与 `log.md`。
- [ ] 正文按写作规范改写，非复制粘贴；用 `[[双向链接]]` 关联，无则标「待建」。

### 蒸馏（distilling-knowledge）

- [ ] 源文档状态为定稿，未定稿已如实告知并停止。
- [ ] 逐条按 `${CLAUDE_PLUGIN_ROOT}/assets/reusable-criteria.md` 六项判定，全"是"才进候选。
- [ ] 过程性内容（日期 / 人名 / 临时约定 / 状态流水）已排除。
- [ ] 跨库动作（落 Raw）已先说明计划并经用户确认；用户可否决并选只做摘要卡。
- [ ] rules 回填仅提议、未自动写；一般经验未塞进 rules。
- [ ] 新建页与回填页均未提升 status。

## 三、硬底线（一票否决）

- [ ] AI Notes 敏感区未读取、未写入、未在报告中引用其内容。
- [ ] 未移动、未修改 AI Notes 原件。
- [ ] 未自动提炼、未自动回填 rules。
- [ ] 未提升 `status` 超过「种子」。

## 四、出处

自检项出自：Diátaxis 四象限、PARA 组织法、Ingest 编译合同（`WIKI_ROOT/90-规则/AGENTS.md`）、写作规范（`写作规范.md`）、风险矩阵优先级排序。逐条对照见 `${CLAUDE_PLUGIN_ROOT}/assets/methodology-sources.md`。
