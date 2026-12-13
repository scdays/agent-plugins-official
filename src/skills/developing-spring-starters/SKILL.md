---
name: developing-spring-starters
description: Spring Boot Starter 与 AutoConfiguration 的开发打法。当用户要求新增、修改或设计 Starter、AutoConfiguration、平台能力、starter 组件、EventBus、Task / Lock / Cache / Webhook / Telemetry 类可插拔能力时使用。
---

# Spring Boot Starter 开发

> **范围声明**：本技能是**通用 Spring Boot Starter 开发方法论**，不绑定任何事业部、产品线或公司框架。
> 公司暂无统一 starter 规范，因此本文件只写行业通行的最佳实践与框架自带机制；
> 涉及特定框架（spore / esmp 等）的装配纪律，走对应的框架层规则，不在本文件重复。
> 若目标框架有自己的 starter 基线（如 `spore-base-ddd` 的四层），以框架层规则为准。

## 适用场景

- 新增或修改一个 Starter / 平台能力组件
- 编写 `*AutoConfiguration` 与条件装配
- 把可插拔能力（EventBus、Task、Lock、Cache、Webhook、Telemetry 等）封装为 starter
- 排查 starter 装配失败、Bean 冲突、`enabled=false` 仍被加载等问题

## 开发前必须加载

1. `universal/general-coding.md`（`CODE-0xx`）—— 语言无关编码红线
2. `domain/java-backend.md`（`JAVA-0xx`）—— Java 语言约束
3. 若目标工程使用特定框架：对应框架层规则（如 `framework/spore-ddd-layers.md` 的 `FW-031`～`FW-036`）
4. `workflow/unit-testing.md`（`TEST-0xx`）—— 测试口径

## 核心原则

- `SPR-001` **能力边界清晰**：一个 starter 只提供一类可复用能力，不承载业务流程。
- `SPR-002` **不依赖业务**：starter 不得依赖业务服务、Controller、Ui、AppService 等上层或业务模块
  （另见 `FW-031`）。
- `SPR-003` **对外 API 最小化**：对外暴露的类型应稳定且语义明确，避免把底层实现类型泄漏出去。
- `SPR-004` **可关闭**：能力必须能被显式关闭，关闭后不装配核心 Bean。
- `SPR-005` **条件装配**：自动配置须用条件装配（`@ConditionalOn*` 或等价机制），
  避免在无配置时抢占业务 Bean（另见 `FW-034`）。
- `SPR-006` **不吞异常**：初始化失败须如实抛出，不得伪装启动成功（另见 `CODE-010`、`FW-035`）。
- `SPR-007` **依赖克制**：不为一个小能力引入重量级依赖（另见 `CODE-024`）。

## 标准包结构

```text
api          对外 API / 门面接口
annotation   注解
config       Properties / AutoConfiguration / BeanNames
core         默认核心实现
exception    统一异常
spi          扩展点
transport    通信 / 传输扩展，若适用
support      内部辅助类，不暴露给业务方
```

包名可按框架惯例调整，但**六类职责的分离必须保留**。

## 标准流程

1. 确认 starter 所属父工程与模块路径。
2. 搜索已有同类 starter，**优先复用现有模式**；确认是否已有相同能力，禁止重复造轮子。
3. 定义能力边界：只做平台 / 框架能力，不写具体业务流程。
4. 设计包结构与对外 API。
5. 定义配置项与默认值 → 实现 `*Properties`。
6. 实现 `*AutoConfiguration`，标注条件装配与 `enabled` 开关。
7. 注册自动配置（`spring.factories` 或当前 Spring Boot 版本对应的声明方式）。
8. 实现核心默认行为。
9. 处理可选依赖：确需按需加载的中间件用 `optional` + 条件装配；
   属基础能力的依赖（如 ORM、数据库迁移）**应强制依赖**，不要无差别 optional。
10. 补最小单测，**覆盖配置开启与关闭两种路径**（另见 `FW-036`）。
11. 运行目标模块编译 / 测试。
12. 输出验收摘要与未覆盖风险。

## 必须交付

- `pom.xml`
- `*Properties`（配置项与默认值）
- `*AutoConfiguration`（含条件装配与开关）
- 自动配置声明文件
- API 接口
- 默认实现
- 异常类
- 单测（含开关开 / 关两态）
- 配置示例或使用说明

## 关于可选中间件依赖

依赖处理方式按类型区分：

| 依赖类型 | 处理方式 | 原因 |
|---|---|---|
| 基础能力（ORM、数据库迁移、核心工具） | **强制依赖** | 每个服务都要用；optional 会让缺失时启动才报错，问题暴露更晚 |
| 可选能力（缓存、消息、对象存储、灰度） | `optional` + 条件装配 | 未引入依赖时服务仍应能启动 |
| 纯可选扩展点 | 不声明依赖，只定义 SPI 接口 | 由业务方自行实现 |

判断依据：**该能力缺失时，服务是否还能正常工作？** 能 → optional；不能 → 强制依赖。

## 验证命令

```bash
mvn -pl <module> -am test
```

测试范围过大时，至少运行：

```bash
mvn -pl <module> -am compile
```

## 禁止事项

- 禁止只新增 API 而不接自动配置。
- 禁止 starter 内写具体业务流程。
- 禁止无差别地把基础依赖设为 optional（见上表判断依据）。
- 禁止启动即连接外部资源，除非配置明确开启。
- 禁止吞掉初始化异常后伪装成功。
- 禁止未搜索已有 starter 就新建。
- 禁止没有测试却宣称完成。
- 禁止 `enabled=false` 时核心 Bean 仍被装配。
