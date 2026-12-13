---
scope: project
paths: ["project_backend/framework/platform/**/*", "project_backend/svmp/platform-admin/**/*", "project_backend/svmp/partner-gateway/**/*", "project_backend/svmp/open-api-service/**/*", "project_backend/svmp/vul-pass/**/*"]
---

# asset-security 产品线平台架构上下文

> 本文件描述产品线服务定位、职责边界与数据归属，属架构事实而非逐条禁列，
> 故以「定位 / 职责 / 禁止 / 归属」四类小节组织，不逐条编号。
> 编码红线见 `universal/general-coding.md`（`CODE-0xx`）与 `universal/security-compliance.md`（`SEC-0xx`）；
> 分层与基类见 `framework/spore-ddd-layers.md`（`FW-0xx`）。

## 总体定位

asset-security 产品线以 `platform-admin` 作为资产安全产品部网络安全管理平台的统一控制面，
以独立的 `asset-security-platform-starters` 承载可复用运行时 / 管理能力。

```text
platform-admin（统一控制面）
  ├── partner
  ├── eventcenter
  ├── taskcenter
  ├── webhook
  ├── invocation
  ├── operationcase
  └── audit

asset-security-platform-starters（独立 Starter 组）
  ├── asset-security-starter-eventbus
  ├── asset-security-starter-eventbus-admin
  └── asset-security-starter-task-admin（未来）
```

## 关键决策

| 决策 | 结论 |
|------|------|
| 统一控制面 | 使用 `platform-admin` 作为统一控制面 |
| Partner 定位 | Partner 是 `platform-admin` 的一个管理域，不是服务边界 |
| EventCenter 定位 | Event Center 管理能力放在 `platform-admin.eventcenter` |
| TaskCenter 定位 | 未来 Task Center 管理能力放在 `platform-admin.taskcenter` |
| EventBus runtime | 通过独立 `asset-security-starter-eventbus` 交付 |
| EventBus admin | 通过 `asset-security-starter-eventbus-admin` 被 `platform-admin` 引用 |
| Starter 组位置 | `project_backend/framework/platform/asset-security-platform-starters/` |
| 与既有 ESMP starters 的关系 | 不放入、不改造 `project_backend/framework/asset/esmp-starters` 作为 EventBus 承载位置 |
| open-api-service 定位 | 保留 mock / 回滚基线，不继续沉淀新的真实业务编排 |
| partner-gateway 定位 | Partner API 入站执行面，不做管理 CRUD / 事件治理 / Webhook 投递 |
| vul-pass 定位 | 真实漏洞业务服务，发布真实业务事件 |

## 服务边界

### platform-admin（统一控制面）

承载管理能力：

- `partner`：Partner、凭证、能力授权、流控配置。
- `eventcenter`：事件目录、Schema、订阅、事件轨迹、消费轨迹、DLQ、重放、审计。
- `taskcenter`：任务定义、实例、调度、监控、补偿。
- `webhook`：Webhook 配置、Secret 轮换、投递、重试、delivery log。
- `invocation`：API 调用记录、限流命中、调用统计。
- `operationcase`：运营案件、timeline、workspace 聚合。
- `audit`：管理操作审计、敏感操作留痕。

必须：

- `[PRJ-043]` `eventcenter` 保持通用命名和通用模型，不设计成 Partner 专属。
- `[PRJ-044]` 各管理域之间通过 AppService / DomainService 协作，不直接跨域访问 Repository / Mapper
  （另见 `FW-001`）。
- `[PRJ-045]` 表、权限、接口命名预留未来按域拆分为独立服务的能力。
- `[PRJ-046]` 管理面可以引用 admin starter，但不承载 runtime starter 的具体业务执行职责。

禁止：

- `[PRJ-030]` 禁止把 EventBus runtime 业务执行逻辑写入 `platform-admin`。
- `[PRJ-031]` 禁止让 `platform-admin` 直接侵入各业务服务数据库。
- `[PRJ-032]` 禁止把 `platform-admin` 建模为只服务 Partner 的窄管理后台。

### partner-gateway（Partner API 入站执行面）

职责：Token 校验、能力码拦截、限流执行、调用记录采集、请求追踪、
`route-mode` 决策（路由到 mock 或真实业务服务）、发布 `InvocationRecordedEvent`。

禁止：

- `[PRJ-033]` 禁止承担 Partner 管理 CRUD。
- `[PRJ-034]` 禁止承担 Webhook 投递。
- `[PRJ-035]` 禁止承担事件治理、DLQ、重放管理。

### open-api-service（mock / 回滚基线）

职责：mock 风险排查、mock 修复核验、mock 接入测试、mock 处置测试、
mock Export / Webhook / OperationCase 业务事件产生，作为 `route-mode=mock` 的回滚基线。

禁止：

- `[PRJ-036]` 禁止继续沉淀新的真实业务编排。
- `[PRJ-037]` 禁止承担平台管理面职责。
- `[PRJ-038]` 禁止与真实业务数据混库混表。

> 本服务的包结构与 DTO 转换约束另见 `project/open-api-service-layout.md`（`PRJ-013`～`PRJ-019`）。

### vul-pass（真实漏洞业务服务）

职责：真实漏洞实例、真实验证 / 处置 / 修复核验、真实扫描编排、真实业务 payload、
发布真实业务事件。

原则：

1. 与 `vuln-task-center` 协作完成扫描任务治理。
2. 通过事件接入 `platform-admin.webhook` 和 `platform-admin.eventcenter`。

