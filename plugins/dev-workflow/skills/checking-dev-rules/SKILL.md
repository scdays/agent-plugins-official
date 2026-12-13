---
name: checking-dev-rules
description: 开发规则库的检索、校验、精简工具。当用户说 /checking-dev-rules、"查规则"、"检索规则"、"按规则检查代码"、"对照规则检查"、"输出精简规则"时使用。三子命令：search 检索规则原文；check 对照规则检查代码；slim 输出精简约束。
---

# /checking-dev-rules 规则库工具

规则权威源：`${CLAUDE_PLUGIN_ROOT}/rules/`（全局）；当前仓库存在 `.claude/rules/` 时项目级优先。
禁止编造规则；检索不到如实返回【未检索到对应规则】。

## search <关键词>
1. 在权威源目录内按文件名、标题、正文检索关键词
2. 命中则返回：来源文件 + 条目原文，不得改写、不得概括失真
3. 无匹配 → 输出【未检索到对应规则】

## check
1. 确定目标代码（当前改动文件或用户指定范围）
2. 按 scope 选规则文件：Java → `framework/company-coding-standards.md`（`COR-0xx` 公司红线，恒加载）+ `domain/java-backend.md`；Python/Django → `domain/python-backend.md`；Vue/JS → `domain/vue-frontend.md`；一律叠加 `universal/general-conduct.md`；评审类任务叠加 `workflow/code-review.md`
3. 逐条对照，输出清单：违规位置（文件:行号）｜违规片段｜对应规则条目
4. 无违规如实说无违规；规则覆盖不到或拿不准的，标【待人工确认】，不许硬判

## slim <领域>
1. 读取对应领域规则文件（backend / frontend / workflow 等）
2. 输出精简版：只保留强约束与禁止项正文，删案例与解释，控制 token
3. 供子 Agent / 提示词组装使用；不得改变规则语义，不得增删条目
