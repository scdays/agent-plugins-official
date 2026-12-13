---
scope: framework
paths: ["**/*.java"]
---

# spore 框架约定（公司级）

spore 是公司级框架，各事业部共用；本文件置于全局框架层。事业部特有口径（esmp / asset 平台）在项目层，不写入本文件。

## 0. 两套基线与选择判据

spore 提供两套互不兼容的基线，建线前必须先确认使用哪套：

| 基线 | 模块 | 结构 | 基类 |
|---|---|---|---|
| **DDD 四层** | `spore-base-ddd` | UI / App / Domain / Infra 四层 | `BaseUI` / `AppServiceImpl` / `DomainServiceImpl` / `DatabaseRepositoryImpl` |
| **MVC 单层** | `spore-base-mvc` | Action → Service → Mapper | `BaseAction` / `BaseServiceImpl` |

- `[FW-041]` **基线选择**：新建微服务前先确认目标工程属 DDD 还是 MVC 模式，
  同一工程内不得混用两套基线。DDD 工程的判据是存在 `domain/` `app/` `ui/` `infra/` 四层包结构。
- `[FW-001]` **调用链单向**：`Ui → AppService → DomainService → Repository → Mapper → PO`；
  禁止反向依赖、跳层依赖与跨层模型泄漏。
- `[FW-002]` AppService 禁止注入 Mapper 或 DO；跨层访问必须走领域服务 + Convertor。
- `[FW-003]` PO 必须带 Convertor，禁止 PO 直接出层（另见 `CODE-013`）。
- `[FW-004]` Domain 层不得依赖 UI DTO、请求 Params、响应 VO，也不得依赖 UI/App 层。
- `[FW-005]` Repository 只做持久化抽象与 DO/PO 转换，不写业务编排，不向上层暴露 PO。
- `[FW-006]` Mapper 只做数据库访问，不承载业务判断，不拼接不安全 SQL（另见 `CODE-012`）。
- `[FW-007]` 跨服务调用、事务编排、领域协调放在 AppService；实体内部规则放在 DomainService。

## 1. DDD 基线继承契约

```java
public abstract class BaseUI
public class AppServiceImpl<DS extends IDomainService<D>, D extends BaseDO, T extends BaseDTO>
        implements IAppService<T>
public class DomainServiceImpl<DR extends IDatabaseRepository<D>, D extends BaseDO>
        implements IDomainService<D>
public class DatabaseRepositoryImpl<BM extends IBaseMapper<P>, D extends BaseDO, P extends BasePO>
        implements IDatabaseRepository<D>
public interface IDomainService<D extends BaseDO>
public interface IAppService<T extends BaseDTO>
public interface IDatabaseRepository<D extends BaseDO>
```

## 2. 泛型参数要求

- `[FW-008]` **泛型参数不得省略约束**：`AppServiceImpl` 须声明 `DS` / `D` / `T`
  三个类型变量，其中 `DS` 绑定 `IDomainService<D>`、`D` 绑定 `BaseDO`、`T` 绑定 `BaseDTO`。
- `[FW-009]` `DomainServiceImpl` 的第一个泛型是 `DR extends IDatabaseRepository<D>`
  （不是 `Repository`），第二个是 `D extends BaseDO`。
- `[FW-010]` `DatabaseRepositoryImpl` 的第一个泛型是 `BM extends IBaseMapper<P>`
  （不是 `BaseMapper`），第二三为 `D extends BaseDO` / `P extends BasePO`。
- `[FW-011]` 三个实现类分别持有受保护字段：`AppServiceImpl.domainService`（`DS`）、
  `DomainServiceImpl.databaseRepository`（`DR`）、`DatabaseRepositoryImpl.baseMapper`（`BM`）；
  子类通过它们访问下层，不得自行注入 Mapper 或 Repository。
- `[FW-012]` 新建 Ui 继承 `BaseUI`；新建 AppServiceImpl / DomainServiceImpl /
  RepositoryImpl / Mapper 必须继承框架约定基类，不得另起平行实现。
- `[FW-013]` 单表 CRUD 优先继承泛型基类，不在各层重复实现 save/page/list/getById。
  基类已提供 `save` / `saveOrUpdate` / `removeById` / `removeByIds` / `remove` /
  `updateById` / `updateByIdIncludeNull` / `update` / `list` / `listByIds` / `getById` 全套方法。

## 3. 实体与 DTO 基类

- `[FW-014]` DO 基类：`BaseDO`（仅含 `_username`）与 `BaseAuditDO extends BaseDO`
  （含 `createTime` / `createUser` / `updateTime` / `updateUser` / `dataVersion`）。
- `[FW-015]` DTO 基类：`BaseDTO` 与 `BaseAuditDTO extends BaseDTO`。
- `[FW-016]` PO 基类为 `BasePO`（含审计版 `BaseAuditNoneVerPO` 等变体，见各工程实际定义）。
- `[FW-017]` DO/DTO/PO 字段保持镜像，转换用 Convertor，不手写大量 setter。

## 4. Convertor 契约（关键）

```java
public interface IConvertor { }   // 标记接口，无方法
public interface IAppConvertor<T extends BaseDTO, D extends BaseDO> extends IConvertor
public interface IDomainConvertor<D extends BaseDO, P extends BasePO> extends IConvertor
```

