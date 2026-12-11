# sinan-pm · 司南产品经理专家（标准 Plugin 包）

版本 1.19.25。一份包同时携带 Claude Code 与 Codex 清单，两端均可安装。

## 包含组件
- skills/product-pm/SKILL.md —— 产品经理完整工作流（技能）
- skills/product-pm/assets/*.md —— 10 个知识库 + 头像（单一事实源，被技能/代理引用）
- agents/product-pm-expert.md —— 司南 subagent（人格 / 大脑）
- output-styles/sinan-pm.md —— 司南人格输出样式（Claude `/output-style`，复刻"选专家"体验）
- .claude-plugin/plugin.json + plugin.json —— 两端 manifest
- .claude-plugin/marketplace.json + .agents/plugins/marketplace.json —— 两端市场清单

## Claude Code 安装
```bash
# 方式 1：加市场后安装（可更新）
claude plugin marketplace add <本目录路径或Git仓库>
claude plugin install sinan-pm@sinan-market
# 会话内等效：/plugin marketplace add <路径>  →  /plugin install sinan-pm@sinan-market
# 方式 2：本地直载（当前会话）
claude --plugin-dir <本目录路径>
```
使用：技能 `/sinan-pm:product-pm`；人格 `/output-style sinan-pm`；委托 `让 product-pm-expert 写这份 PRD`。

## Codex 安装
```bash
codex plugin marketplace add <owner/repo>       # 或 /plugins 浏览器
codex plugin add sinan-pm@sinan-market
# 本地目录可直接：codex plugin add <本目录路径>
```
安装后**新开一个会话**。使用：`$product-pm` 选技能，或直接描述需求自动触发。

## 资产路径
技能与代理内的知识库引用统一为 `${CLAUDE_PLUGIN_ROOT}/skills/product-pm/assets/<文件>`，
确保插件被复制到缓存目录后仍能解析。Codex 兼容清单同样支持该变量。

## 校验
```bash
claude plugin validate <本目录路径>
```
