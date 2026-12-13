# dev-workflow

开发工作流技能集：需求分析、方案设计、前后端开发、代码评审、重构、修复、发布、复盘与任务路由。规则、工具与 DOC_SPEC 快查随插件自包含。

由 `claude-config/tools/build_plugins.py` 从事实源自动生成，请勿手工编辑本目录。
修改技能或规则后，在事实源改动并重跑构建：

```bash
cd D:\storage\ai\claude-config
python tools/build_plugins.py dev-workflow
```

## 组成

- `skills/`：15 个技能（路径已改写为 `${CLAUDE_PLUGIN_ROOT}/...`）
- `rules/`：12 个规则文件（按本组实际引用筛选），随插件自包含
- `assets/`：1 份模板 / 快查资产，随插件自包含
- `tools/`：2 个工具脚本，随插件自包含
- `.claude-plugin/plugin.json` / `plugin.json`：Claude / Codex 双端清单

## 前置数据契约（运行时）

项目侧 `docs/DOC_SPEC.md` 与 `doclint.py` 不再是前置条件；B.10 / B.14 / E.4 最小骨架已随插件放在 `assets/doc-spec-quickref.md`。`project-context.md` 与项目 `CLAUDE.md` / `AGENTS.md` 仅作可选运行时输入。

## 运行时变量

以下为外部数据根，按逻辑名引用，运行时解析（换机只改这些值）：

| 变量 | 指向 |
|---|---|
| `PRODUCT_ROOT` | `D:\storage\ai\libraries\AI Notes\10-开发文档`（= `DOCS_ROOT`） |
| `WIKI_ROOT` | `D:\storage\ai\libraries\Personal Wiki` |
| `WORK_ARCHIVE` | `D:\note\vtc-docs`（只读回退） |

在 `CLAUDE.md` 或 shell profile 中定义为环境变量；插件本体零改动。

## 调用

安装后技能带命名空间：`/dev-workflow:<skill-name>`，或描述需求让 description 自动命中。
