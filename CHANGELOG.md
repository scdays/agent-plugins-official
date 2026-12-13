# 变更记录

## 2026-12-13 — P0 专业化补强：清外部依赖、规则瘦身、补快查资产

- `dev-workflow` 升至 v1.0.2、`wiki-studio` 升至 v1.0.1。规则改为按分组白名单复制：`dev-workflow` 17 → 12 份（仅保留技能直接引用及 `java-backend` / `vue-frontend` 传递依赖的 `general-coding`、`spore-ddd-layers`），`wiki-studio` 17 → 2 份（仅 `personal-wiki`、`documentation-convention`）。
- 新增事实源资产 `claude-config/assets/dev-workflow/doc-spec-quickref.md`，把原先外链的 `docs/DOC_SPEC.md` B.10 / B.14 / E.4 骨架和 `doclint.py` 自检改为随插件分发的快查契约；`project-context.md` 与项目 `CLAUDE.md` / `AGENTS.md` 降级为可选运行时输入。
- `build_plugins.py` 新增：分组规则白名单、`assets/<group>/` 复制、构建期外部依赖改写（技能与规则同步处理）、插件 README 前置数据契约声明。`WIKI_ROOT/90-规则/` 下的 `AGENTS.md` / `CONVENTION.md` / `写作规范.md` / `Diátaxis-四象限参考.md` 明确为 wiki-studio 的运行时前置数据。
- 清除插件内硬编码的本机路径 `D:\ai_project_workspace\3.0\docs\DOC_SPEC\`；`tools/validate.py` 支持解析 `${CLAUDE_PLUGIN_ROOT}/assets/...` 引用。校验结果 PASS 72 / FAIL 0。
- README、安装手册、维护指南与事实源 README 同步版本、组成、前置契约与白名单纪律。

## 2026-12-13 — 插件化收口：新增两个自包含插件并同步文档

- 新增 `dev-workflow` v1.0.1：15 个技能、17 份规则、2 个工具。规则与工具随插件分发，内部引用统一改写为 `${CLAUDE_PLUGIN_ROOT}/...`；本机实测 15 技能可识别，Always-on 约 1,424 tok，cache 内 11 个资源引用全部解析。
- 新增 `wiki-studio` v1.0.0：知识库审计、PARA 分类、页面编译、知识蒸馏 4 个技能，同结构自包含；4 技能与运行时变量说明通过静态校验。
- 事实源新增 `claude-config/tools/build_plugins.py`：从 rules/skills/tools 构建插件并自动登记双市场清单；tools 采用白名单（仅 `check-fqn.py` / `fix-fqn.py`），避免把含本机路径的维护脚本分发出去；两份根目录规则注入运行时环境变量解析说明。
- 目录变量 `NOTES_ARCHIVE` 更名为 `WORK_ARCHIVE`；该目录约 5.6 万文件且含敏感区，只作只读回退，不迁移、不写入。
- `README.md`、`docs/安装手册.md`、`docs/维护指南.md`、`claude-config/README.md` 同步三个插件的安装命名空间、版本更新（同版本不会重装，需升版）、构建发布流程与新增排障项。

## 2026-12-11 — 编写独立安装手册

- 新增 `docs/安装手册.md`：固定参数表、SSH/gh 双认证路径、Claude 三种安装写法、Codex 会话内与终端写法、四步验证清单（含资金三件套）、更新卸载命令、7 条故障排查、维护者发布流程。
- README 的 GitHub 安装段落改用真实地址 `git@github.com:scdays/marketplace.git`，清除 `<owner>` 与 `scdays163` 占位；指向安装手册。
- 明确两个高频错误：`@` 后是市场名 `scday-ai-marketplace`；插件安装后调用为 `/sinan-pm:product-pm`。

## 2026-12-11 — 补充 GitHub 分发安装说明

- README 新增「推送 GitHub 后：原生 /plugin 安装」：Claude `/plugin marketplace add <owner>/marketplace` + `/plugin install sinan-pm@scday-ai-marketplace`，Codex `/plugins` 与终端等价写法，私有仓库认证前提，版本更新命令。
- 明确市场名 `scday-ai-marketplace` 来自 manifest 的 `name` 字段，与 GitHub 仓库名无关；安装后需重启会话。

## 2026-12-11 — 初始建库

- 按 Claude / Codex 官方 marketplace 结构建立仓库骨架：根级双市场清单、`plugins/`、`skills/`、`templates/`、`tools/`、`docs/`。
- 迁入 `sinan-pm` v1.19.25 作为首个插件：agent 人格、product-pm 技能及 11 份知识资产、output-style、双 manifest。
- 新增 `tools/validate.py`（清单与资产路径校验）与 `tools/new_plugin.py`（脚手架 + 自动登记）。
- 明确与 `claude-config` 仓库的职责边界：本仓库负责发布态资产，不重复维护日常技能实体。

