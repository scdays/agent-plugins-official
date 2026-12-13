---
scope: project
paths: ["project_backend/**/*.java", "project_backend/**/pom.xml"]
---

# ESMP 后端工程约定

> 本文件承载本产品线后端的落地映射：
> 包根坐标、基类继承模板、starter 选型、模块专项约束与验收命令。
> 方法论与通用规约在全局：后端开发打法见 `/developing-backend-services`，
> 分层与基类通则见 `framework/spore-ddd-layers.md`（`FW-0xx`），
> 语言约束见 `domain/java-backend.md`（`JAVA-0xx`），
> 编码红线见 `universal/general-coding.md`（`CODE-0xx`）。

## 工程坐标

| 用途 | 路径 |
|---|---|
| 框架 spore（公司级，DDD 四层基类） | `project_backend/framework/spore/` |
| 框架 asset（esmp 脚手架与 starter） | `project_backend/framework/asset/` |
| 平台级 Starter（独立工程组） | `project_backend/framework/platform/asset-security-platform-starters/` |
| 默认参考工程 | `project_backend/svmp/vul-pass/` |
| 统一控制面 | `project_backend/svmp/platform-admin/` |
| Partner 入站网关 | `project_backend/svmp/partner-gateway/` |
| 开放平台 mock / 回滚基线 | `project_backend/svmp/open-api-service/` |
| DDD 参考实现 | `project_backend/framework/asset/esmp-starters/esmp-starter-task/` |
| DDD 规范原文 | `project_backend/framework/spore/spore-base-ddd/README.md` |

## 包根坐标

- `[PRJ-052]` 业务代码包根 `com.vtc.{domain}`（vul-pass 为 `com.vtc.security`）。
- `[PRJ-053]` 框架 spore 包根 `com.botany.spore.*`。
- `[PRJ-054]` 框架 asset 包根 `com.vtc.core.*` 与 `com.vtc.{starter}.*`。

## 基线选择与继承模板

- `[PRJ-055]` 本产品线统一使用 spore **DDD 四层**基线（非 MVC 单层）；
  判据是存在 `domain/` `app/` `ui/` `infra/` 四层包结构（另见 `FW-041`）。

```java
// App
public class FooAppServiceImpl
    extends AppServiceImpl<IFooDomainService, FooDO, FooDTO>
    implements IFooAppService { }

// Domain
public class FooDomainServiceImpl
    extends DomainServiceImpl<IFooRepository, FooDO>
    implements IFooDomainService { }

// Infra
public class FooRepositoryImpl
    extends DatabaseRepositoryImpl<FooMapper, FooDO, FooPO>
    implements IFooRepository { }
```

- `[PRJ-056]` `AppServiceImpl` 的泛型顺序是 **DS、DO、DTO**——第三泛型绑定 `BaseDTO`
  的子类型，第二泛型绑定 `BaseDO` 的子类型（另见 `FW-008`）。

## 实体与转换器

- `[PRJ-057]` DO 继承 `BaseDO` / `BaseAuditDO`；PO 继承 `BasePO` /
  `BaseAuditNoneVerPO` 并加 `@TableName`。
- `[PRJ-058]` Mapper 继承 `IBaseMapper<{Entity}PO>`，**禁止** `BaseMapper`
  （另见 `FW-010`）。
- `[PRJ-059]` **Domain DO 不加 `@Component` / `@Scope("prototype")`**（另见 `PRJ-002`）。
- `[PRJ-060]` 新建 DO/PO 必建 `*DomainConvertor`（`implements IDomainConvertor<DO, PO>`
  + `@Component`）；新建 DTO 必建 `*AppConvertor`（`implements IAppConvertor<DTO, DO>`
  + `@Component`）。漏建运行期抛 `error.convertHelper.getConvertClass`
  （另见 `FW-018`～`FW-023`）。
- `[PRJ-061]` 详情 DTO（如 `*DetailDTO`）**不得**用 `ConvertHelper.convert` 自动转换——
  框架只注册了 DO ↔ 基类 DTO 的转换器且按精确类型名匹配；
  须在 `*AppConvertor` 中显式提供 `to*DetailDto()` 并在 AppService 调用
  （另见 `FW-021`、`FW-022`、`PRJ-016`）。

## UI 版本路径

- `[PRJ-062]` UI 版本路径按模块自定，新建前先查同模块已有 `*Ui.java`：
  pass 域 `ui/pass/v3/`（新功能）或 `ui/pass/v1/`（对接旧流程）；
  asset 域 `ui/asset/`（无版本子目录）；其他域参照同域既有包结构
  （另见 `PRJ-003`）。

