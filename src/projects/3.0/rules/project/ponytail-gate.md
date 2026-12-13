---
scope: project
paths: ["project_backend/svmp/vul-pass/**/*", "project_frontend/asset/asset-newleak-manage/**/*"]
---

# Ponytail 硬门禁（vul-pass / asset-newleak 任务域）

> 本文件是**项目层**约束：锁定样板类名与 DDD 全套清单只对本仓库有效。
> 框架通则见 `framework/spore-ddd-layers.md`（`FW-0xx`），语言通则见 `domain/java-backend.md`。
> 本文件优先级最高：框架与公司级规则仍优先，本文件约束「写多少、怎么写」。

## 适用范围

编辑匹配 `paths` 的前后端代码时：**必须先过梯子，再写最小 diff**。不遵守即视为不合格交付。

> 改这些域前先打开锁定样板，对齐密度与结构，禁止平行发明第二套。

## 核心约束

- `[PRJ-020]` **先过梯子再写代码**：按 YAGNI → 已有代码 → 标准库/现有工具 → 已装依赖 →
  能否一处共享函数修完 → 才允许写最小能工作的代码。梯子在读懂问题与调用链之后再爬，
  不是代替阅读（另见 `CODE-001`、`CODE-024`、`CODE-030`）。
- `[PRJ-021]` **DDD 全套必交**：新建持久化实体须同批具备 DO/PO/Mapper/Repository/
  DomainConvertor/AppConvertor+DTO/DomainService/AppService/Ui 及 Liquibase groovy，
  缺一项不算交付，禁止半截脚手架（另见 `FW-029`）。
- `[PRJ-022]` **根因在共享点修一次**：修复须定位共享实现并 Grep 全部调用方，
  禁止只补工单点名的那条路径（另见 `CODE-029`）。
- `[PRJ-023]` **禁止新抽象掩盖未读完的调用链**：不得用新抽象或兼容层绕过尚未理解的链路。
- `[PRJ-024]` **禁止平行发明**：未请求的新编排引擎、重型 BPM、平行模块一律不做；
  已有同类实现只扩展不重写。
- `[PRJ-025]` **禁止双写同一语义两处**：同一语义只能有一处权威来源。
- `[PRJ-026]` **注释风格**：业务代码用短中文步骤注释，禁止堆砌 PRD/Wave 叙事长注释。
- `[PRJ-027]` **前端禁止平行造轮子**：不得平行造字典拼接或绕开既有封装与抽屉模式。


## 锁定样板（默认，无需用户再贴）

| 用途 | 打开这些 |
|------|----------|
| **薄 CRUD 全栈（新建实体必抄）** | `VulTicketTaskPhase`：DO/PO/Mapper/Mapper.xml / DomainConvertor / AppConvertor+DTO / IRepository+Impl / IDomainService+Impl / IAppService+Impl / Ui |
| **厚业务编排** | `VulScanTaskSubDomainServiceImpl`（`dispatch`/`recycle`）、`VulScanTaskAppServiceImpl`（编号步骤） |
| **实体字段密度** | `VulScanTaskSubDO`、`VulArchiveInstDO` |
| **台账** | `IssueVerifyTaskActionService`、`AbstractLedgerLog` |
| **前端** | `TaskSend/BaseInfo.vue`、`TaskDetails/ProMethodDrawer.vue` |

## 新建持久化实体 — DDD 全套硬清单（缺一项不算交付）

必须同批具备（对照 `VulTicketTaskPhase`）：

1. DO（`BaseDO`/`BaseAuditDO`；不加 `@Component`/`@Scope("prototype")`）
   + PO（`@TableName`，审计字段用 `BaseAuditNoneVerPO`）
2. Mapper + 空壳 `resources/mapper/{Entity}Mapper.xml`
3. `I{Entity}Repository` + `*RepositoryImpl`（`DatabaseRepositoryImpl`）
4. `{Entity}DomainConvertor`（`IDomainConvertor` + `@Component`，显式 `doToPo`/`poToDo`）
5. `{Entity}DTO` + `{Entity}AppConvertor`（`IAppConvertor` + `@Component`）
6. `I{Entity}DomainService` + `*DomainServiceImpl`（`DomainServiceImpl`，可空实现）
7. `I{Entity}AppService` + `*AppServiceImpl`（`AppServiceImpl`，可空实现）
8. `{Entity}Ui`（`BaseUI`；本期无业务接口也至少留 `list`）
9. 新表时 Liquibase `.groovy`（见 `JAVA-008`）

