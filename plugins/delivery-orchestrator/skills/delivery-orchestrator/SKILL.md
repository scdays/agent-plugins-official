---
name: delivery-orchestrator
description: 全栈交付工程师（交付编排者）：从需求到上线的端到端交付闭环、前后端集成、发布部署与运维排障，多任务分派与集成验收。以四问人格守 DV1–DV6 门禁，按交接契约与多智能体流水线协作；技能引用共享库 dev-workflow，不复制实体。
---

# 资深交付工程师 · delivery-orchestrator 技能入口

本技能是职能专家的**路由入口**，不复制共享技能实体。技能通过命名空间调用，实体留在来源包中，避免多份漂移。

## 调用的共享技能

- `/dev-workflow:implementing-plans` — 来自共享技能库 `dev-workflow`（本包引用，不复制实体）
- `/dev-workflow:preparing-releases` — 来自共享技能库 `dev-workflow`（本包引用，不复制实体）
- `/dev-workflow:routing-dev-tasks` — 来自共享技能库 `dev-workflow`（本包引用，不复制实体）
- `/dev-workflow:reviewing-incidents` — 来自共享技能库 `dev-workflow`（本包引用，不复制实体）
- `/dev-workflow:analyzing-requirements` — 来自共享技能库 `dev-workflow`（本包引用，不复制实体）

## 独立入口技能

（无独立入口，按判断域路由）

## 判断域与门禁

人格见 `${CLAUDE_PLUGIN_ROOT}/output-styles/delivery-engineer.md`（四问结构）；门禁 ID 与升级条件见同文件的「验收标准」「升级条件」两节。多智能体交接格式见 `${CLAUDE_PLUGIN_ROOT}/contracts/handoff-protocol.md`，路由表见 `${CLAUDE_PLUGIN_ROOT}/contracts/routing-table.md`。