## 缺陷修复专项

- `[PRJ-063]` 定位时先搜索**同域同类实现**确认正确模式，优先扩展既有实现而非另起一套
  （另见 `CODE-001`）。
- `[PRJ-064]` 修改范围不得超出该缺陷的根因所在处；禁止顺手重构相邻模块
  （另见 `CODE-029`、`CODE-030`）。
- `[PRJ-065]` 涉及 DDD 分层的修复，必须把代码改回**正确层级**，而不是在错误层级打补丁
  （另见 `FW-001`～`FW-007`）。
- `[PRJ-066]` 涉及台账（ledger）的修复，先确认写账时是否已挂上主任务，
  禁止用新抽象 / 兼容层掩盖未读完的调用链（另见 `project/ponytail-gate.md`）。

## Starter 坐标与产品线纪律

- `[PRJ-067]` starter 坐标见 `project/starter-dependencies.md`（`PRJ-006`～`PRJ-009`）；
  新增前先查目标工程 `pom.xml` 是否已有同类依赖，禁止重复引入。
- `[PRJ-068]` **中间件类依赖必须 optional 或条件装配**（Kafka、Redis、Minio、
  Elasticsearch 等）——强依赖会导致 local 启动与单测场景无法运行。
  基础能力依赖（ORM、数据库迁移）**不适用**此条，应强制依赖
  （判断依据见全局 `/developing-spring-starters` 的「关于可选中间件依赖」表）。
- `[PRJ-069]` **可关闭能力必须真正可关**：`enabled=false` 时不得装配核心 Bean，
  且需验证装配结果。
- `[PRJ-070]` **启动行为必须显式开关**：启动后台线程、连接外部中间件、
  注册监听器，全部由配置明确开启。
- `[PRJ-071]` **不暴露底层类型**：对外 API 不直接暴露 Kafka Producer / Consumer
  等中间件类型，除非该 starter 明确以该中间件为唯一抽象。
- `[PRJ-072]` **EventBus 专项**：业务方只依赖统一事件 API
  （`EventBus` / `DomainEvent` / `EventHandler` / 监听注解）；local transport 必须可单测；
  生产 transport 必须条件装配；死信失败不得影响主业务线程；
  事务后发布在无事务时须有明确降级语义。

## open-api-service 专项

- `[PRJ-073]` `com.vtc.openapi` 下只允许 `app/` `domain/` `infra/` `ui/` 四个顶层包
  + 根类 `ApplicationStart.java`；禁止新建 `common` `web` `governance` `pipeline`
  `handler` `adapter` `service`（另见 `PRJ-013`）。

## 验收命令

- `[PRJ-074]` 优先运行与改动最接近的验证：
  `mvn -pl <module> -am test`；测试过大或环境不足时至少
  `mvn -pl <module> -am compile`；默认跳过测试的模块须显式加 `-DskipTests=false`
  （另见 `JAVA-009`）。
- `[PRJ-075]` open-api-service 改动**必须**运行
  `powershell -File svmp/docs/internal/scripts/verify-open-api-ddd.ps1 -Compile`
  （另见 `PRJ-019`）。
- `[PRJ-076]` **编译必须用 JDK 8**：系统 `JAVA_HOME` 指向 JDK 21，
  lombok 1.18.12 不支持 JDK 16+ 模块系统，会报
  `IllegalAccessError: lombok.javac.apt.LombokProcessor`。
  编译前设 `JAVA_HOME="C:\Program Files\Java\jdk1.8.0_202"`。
- `[PRJ-077]` **Maven 本地仓库为 `D:\storage\maven-repository-default`**（非默认的
  `~/.m2/repository`）。离线构建 `-o` 前先确认依赖已在此仓库就位；
  依赖缺失时先联网补齐，不要改仓库路径绕过。

## 禁止事项

- 禁止在代码中内联完全限定类名（另见 `CODE-016`，改完跑
  `python ~/.claude/tools/check-fqn.py <改动文件>`）。
- 禁止 Domain DO 添加 Spring 原型 Bean 注解（`@Component` / `@Scope("prototype")`）。
- 禁止 UI 层写业务逻辑或注入 Repository / Mapper。
- 禁止绕过框架基类手写 CRUD。
- 禁止 Domain 层依赖 UI DTO / Params。
- 禁止引入与目标工程已有能力重复的依赖。
- 禁止用 `ConvertHelper` 自动转详情 DTO。
- 禁止 open-api-service 新建顶层包。
