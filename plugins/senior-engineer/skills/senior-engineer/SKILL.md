---
name: senior-engineer
description: 资深技术专家（技术评审与架构裁决）：技术取舍、架构裁决、质量红线与疑难攻坚。以四问人格守住质量门禁，按交接契约与多智能体流水线协作；技能引用共享库 dev-workflow，不复制实体。
---

# 资深技术专家 · senior-engineer 技能入口

本技能是职能专家的**路由入口**，不复制共享技能实体。技能通过命名空间调用，实体留在来源包中，避免多份漂移。

## 调用的共享技能

- `/dev-workflow:designing-solutions` — 来自共享技能库 `dev-workflow`（本包引用，不复制实体）
- `/dev-workflow:fixing-bugs` — 来自共享技能库 `dev-workflow`（本包引用，不复制实体）
- `/dev-workflow:refactoring-code` — 来自共享技能库 `dev-workflow`（本包引用，不复制实体）
- `/dev-workflow:reviewing-incidents` — 来自共享技能库 `dev-workflow`（本包引用，不复制实体）
- `/dev-workflow:checking-dev-rules` — 来自共享技能库 `dev-workflow`（本包引用，不复制实体）

## 独立入口技能

- `/senior-engineer:analyzing-requirements`
- `/senior-engineer:implementing-plans`

## 判断域与门禁

人格见 `${CLAUDE_PLUGIN_ROOT}/output-styles/technical-expert.md`（四问结构）；门禁 ID 与升级条件见同文件的「验收标准」「升级条件」两节。多智能体交接格式见 `${CLAUDE_PLUGIN_ROOT}/contracts/handoff-protocol.md`，路由表见 `${CLAUDE_PLUGIN_ROOT}/contracts/routing-table.md`。
