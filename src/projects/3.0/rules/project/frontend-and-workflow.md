---
scope: project
paths: ["project_frontend/**/*", "project_backend/**/pom.xml", "svmp/docs/**/*"]
---

# ESMP 前端与研发流程约定

> 本文件承载前端工程映射与研发流程约定的项目特有部分。
> 前端方法论见全局 `/developing-frontend-applications`，语言约束见
> `domain/vue-frontend.md`（`VUE-0xx`），编码红线见 `universal/general-coding.md`（`CODE-0xx`），
> 审查维度见全局 `workflow/code-review.md`（`REV-0xx`）。

## 一、前端工程边界

| 项 | 位置 | 归属 |
|---|---|---|
| **公共组件库** | `project_frontend/asset/v-components/` | **公司通用**——运行时通过 `window.commonComponents` 使用 |
| **主应用** | `project_frontend/asset/asset-manage-master/` | 本组项目——子应用注册入口 |
| **子应用样板** | `project_frontend/asset/asset-newleak-manage/`（activeRule `/safeLeak`） | 本组项目 |
| **列表页模板** | `asset-manage-master/src/views/demo/normal/NormalList.vue` | 本组项目 |
| **微应用注册** | `asset-manage-master/src/main.js` | 本组项目 |
| **运行时配置** | `asset-manage-master/public/conf/index.js` | 本组项目 |
| **开放平台子应用** | `project_frontend/asset/asset-openplatform-manage/` | 本组项目 |

- `[PRJ-078]` **公共组件只放可复用组件**：`v-components` 属公司级资产，
  **禁止在其中写业务页面**；业务逻辑留在子应用。
- `[PRJ-079]` **子应用不启用独立 `permission.js`**：鉴权走主应用 store。
- `[PRJ-080]` **子应用路由 `base` 必须与主应用 `activeRule` 一致**，
  否则 qiankun 激活匹配失败。

## 二、前端页面模式决策

| 场景 | 实现方式 |
|------|----------|
| 标准 CRUD 列表 | `s-table` + `ajaxInterface` + `AddOrEdit` 抽屉 |
| 带高级搜索 | `window.commonComponents.Search` 或本地 `SearchWrap` |
| 统计卡片 | `window.commonComponents.AssetBlock` |
| 图表 | `ChartsDom`（子应用本地）或 `AssetChart`（commonComponents） |
| 树+列表 | 参考 `demo/treeList/TreeList.vue` |
| 文件导出 | `request` 带 `responseType: 'blob'`，检查 `content-disposition` |

## 三、组件选用

| 来源 | 引入方式 |
|------|----------|
| 子应用本地 | `import { STable, Ellipsis } from '@/components'` |
| 公共组件库（公司通用） | `components: { Search: window.commonComponents.Search }` |
| 布局 | 全局已注册 `pro-layout`、`page-header-wrapper` |

## 四、API 层约定

```javascript
// src/api/{Domain}/{Feature}/{Feature}.js
const service = '/vuln-service'   // 网关前缀，对照 vue.config.js proxy
const FeatureApi = {
  list: `${service}/v3/foo/page`,
  save: `${service}/v3/foo/save`
}
export { FeatureApi }
```

- `[PRJ-081]` 分页参数：`pageNo`、`pageSize`；`ajaxInterface` / `postListApi` 已封装。
- `[PRJ-082]` token 由 `utils/request.js` 拦截器自动注入；需权限码时传 `operateCode`。
- `[PRJ-083]` 后端地址开发走 `vue.config.js` proxy，部署走 `public/conf/index.js`，
  **禁止硬编码 IP**（另见 `CODE-007`）。

## 五、前端产品线禁止项

