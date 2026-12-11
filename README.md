# AI 资产私有仓库（Marketplace）

> 面向 **发布与分发** 的私有仓库：存放经过打磨的 Claude Code / Codex 插件与技能，用标准 marketplace 清单统一管理、开关与版本。事实源在本目录，不依赖 `~/.claude/`。

## 与 claude-config 的分工

| 仓库 | 职责 | 消费方式 |
|---|---|---|
| `D:\storage\ai\claude-config` | 日常在用的配置资产事实源（rules / skills / tools），持续迭代 | junction 单向同步到 `~/.claude/` |
| `D:\storage\ai\marketplace`（本仓库） | 成熟后可发布、可分发的插件与技能包 | `/plugin`、`/plugins` 安装；`--plugin-dir` 本地加载 |

边界：**正在写的技能放 claude-config，打磨稳定、需要发布或分享的才打包进本仓库。** 同一技能不要两边各维护一份实体。

## 目录结构

| 路径 | 内容 |
|---|---|
| `.claude-plugin/marketplace.json` | Claude Code 市场清单，列出全部插件 |
| `.agents/plugins/marketplace.json` | Codex 市场清单（与上表等价，供 `/plugins` 读取） |
| `plugins/<名称>/` | 标准插件：manifest + skills / agents / output-styles |
| `plugins/_template/` | 新建插件模板（校验器跳过） |
| `skills/` | 独立技能，遵循 `skills/<名称>/SKILL.md` 一层结构 |
| `tools/validate.py` | 仓库校验：清单字段、source 路径、组件齐全、资产可解析 |
| `tools/new_plugin.py` | 从模板创建插件并自动登记到两个市场清单 |
| `docs/` | 维护指南与决策记录 |

## 已纳管资产

| 插件 | 版本 | 说明 |
|---|---|---|
| `sinan-pm` | 1.19.25 | 司南产品经理专家：agent 人格 + product-pm 技能 + 11 份知识资产 + output-style |

## 本地使用（不建远端市场）

```bash
# Claude Code：直接加载本仓库下的插件目录
claude --plugin-dir D:\storage\ai\marketplace\plugins\sinan-pm
# 或注册整个仓库为市场
claude plugin marketplace add D:\storage\ai\marketplace
claude plugin install sinan-pm@scday-ai-marketplace --scope user

# Codex
codex plugin add D:\storage\ai\marketplace\plugins\sinan-pm
```

装好后：Claude 用 `/sinan-pm:product-pm` 或描述需求让 description 自动命中；`/output-style sinan-pm` 切换人格。Codex 用 `$` 选技能，人格需并入 AGENTS.md。

## 推送 GitHub 后：原生 /plugin 安装

把本仓库 push 到 GitHub（私有仓库亦可）后，两端都走原生命令，不再需要 `--plugin-dir`。

**Claude Code**

```text
/plugin marketplace add git@github.com:scdays/marketplace.git   # SSH 地址注册市场
/plugin install sinan-pm@scday-ai-marketplace                    # 安装；@ 后是市场 name
/plugin list                                                     # 确认 Status: enabled
```

会话内命令等价的终端写法（CI / 脚本用）：

```bash
claude plugin marketplace add git@github.com:scdays/marketplace.git
claude plugin install sinan-pm@scday-ai-marketplace --scope user
claude plugin list
```

私有仓库须先完成 SSH（`ssh -T git@github.com`）或 `gh auth login` 认证。`@` 后固定为市场名 `scday-ai-marketplace`，与仓库名无关。完整安装步骤、验证清单与故障排查见 `docs/安装手册.md`。

市场名固定为 `scday-ai-marketplace`（取自 `.claude-plugin/marketplace.json` 的 `name`），与 GitHub 仓库名无关。安装后**重启会话**再调用 `/sinan-pm:product-pm`，避免缓存未刷新。

**Codex**

```text
/plugins                                    # 打开浏览器，添加市场 scdays/marketplace
/plugins                                    # 空格切换 sinan-pm 启停
```

终端：`codex plugin marketplace add scdays/marketplace --ref main` → `codex plugin add sinan-pm@scday-ai-marketplace`。Codex 装完同样需新开会话。

**私有仓库注意**：`/plugin marketplace add owner/repo` 拉取私有仓库依赖本机已登录的 GitHub 凭据（`gh auth login` 或 git credential）。未登录会报认证失败——先登录再添加。公开仓库无此步骤。

**版本更新**：仓库 push 新提交后，各消费端执行 `/plugin marketplace update scday-ai-marketplace`（Codex 对应命令查 `/plugins` 帮助）刷新，再 `/plugin update sinan-pm@...`。

## 持续维护

```bash
python tools/validate.py                  # 提交前必跑
python tools/new_plugin.py my-plugin      # 新建插件并登记
```

详细流程见 `docs/维护指南.md`。新增/变更资产后在 `CHANGELOG.md` 记一行。

## 私有性

本仓库不含远端配置，所有清单与资产均为本地私有。需要团队共享时再配置 remote，并把 `marketplace.json` 的 `owner` 改为团队名。
