# my-plugin

> 复制整个 `_template` 目录为 `plugins/<你的插件名>`，替换占位符后填写 manifest。

## 组件

| 路径 | 用途 |
|---|---|
| `.claude-plugin/plugin.json` | Claude Code 插件清单 |
| `plugin.json` | Codex / Agent Plugins 清单 |
| `skills/` | 技能（每个技能一层目录 + SKILL.md） |
| `agents/` | 子代理人格定义 |
| `output-styles/` | 人格样式（Claude `/output-style` 可切换） |