- 禁止在 `v-components` 写业务页面。
- 禁止子应用启用独立 `permission.js`。
- 禁止子应用路由 `base` 与主应用 `activeRule` 不一致。
- 禁止硬编码后端 IP。
- **治理面枚举展示**：禁止在模板直接渲染英文 status / code；必须使用
  `@/constants/openPlatformDisplay` 的 `labelOf` / `optionsOf` 及 `EnumTag` /
  `ResponseCodeTag`（见 `svmp/docs/internal/open-platform-开放平台/03-落地方案/开放平台集成管理后台-页面设计.md` §5）。
- **页面说明 / 提示区**：禁止 `hint-line`、传参说明、viewContext / 架构词上屏；
  复杂规则用 `a-alert`（另见 `VUE-002`～`VUE-004`）。

## 六、开放平台 UTF-8（Windows / Agent 必看）

`asset-openplatform-manage` 含中文 UI 时：

- `[PRJ-084]` **禁止**用 Write / StrReplace 直接写中文进 `.vue` / `.js`
  （Windows 上常 GBK 落盘 → 乱码）。
- `[PRJ-085]` 推荐：hex 词表 `scripts/lib/zh-openplatform-hex.js` +
  `npm run build:openplatform-views`；或 `node scripts/write-utf8.js <path>`
  （stdin 传 UTF-8 内容）。
- `[PRJ-086]` 改完**必须**跑 `npm run verify:utf8`（`build` 已内置）。
  另见 `project/frontend-utf8-safe.md`（`PRJ-010`～`PRJ-012`）。

## 七、研发规范原文与优先级

