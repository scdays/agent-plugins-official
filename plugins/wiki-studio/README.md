# wiki-studio

**版本：1.1.0**

个人知识库沉淀技能集：wiki 审计、PARA 分类、页面编译、知识蒸馏。含知识治理人格、优先级公式、可复用判定表与回归演练，运行时需配置 WIKI_ROOT 及规则前置文件。

由 `claude-config/tools/build_plugins.py` 从事实源自动生成，请勿手工编辑本目录。
修改技能或规则后，在事实源改动并重跑构建：

```bash
cd D:\storage\ai\claude-config
python tools/build_plugins.py wiki-studio
```

## 组成

- `skills/`：4 个技能（路径已改写为 `${CLAUDE_PLUGIN_ROOT}/...`）
- `rules/`：2 个规则文件（按本组实际引用筛选），随插件自包含
- `assets/`：4 份模板 / 快查 / 决策资产，随插件自包含
- `output-styles/`：wiki-studio 人格（含身份边界 / 路由 / 交付标准 / 硬约束 / 出处）
- `drills/`：2 份演练用例 + 断言清单（回归用）
- `tools/`：3 个工具脚本（含本组 `_verify_wiki-studio.py` 自校验），随插件自包含
- `.claude-plugin/plugin.json` / `plugin.json`：Claude / Codex 双端清单

## 专业标准与自校验

插件不止给步骤，还给量化裁决与可证明的回归：
- 评分 / 判定 / 优先级等决策资产在 `assets/`，技能正文按锚点引用，改资产即改标准（单一事实源）。
- `output-styles/` 提供可切换人格：`/output-style wiki-studio`。
- `drills/` 给出真实会话演练用例与断言清单；构建后运行 `python tools/_verify_wiki-studio.py` 做结构回归（0 FAIL 为通过），D 组行为演练需人工按 `drills/*/drill-cases.md` 执行。

## 前置数据契约（运行时）

`WIKI_ROOT/90-规则/` 下的 `AGENTS.md`、`CONVENTION.md`、`写作规范.md`、`Diátaxis-四象限参考.md` 是运行时数据契约，需在 `WIKI_ROOT` 中预先存在；插件只分发边界规则，不分发这些页面。

## 运行时变量

以下为外部数据根，按逻辑名引用，运行时解析（换机只改这些值）：

| 变量 | 指向 |
|---|---|
| `PRODUCT_ROOT` | `D:\storage\ai\libraries\AI Notes\10-开发文档`（= `DOCS_ROOT`） |
| `WIKI_ROOT` | `D:\storage\ai\libraries\Personal Wiki` |
| `WORK_ARCHIVE` | `D:\note\vtc-docs`（只读回退） |

在 `CLAUDE.md` 或 shell profile 中定义为环境变量；插件本体零改动。

## 调用

安装后技能带命名空间：`/wiki-studio:<skill-name>`，或描述需求让 description 自动命中。
人格切换：`/output-style wiki-studio`（若本组提供）。结构自校验：`python tools/_verify_wiki-studio.py`。
