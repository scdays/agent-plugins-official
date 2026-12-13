---
name: orchestrator
description: 多智能体编排器（调度官）：L2 按路由表自动派发任务、维护 handoff 队列与状态机、硬停升级与幂等去重；L3 计划驱动并行自治（stage-linear fan-out/fan-in、原子派发、聚合冲突升级）。确定性调度 meta 角色，不做业务判断、不产出业务内容、不作为业务路由目标；含可运行引擎 orchestrator.py 与机器路由规格。
---

# 调度官 · orchestrator 技能入口

本技能是职能专家的**路由入口**，不复制共享技能实体。技能通过命名空间调用，实体留在来源包中，避免多份漂移。

## 调用的共享技能

- `/dev-workflow:routing-dev-tasks` — 来自共享技能库 `dev-workflow`（本包引用，不复制实体）

## 独立入口技能

（无独立入口，按判断域路由）

## 判断域与门禁

人格见 `${CLAUDE_PLUGIN_ROOT}/output-styles/orchestrator.md`（四问结构）；门禁 ID 与升级条件见同文件的「验收标准」「升级条件」两节。多智能体交接格式见 `${CLAUDE_PLUGIN_ROOT}/contracts/handoff-protocol.md`，路由表见 `${CLAUDE_PLUGIN_ROOT}/contracts/routing-table.md`。
