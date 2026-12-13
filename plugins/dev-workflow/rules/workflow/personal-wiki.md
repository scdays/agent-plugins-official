---
scope: workflow
---

# Personal Wiki 协作约定

## 两个库，不可混用

> **根目录变量**：`WIKI_ROOT` = `D:\storage\ai\libraries\Personal Wiki`（个人知识库，可读写）。`PRODUCT_ROOT` = `DOCS_ROOT` = `D:\storage\ai\libraries\AI Notes\10-开发文档`（过程产物，见 workflow/documentation-convention.md）。`WORK_ARCHIVE` = `D:\note\vtc-docs`（历史资料档案，只读回退，不迁不写）。以下正文一律用变量名，禁止写死绝对路径。


> **插件运行时根目录解析**（优先级从高到低）：① 环境变量 `WIKI_ROOT` / `PRODUCT_ROOT` / `WORK_ARCHIVE`；② 上文定义值（本机默认）。换机只需设置环境变量，插件本体零改动。三条变量均为外部数据根，禁止写死进技能或随插件分发的数据。

| 库             | 位置                                      | AI 权限                                 | 用途                                                               |
| ------------- | --------------------------------------- | ------------------------------------- | ---------------------------------------------------------------- |
| AI Notes      | `D:\storage\ai\libraries\AI Notes`      | **只读**；库根含 `07-人事行政` 等敏感区，禁止写入 / 遍历授权 | 资料仓，过程产物落盘根（`PRODUCT_ROOT` / `DOCS_ROOT`，见 workflow/documentation-convention.md） |
| Personal Wiki | `WIKI_ROOT`                             | 可读写，受本文件红线约束                          | 个人知识库，Raw / Wiki / Schema 三层 + PARA                              |

- `[WIKI-001]` 工作线的 01–06 阶段文档、发布单等，继续按 `workflow/documentation-convention.md` 落 `DOCS_ROOT`，**不走** Personal Wiki。
- `[WIKI-002]` 只有当用户显式说「沉淀到 Wiki」「编译进个人知识库」「归档到 Wiki」等触发语时，才启用本文件。
- `[WIKI-003]` 禁止把 Personal Wiki 的内容写回 AI Notes；禁止把 AI Notes 的敏感区内容迁入 Personal Wiki。

## 触发纪律（不自动）

- `[WIKI-004]` 规则文件作为会话上下文提供，Wiki 操作以用户显式指令为准，不自动执行。
- `[WIKI-005]` 本库采显式触发：用户说「编译 / 沉淀 / 体检」时才执行对应技能，不得声称已自动按 PARA 整理。
- `[WIKI-006]` 用户未要求时，不主动批量重排目录、不改已有 Wiki 页、不迁移文件。

## 规则加载（按需，不灌全文）

进入 Wiki 任务时按顺序读取，读完即止：

1. `WIKI_ROOT\90-规则\AGENTS.md` — AI 编译合同（Ingest 五步、PARA 判定、index/log、Lint、安全边界）
2. `90-规则\CONVENTION.md` — 人读宪法（命名、链接、frontmatter、维护节奏），仅在 AGENTS.md 未覆盖时查阅
3. `90-规则\写作规范.md` — 文风标准（语体总则、禁用表达、句式、溯源、自检清单），凡生成或修订正文时必读
4. `90-规则\Diátaxis-四象限参考.md` — 仅在判断 `type` 存疑时查阅

不要一次性把四份全文塞进上下文；按任务取用对应章节。

## 硬红线（PreToolUse Hook 对 Raw 目录操作强制要求用户授权）

- `[WIKI-007]` `30-资源\原始资料\` 下的 Raw 原件**默认只增不改**：不得删除、覆盖、重命名。PreToolUse Hook 对该目录的新建、改写、删除操作一律返回 `ask`，须经用户逐项授权后方可执行；未经授权不得绕过（包括改写路径写法规避匹配）。经用户逐项确认并留存 git 记录的重复副本去重除外；此例外不覆盖非重复文件的删除。
- `[WIKI-008]` 编译产物一律标 `status: 种子`，**不得**自行提升为「生长中 / 稳定 / 活文档」。
- `[WIKI-009]` 每条 Wiki 页必须有 `source` 回指 Raw 原件；无 source 不落盘。
- `[WIKI-010]` 批量重命名、删除、联网写入、改写已有结论——先说明计划，经用户确认后执行。
- `[WIKI-011]` 事实存疑标「待验证」，不得脑补结论。
- `[WIKI-016]` 写入或修订 Wiki 正文、归档页与 `README.md` 前，须按 `90-规则\写作规范.md` 自检：采用陈述性、客观、第三人称的正式文体，禁用问答式、口语、AI 腔、第一/第二人称与情绪化修饰；事实性陈述标明出处，不确定项标注「待验证」。Raw 原件原文豁免。

## 与四库体系的关系

- `[WIKI-012]` 本文件是 **workflow 类硬约束**，触发词命中才生效，不进 universal 常驻集。
- `[WIKI-013]` 配套 Skill：`compiling-wiki-pages`（编译）、`auditing-wiki`（体检）、`classifying-para`（归属判定）、`distilling-knowledge`（提炼桥），见 `~/.claude/skills/`。
- `[WIKI-014]` 配套 Hook：`SessionStart` 注入精简约定；`PreToolUse` 对 Raw 目录写入返回 `ask`（由用户授权后放行，非直接拒绝），见用户级 `settings.json` 与 `~/.claude/hooks/protect-wiki-raw.ps1`。
- `[WIKI-015]` 层次裁决仍按全局 `CLAUDE.md`：项目层 > 框架层 > 语言层 > 内核层。
- `[WIKI-017]` 目录名一律采用 `序号-名称` 连字符形式，名称内部禁用空格（如 `30-资源`；禁止写成 `30 资源`）；文件名与 Raw 原件名不受此约束。引用库内路径时须使用连字符形式；检出旧空格形式视为引用失效，须同步修正后再落盘。