- `[FW-018]` **两个 Convertor 必须同批建立**：新建 DO/PO 必建 `IDomainConvertor` 实现；
  新建 DTO 必建 `IAppConvertor` 实现。漏建会在运行期抛
  `error.convertHelper.getConvertClass`（另见 `FW-020`）。
- `[FW-019]` Convertor 实现须标注 `@Component` 并注册为 Spring Bean——
  `ConvertHelper` 通过 `ApplicationContextHelper.getSpringFactory().getBeansOfType(IConvertor.class)`
  收集可用转换器，未注册的 Convertor 等同于不存在。
- `[FW-020]` **ConvertHelper 是精确类型名匹配，不是继承匹配**。`getConvertClass` 逻辑：
  遍历所有 `IConvertor` Bean 的泛型接口，若接口两个泛型参数中恰有 2 个与
  source/destin 的类型名完全相等（`getTypeName().equals(...)`）则命中；
  否则抛 `error.convertHelper.getConvertClass`。由此得出三条硬约束：
  - `[FW-021]` 转换目标必须是 Convertor 泛型里声明的那个精确类型；
    转 `*DetailDTO` 这类基类 DTO 的子类必然失败——框架只注册了 DO ↔ 基类 DTO 的转换器。
  - `[FW-022]` 需要详情 DTO 时，须在 `IAppConvertor` 实现中显式提供
    `to*DetailDto()` 方法并在 AppService 中调用；不得依赖 `ConvertHelper` 自动转换。
  - `[FW-023]` 同一 Convertor 类不得同时承担基类 DTO 与详情 DTO 两种目标的自动匹配，
    否则泛型参数不唯一会导致匹配歧义。

## 5. REST 接口层

- `[FW-024]` Ui 类用 `@RestController` + `extends BaseUI`，构造器注入 `I*AppService`，
  不用 `@Autowired` 字段注入。
- `[FW-025]` 类用 `@Api(tags = "...")` 标注模块，方法用 `@ApiOperation(value = "...")`。
- `[FW-026]` 写操作（POST/PUT/DELETE）加 `@DuplicateRequest` 防重。
- `[FW-027]` 返回类型约定：单条/操作结果用 `Result<T>`；分页用 `PageInfo<P>`，
  分页参数用 `PageRequest` 并调用 `super.getPageInfo(pageRequest)`；
  文件下载用 `void` + `HttpServletResponse`。

## 6. MVC 基线（单层模式）

- `[FW-028]` MVC 模式基类为 `BaseAction`（Action 层）、`IBaseService` / `BaseServiceImpl`
  （Service 层），无 Domain / Repository / Convertor 分层。
- `[FW-029]` MVC 工程不得引入 DDD 四层的 `DomainServiceImpl` / `DatabaseRepositoryImpl`
  等基类；DDD 工程同理不得使用 `BaseAction`。
- `[FW-030]` MVC 模式的分层职责与命名约定由各工程自定义，本文件不覆盖。

## 7. Starter 通用约束（框架通则）

公司暂无统一 starter 规范，以下仅为通用工程通则与框架自带的装配纪律，不构成公司标准。
产品线特有纪律（如中间件依赖必须 optional）由各产品线自己的规则声明，不写在本文件。

- `[FW-031]` Starter 不得依赖具体业务服务、Controller、Ui、AppService，
  不得承载具体业务流程。
- `[FW-032]` **Starter 包结构按职责分离**：对外 API 放在 `api` 包或语义等价的公开包；
  注解放在 `annotation` 包；配置类放在 `config` 包；默认实现放在 `core` 包；
  扩展点放在 `spi` / `transport` 包；异常类放在 `exception` 包；
  内部辅助类放在 `support` 包（不暴露给业务方）。
- `[FW-033]` 配置项集中到 `*Properties`，不得散落为魔法值（另见 `CODE-017`）。
- `[FW-034]` 必须提供 `*AutoConfiguration`；自动配置使用条件装配，
  避免无配置时抢占业务 Bean。
- `[FW-035]` 禁止吞掉初始化异常后伪装启动成功（另见 `CODE-010`）。
- `[FW-036]` Starter 必须提供最小单测，覆盖配置开启与关闭两种路径。

## 8. 命名约定

- `[FW-037]` 同一业务实体在各层保持相同前缀（如 `VulScanTask`），仅用后缀区分职责：
  `*Ui` / `*DTO` / `*Params` / `*DO` / `*PO` / `*Mapper` / `*Repository` /
  `*DomainService` / `*AppService` / `*DomainConvertor` / `*AppConvertor`。
- `[FW-038]` Convertor 实现类命名：DO↔PO 用 `*DomainConvertor`，DTO↔DO 用 `*AppConvertor`。

## 9. 验收

- `[FW-039]` 新增实体须交付完整配套件（DO/PO/Mapper/两个 Convertor/Repository/
  DomainService/AppService/Ui），禁止半截脚手架（另见 `CODE-021`）。
- `[FW-040]` 交付时须说明：是否存在跨层依赖、模型泄漏、未闭合的自动配置开关，
  以及 Convertor 的注册与转换目标是否匹配。