| 文档 | 路径 | 用途 |
|------|------|------|
| 研发规范手册 | `svmp/docs/standards/研发规范/研发规范手册.docx` | 编程/异常/日志/单测/安全/**Git 分支** |
| Java 开发规范手册 | `svmp/docs/standards/研发规范/Java开发规范手册.docx` | **GitLab 插件强制拦截**规则 |
| Java 开发手册约束 | `svmp/docs/standards/研发规范/Java开发手册约束.docx` | 插件规则放宽版 |
| 研发管理办法 V1.0 | `svmp/docs/standards/研发规范/研发管理办法V1.0.docx` | 需求/问题/发版/禅道/质量流程 |
| 阿里 Java 开发手册 | `svmp/docs/standards/研发规范/Java开发手册(黄山版).pdf` | 参考 |

- `[PRJ-087]` **优先级**：GitLab 能否提交 → 《Java 开发规范手册》；
  日常编码质量 → 《研发规范手册》；流程协作 → 《研发管理办法》。
  与全局 `COR-0xx` 冲突时以原文为准，并回填全局规则。

## 八、Git 与提交

- `[PRJ-088]` **GitFlow**：feature → developer → release → master + tag。
  禁止直接向 `master` / `developer` commit；MR 必须指定评审人。
- `[PRJ-089]` **分支命名**：

  | 类型 | 格式 | 示例 |
  |------|------|------|
  | 需求 | `feature-RExxxx` | `feature-RE12345` |
  | 小版本 | `feature-vx.x` | `feature-v3.4` |
  | 预发布 | `release-vx.x` | `release-v3.4` |
  | 紧急修复 | `hotfix-vx.x` / `hotfix-QUxxx` | `hotfix-v3.4.1` |

- `[PRJ-090]` **Commit 格式**：`[ADD]` / `[FIX]` / `[IMP]` / `[REF]` / `[REM]` + 描述。
- `[PRJ-091]` 提交不加 AI 署名行（另见 `GEN-003`）；暂存精确到文件，
  禁用 `git add .` / `git add -A`（另见 `CODE-032`）。

## 九、提交前检查清单

- [ ] 无 `_` / `$` 开头命名；类名 UpperCamelCase；方法 lowerCamelCase
- [ ] `equals` 由常量调用；包装类型用 `equals`；`BigDecimal` 用 `compareTo`
- [ ] `subList` 不强转 ArrayList；`Map.keySet` 不 add；`Arrays.asList` 不改
- [ ] 无 iBATIS `queryForList` 三参数
- [ ] UTF-8 无 BOM、Unix 换行、4 空格缩进
- [ ] SLF4J 占位符日志；异常含堆栈；入参校验、SQL 绑定、脱敏、输出转义
- [ ] 从 `developer` 切 feature；Commit 符合 `[TYPE]` 格式
- [ ] `mvn compile` / `npm run lint` 通过；无与任务无关改动

## 十、PRD → Multi-Agent 任务矩阵

- `[PRJ-092]` **输入源**：PRD 在 `svmp/docs/internal/模板/PRD-模板.md`；
  落地方案在 `svmp/docs/internal/**/*-完整落地方案.md`。
- `[PRJ-093]` **任务矩阵**：`svmp/docs/internal/features/{feature-id}.yaml`；
  模板 `svmp/docs/internal/模板/任务拆分矩阵-模板.yaml`；
  示例 `svmp/docs/internal/漏洞管理平台封闭开发/features/open-platform-admin-p0.yaml`。
- `[PRJ-094]` **每个 Agent 必须包含**：`allow_paths`、`deny_paths`、`reads`、
  `delivers`、`verify`、`prompt` 六个字段。
- `[PRJ-095]` **Prompt 生成脚本**（由编排 Agent 自己运行，勿让用户手跑）：
  `py -3 svmp/docs/internal/扫描任务管理自动化生产数据/generate-multi-agent-prompts.py features/{feature-id}.yaml`。
- `[PRJ-096]` **Agent 切分规则**：
  - 一 Agent 一主 repo（Frontend / Backend / Gateway 分开）
  - `deny_paths` 必填（防止改 `clover-front`、越界改其他服务）
  - Integration 最后（依赖所有开发 Agent，只联调不改功能）
  - P0/P1 分离（P1 Agent 加 `phase_note`，`depends_on` 指向 P0 Integration）
- `[PRJ-097]` **PRD → YAML 字段映射**：

  | PRD | YAML 字段 |
  |-----|-----------|
  | 成功标准、验收 | `acceptance`、各 Agent `verify` |
  | 不做边界 | `deny_paths` |
  | 页面/API 清单 | 按 repo 写入各 Agent `delivers` |
  | 技术约束 | `feature.landing_plan`、`shared_reads` |

- `[PRJ-098]` **PRD 门禁**：成功标准可验收、有不做边界、工程清单含阶段，
  三项齐备才可进入拆分。

## 十一、开放平台工程边界（编排用）

| 子 Agent | 工程 |
|----------|------|
| Frontend | `asset-openplatform-manage`、`asset-manage-master`（仅注册） |
| Backend-Admin / OpenAPI | `open-api-service` |
| Gateway | `partner-gateway` |
| 禁止 | `clover-front` |

- `[PRJ-099]` 计划未经「同意执行」确认前，不得改业务代码。
- `[PRJ-100]` 开放平台域禁止新增顶层包 `common` / `web` / `governance` /
  `pipeline` / `handler` / `adapter` / `service`（另见 `PRJ-013`）。
- `[PRJ-101]` 禁止跳过集成验证环节就宣称完成。
- `[PRJ-102]` 编排参考材料：任务矩阵 `svmp/docs/internal/features/*.yaml`；
  落地方案 `svmp/docs/internal/**/*-完整落地方案.md`；
  Mock 与联调 `svmp/docs/internal/mock-引擎对接与联调/**`。

## 十二、审查补充（本项目特有）

- `[PRJ-103]` 违反 Ponytail 硬门禁（半截脚手架、未过梯子、根因未在共享点修完）
  **一律判为阻塞**，其余阻塞判定见全局 `workflow/code-review.md`（`REV-022`～`REV-027`）。
- `[PRJ-104]` 审查本项目代码时，除全局审查维度外，额外核对：
  `project/backend-development.md`、`project/ponytail-gate.md`、
  `project/open-api-service-layout.md`、`project/backend-package-layout.md`。
