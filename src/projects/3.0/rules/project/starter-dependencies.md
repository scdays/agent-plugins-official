---
scope: project
paths: ["project_backend/**/pom.xml"]
---

# ESMP Starter 选用与依赖边界

> 通用依赖纪律见 `universal/general-coding.md`（`CODE-024`～`CODE-026`）。

## 父 POM 选用

父 POM 选 `esmp-core`（核心域）或 `esmp-support`（支撑域），版本由 `esmp-boot-dependencies` 统一管理。

## Starter 选用对照

| 需求 | 依赖 |
|------|------|
| 基础能力（必选） | `esmp-starter-core` |
| 防重复提交 | `esmp-starter-redis` + `@DuplicateRequest` |
| 任务调度 | `esmp-starter-task` |
| ES 搜索 | `esmp-starter-elasticsearch` |
| 状态机 | `esmp-starter-statemachine` |
| 操作日志 | `spore-starter-operlogs` + `@OperateLog` |
| 数据库版本 | `spore-starter-liquibase`（父 POM 通常已含） |

## 项目硬约束

- `[PRJ-006]` 新增 Starter 前，先查 `vul-pass/pom.xml` 是否已有同类依赖，避免重复引入。
- `[PRJ-007]` 修改 `pom.xml` 前必须确认：现有依赖是否已具备、BOM/父 POM 是否已管理版本、
  `scope` 是否正确、是否 `optional`、传递依赖是否冲突（另见 `JAVA-002`）。
- `[PRJ-008]` 禁止顺手新增依赖；需要新中间件时先确认是否已有 starter 可承载能力
  （另见 `CODE-024`）。

## 开发影响面

- `[PRJ-009]` 改动 `project_backend/framework/platform/**` 或 `esmp-starters*` 下的代码时，
  必须同时核对 `FW-018`～`FW-028` 的 Starter 开发约束与 EventBus 附加约束。
