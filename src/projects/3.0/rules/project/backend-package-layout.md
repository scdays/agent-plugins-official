---
scope: project
paths: ["project_backend/**/*.java"]
---

# ESMP 后端包结构与命名约定

> 分层职责与基类继承见全局 `framework/spore-ddd-layers.md`（`FW-0xx`）；本文件只记本仓库的
> 具体包路径与命名映射。

## 命名与包路径映射

同一业务实体在各层保持相同前缀（如 `VulScanTask`），后缀区分职责。

| 后缀 | 包路径 | 基类 |
|------|--------|------|
| `*Ui` / `*UI` | `ui/{module}/[vN]/` | `BaseUI` |
| `*DTO` | `ui/dto/` | `BaseAuditDTO` 或 `BaseDTO` |
| `*Params` | `ui/params/` | 复杂请求参数 |
| `*DO` | `domain/{module}/model/entity/` | `BaseAuditDO` 或 `BaseDO`；不加 `@Component` / `@Scope("prototype")` |
| `*PO` | `infra/dao/po/` | `BaseAuditNoneVerPO` 等 + `@TableName` |
| `I*AppService` / `*AppServiceImpl` | `app/service/` | `AppServiceImpl<DS,DO,DTO>` |
| `I*DomainService` / `*DomainServiceImpl` | `domain/{module}/service/business/` | `DomainServiceImpl<Repo,DO>` |
| `I*Repository` | `domain/{module}/repository/` | `IDatabaseRepository<DO>` |
| `*RepositoryImpl` | `infra/repository/` | `DatabaseRepositoryImpl` |
| `*Mapper` | `infra/dao/` | MyBatis Mapper |
| `*DomainConvertor` | `domain/{module}/model/convert/` | `IDomainConvertor<DO,PO>` + `@Component`（**新建 DO/PO 必建**） |
| `*AppConvertor` | `app/convert/` | `IAppConvertor<DTO,DO>` + `@Component`（**新建 DTO/DO 必建**） |
| `*VO` | `domain/{module}/model/vo/` 或 `ui/facade/` | 领域 VO / 对外视图 |

## 项目硬约束

- `[PRJ-001]` 新增持久化实体时，`DomainConvertor` 与 `AppConvertor`（含对应 DTO）必须同批提交；
  禁止只建 DO/PO/Repository 而漏转换类（`ConvertHelper` 依赖 Spring 注册的 Convertor）。
- `[PRJ-002]` Domain DO 不标注 `@Component`、`@Scope("prototype")`；新建 DO 以无原型 Bean 注解为准。
- `[PRJ-003]` UI 版本路径按模块自定，新建前先查同模块已有 `*Ui.java` 的包结构：
  `pass` 域用 `ui/pass/v3/`（新功能）或 `ui/pass/v1/`（对接旧流程），`asset` 域用 `ui/asset/`。

## 包根

- `[PRJ-004]` 业务代码：`com.vtc.{domain}`（vul-pass 为 `com.vtc.security`）。
- `[PRJ-005]` 框架 spore：`com.botany.spore.*`；框架 asset：`com.vtc.core.*` / `com.vtc.{starter}.*`。