## Starter 边界

### 独立 Starter 组

资产安全平台级 Starter 使用独立工程组：

```text
project_backend/framework/platform/asset-security-platform-starters/
```

必须：

- `[PRJ-047]` 与既有 `project_backend/framework/asset/esmp-starters/` 分离。
- `[PRJ-048]` Starter 不依赖具体业务服务、Controller、Ui、AppService（另见 `FW-031`）。
- `[PRJ-049]` Starter 能力边界清晰，不承载具体业务流程。
- `[PRJ-050]` 自动配置必须支持 `enabled` 开关和条件装配（另见 `FW-034`）。
- `[PRJ-051]` 可选中间件依赖必须 optional 或条件装配（产品线纪律，见 `ESMP-ST-003`）。

### EventBus Starter（runtime）

`asset-security-starter-eventbus` 是 runtime starter，业务微服务引用。

对外抽象：`DomainEvent` / `EventEnvelope` / `EventBus` / `EventHandler` / `@EventListener`。

发布语义：

- `publish`：非事务场景立即发布。
- `publishAsync`：高频低价值异步事件，不阻塞主链路。
- `publishAfterCommit`：事务提交后发布。
- `publishReliable`：写 Outbox，保证最终发布。

禁止：

- `[PRJ-039]` API 直接暴露 Kafka Producer / Consumer。
- `[PRJ-040]` 无开关自动启动后台线程。
- `[PRJ-041]` 启动即连接外部中间件，除非配置明确开启。
- `[PRJ-042]` DLQ 失败影响主业务线程。

### EventBus Admin Starter（control）

`asset-security-starter-eventbus-admin` 是 control starter，供 `platform-admin` 引用。

职责：事件目录、Schema 管理、订阅管理、事件轨迹、消费轨迹、DLQ 查询、受控重放、审计。

## 数据归属

| 服务 / 模块 | 数据归属 |
|-------------|----------|
| `platform-admin` | partner、credential、capability、webhook config、invocation、operation case、event catalog、event schema、subscription、trace、DLQ、audit |
| `open-api-service` | mock task、mock sub task、mock vuln instance、mock verify fix job、mock export 等 mock 数据 |
| `vul-pass` | 真实任务、真实漏洞实例、真实修复核验、真实 export / artifact 业务数据 |
| `vuln-task-center` | scanner vendor、scanner capability、scan sub task、reconcile diff、scanner template |

## 事件链路

### 调用记录事件

```text
partner-gateway
  → InvocationRecordedEvent（publishAsync）
  → topic = open-platform-invocation
  → platform-admin.invocation
  → api_invocation
```

要求：

1. 调用记录事件不得阻塞 Partner API 主链路。
2. 消费端按 invocationId / idempotentKey 幂等。
3. Kafka 短时故障应降级为日志 / metrics，不导致主接口失败。

### Webhook 业务事件

```text
vul-pass / open-api-service
  → OpenPlatformWebhookEvent（publishAfterCommit / publishReliable）
  → topic = open-platform-webhook
  → platform-admin.webhook
  → webhook_delivery_log
```

要求：

1. Webhook 投递由 `platform-admin.webhook` dispatcher / worker 负责。
2. 投递前按 Partner webhook 配置做 HMAC-SHA256 签名。
3. 投递失败写 delivery log 并进入重试 / DLQ 链路。
4. 重试、重放、补偿属于敏感操作，必须审计（另见 `SEC-014`）。

## 建设顺序

推荐顺序：

```text
Phase 0  命名与工程边界确认
Phase 1  asset-security-platform-starters 建项
Phase 2  asset-security-starter-eventbus MVP
Phase 3  platform-admin 建项与 eventcenter 基础域
Phase 4  调用记录事件链路接入
Phase 5  Webhook 业务事件链路接入
Phase 6  Event Center 管理面与 eventbus-admin
Phase 7  Outbox / Inbox / DLQ / 重放增强
Phase 8  Task Center 融合规划落地
```

## 开发前必读文档

涉及资产安全平台架构、开放平台解耦、EventBus、TaskCenter、Webhook、platform-admin、
partner-gateway、open-api-service、vul-pass 边界的任务，开发前必须同时参考：

- `svmp/docs/internal/platform-admin-控制面建设/01-架构与总览/资产安全平台控制面与EventBus-Starter架构设计.md`
- `svmp/docs/internal/platform-admin-控制面建设/03-落地方案/资产安全平台控制面与EventBus-Starter实施规划.md`
- `svmp/docs/internal/platform-admin-控制面建设/03-落地方案/asset-security-starter-eventbus-MVP开发设计.md`
- `svmp/docs/internal/platform-admin-控制面建设/03-落地方案/platform-admin建项与首批EventCenter落地方案.md`
- `svmp/docs/internal/open-gateway-网关合并改造/01-架构与总览/open-gateway合并与平台业务解耦改造方案.md`

## 与其他规则的关系

1. 本文件是 asset-security 产品线级架构上下文，不覆盖公司级研发规范、安全、测试、Maven、Java 红线。
2. 后端实现仍必须遵守 `framework/spore-ddd-layers.md`（`FW-0xx`）等 DDD 规则。
3. Starter 实现仍必须遵守 `framework/spore-ddd-layers.md`（`FW-031`～`FW-036`）
   与 `domain/java-backend.md`（`JAVA-002`）。
4. `open-api-service` 修改仍必须遵守 `project/open-api-service-layout.md`（`PRJ-013`～`PRJ-019`）。