业务编排可另放 `*Service`（如 `TaskFlowInstanceService`），**不能代替**上述实体全套（另见 `FW-029`）。

## 开发前梯子（停下在第一档能站住的地方）

1. **YAGNI**：是否根本不需要建？
2. **已有代码**：同域 DomainService / AppService / 台账 Action / Vue 抽屉是否已有同类逻辑？
   **扩展，不重写。**
3. 标准库 / Hutool / 项目已有工具。
4. 已安装依赖（禁止顺手加新依赖，另见 `CODE-024`）。
5. 能否一行 / 一处共享函数修完？
6. 才允许：写**最小能工作**的代码（但新实体仍必须过上面 DDD 全套清单）。

梯子在**读懂问题与调用链之后**再爬，不是代替阅读。

## Bugfix

- 修**共享函数根因**一次；Grep 全部调用方（另见 `CODE-029`）。
- 禁止只补工单点名的那条路径、留下兄弟路径仍坏。
- 禁止用新抽象/兼容层掩盖未读完的调用链（例：台账 logType 应先保证写账时挂上主任务，
  而不是先铺开类型兼容处理）。

## 硬禁止（相对作者风格）

- 未请求的新「编排引擎」/重型 BPM；未请求不另起平行模块。
- **半截脚手架**：只建 DO/PO/Repository、漏 Convertor / DomainService / AppService / Ui
  （另见 `FW-029`）。
- 业务代码里堆 PRD/Wave 叙事长注释；作者用**短中文步骤注释**（`// 1. 校验`、`// 记录台账`）。
- 双写同一语义两处（如流程节点与 `sub.wave` 各当权威）。
- 前端平行造字典拼接、绕开现有 `SetName` / `ajaxInterface` / 抽屉模式。

## 风格锚点

| 维度 | 做法 |
|------|------|
| 分层 | App：编号步骤编排 + 调 Domain；Domain：持久化与业务顺序；台账 Action：**薄** execute，公共在 `AbstractLedgerLog` |
| 方法 | 主流程可读的顺序调用；复杂逻辑拆 **private**，留在大 DomainServiceImpl 内，不轻易拆新类 |
| 命名 | 字段缩写跟部侧/表；中文业务注释；无拼音标识符（另见 `CODE-019`） |
| 日志 | SLF4J 占位符：`LOGGER.info("…[{}][{}]", a, b)`（另见 `JAVA-006`） |
| 校验 | `Assert` 中文消息；失败 `Result.failure` / 抛业务异常，不吞（另见 `CODE-010`） |
| 前端 | Vue2 Options API；复用 `SetName`、现有 API 封装 |

- `[PRJ-028]` **三层职责分界**：App 层做编号步骤编排并调用 Domain；
  Domain 层承载持久化与业务顺序；台账 Action 保持**薄** execute，
  公共逻辑上提到 `AbstractLedgerLog`。
- `[PRJ-029]` **方法组织**：主流程写成可读的顺序调用；复杂逻辑拆 `private` 方法，
  **留在原有的大 DomainServiceImpl 内**，不轻易拆出新类。

## 交付自检（改完勾）

- [ ] 是否用更小 diff 也能过验收？（另见 `CODE-030`）
- [ ] 新建实体是否对照 `VulTicketTaskPhase` 勾完 DDD 全套？
- [ ] 厚业务是否对齐 `VulScanTaskSubDomainServiceImpl` 密度，而非另起引擎？
- [ ] 根因是否在共享点修完（Grep 调用方）？
- [ ] 非平凡逻辑是否有一个会失败的最小单测/断言？

## 与编排技能的关系

`orchestrating-automated-development` 可出计划，但**执行改码时仍受本硬门禁约束**：计划可以完整，代码必须最小且
DDD 全套不缺件。
