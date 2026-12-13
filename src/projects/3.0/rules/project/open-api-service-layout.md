---
scope: project
paths: ["project_backend/svmp/open-api-service/**/*"]
---

# open-api-service 四层包结构与调用链

> 分层通则见全局 `framework/spore-ddd-layers.md`（`FW-0xx`）；本文件记本服务特有的
> 顶层包白名单与 DTO 转换踩坑。

## 顶层包白名单（硬约束）

`com.vtc.openapi` 下**只允许**四个顶层目录 + 根类 `ApplicationStart.java`：

```text
app/     应用编排（含 app/open/InvocationPipeline）
domain/  领域（partner / task / open 等子域）
infra/   基础设施（dao、repository、filter、adapter、feign、config）
ui/      REST 入口与 DTO
```

**禁止**新建顶层包：`common`、`web`、`governance`、`pipeline`、`handler`、`adapter`、`service`。
Filter、Adapter 等放 `infra/filter/`、`infra/adapter/`，不要恢复旧顶层包名。

## 调用链

```text
*UI → *AppServiceImpl → *DomainServiceImpl → *RepositoryImpl → Mapper/PO
```

- UI：继承 `BaseUI`（管理面），只注入 `I*AppService`。
- App：编排 + 事务边界；开放 API 用 `InvocationPipeline` 包审计。
- Domain：业务规则；实现 `I*DomainService`。
- Infra：`DatabaseRepositoryImpl`、Mapper、外部适配。

## 项目硬约束

- `[PRJ-013]` 禁止 UI 注入 Mapper / Repository（另见 `FW-002`）。
- `[PRJ-014]` 禁止 App 直连 Mapper；除纯编排外的 CRUD 应走 Domain。
- `[PRJ-015]` 禁止 Domain 依赖 `ui.dto.*`；开放任务 DTO 归属 domain model。
- `[PRJ-016]` **禁止**用 `ConvertHelper.convert` 转成 `*DetailDTO` 或任意 DTO 子类——
  框架只注册 DO ↔ 基类 DTO 的 `IAppConvertor`，转子类会抛 `error.convertHelper.getConvertClass`。
- `[PRJ-017]` 治理面 Admin DTO 转换走 `app/convert/AdminGovernanceAppConvertor`
  或同类显式 `*AppConvertor` 方法。

## DTO 转换规范

| 场景 | 做法 |
|------|------|
| DO → 基类 DTO（如 `InvocationDTO`） | 可用 `ConvertHelper` + `IAppConvertor`，或 `AdminGovernanceAppConvertor` |
| DO → 详情 DTO（如 `InvocationDetailDTO`） | **必须** `AdminGovernanceAppConvertor.to*DetailDto()`，扩展字段在 AppService 填充 |
| PO ↔ DO | Repository 层 `ConvertHelper` 即可 |

## 开发与验收

- `[PRJ-018]` 开发前先读 `project/backend-development.md`，并对照 `vul-pass` 同域代码。
- `[PRJ-019]` 改完必须跑验收脚本：
  `powershell -File svmp/docs/internal/scripts/verify-open-api-ddd.ps1 -Compile`。
