# wiki-studio

个人知识库沉淀技能集：wiki 审计、PARA 分类、页面编译、知识蒸馏。运行时需配置 WIKI_ROOT 及规则前置文件。

由 `claude-config/tools/build_plugins.py` 从事实源自动生成，请勿手工编辑本目录。
修改技能或规则后，在事实源改动并重跑构建：

```bash
cd D:\storage\ai\claude-config
python tools/build_plugins.py wiki-studio
```

## 组成

- `skills/`：4 个技能（路径已改写为 `${CLAUDE_PLUGIN_ROOT}/...`）
- `rules/`：2 个规则文件（按本组实际引用筛选），随插件自包含
- `assets/`：本组暂无
- `tools/`：2 个工具脚本，随插件自包含
- `.claude-plugin/plugin.json` / `plugin.json`：Claude / Codex 双端清单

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
