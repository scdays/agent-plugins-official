# 变更记录

## 2026-12-11 — 补充 GitHub 分发安装说明

- README 新增「推送 GitHub 后：原生 /plugin 安装」：Claude `/plugin marketplace add <owner>/marketplace` + `/plugin install sinan-pm@scday-ai-marketplace`，Codex `/plugins` 与终端等价写法，私有仓库认证前提，版本更新命令。
- 明确市场名 `scday-ai-marketplace` 来自 manifest 的 `name` 字段，与 GitHub 仓库名无关；安装后需重启会话。

## 2026-12-11 — 初始建库

- 按 Claude / Codex 官方 marketplace 结构建立仓库骨架：根级双市场清单、`plugins/`、`skills/`、`templates/`、`tools/`、`docs/`。
- 迁入 `sinan-pm` v1.19.25 作为首个插件：agent 人格、product-pm 技能及 11 份知识资产、output-style、双 manifest。
- 新增 `tools/validate.py`（清单与资产路径校验）与 `tools/new_plugin.py`（脚手架 + 自动登记）。
- 明确与 `claude-config` 仓库的职责边界：本仓库负责发布态资产，不重复维护日常技能实体。

