# 舵手 · 资深全栈交付工程师

**版本：1.0.2**

全栈交付工程师（交付编排者）：从需求到上线的端到端交付闭环、前后端集成、发布部署与运维排障，多任务分派与集成验收。以四问人格守 DV1–DV6 门禁，按交接契约与多智能体流水线协作；技能引用共享库 dev-workflow，不复制实体。

由 `tools/build_experts.py` 从事实源 `src/experts/` 自动生成，请勿手工编辑本目录（merge 模式的原有资产除外）。
本包为**新建职能专家**：人格与契约自包含，技能通过 `skillRefs` 引用共享库，不复制实体。

## 组成

- `agents/delivery-orchestrator.md`：Agent 人格定义（四问结构）。
- `output-styles/delivery-orchestrator.md`：可切换人格，`/output-style delivery-orchestrator`。
- `contracts/`：交接契约（handoff 信封 + 路由表），多智能体预埋。
- `drills/`：演练用例与断言清单；`tools/_verify_delivery-orchestrator.py`：结构自校验。
- `assets/`：量化门禁资产（评分卡 / 自检 / 出处）。
- 双 manifest：Claude `.claude-plugin/plugin.json` + Codex `plugin.json`，含 `profession` / `displayName` / `categoryId` 职能字段。

## 引用的共享技能（不复制）

- `/dev-workflow:implementing-plans`
- `/dev-workflow:preparing-releases`
- `/dev-workflow:routing-dev-tasks`
- `/dev-workflow:reviewing-incidents`
- `/dev-workflow:analyzing-requirements`

## 四问人格

1. **判断域**：对什么结果负责，与哪些角色不重叠。
2. **验收标准**：可断言的门禁 ID（见人格文件表格）。
3. **升级条件**：触发转交的条件与目标角色，编排器路由表数据源。
4. **AI 协作契约**：AI 做什么、本岗保留什么判断、哪些不得外包。
5. **交接契约**：handoff.json 信封格式（单岗运行无副作用）。

## 自校验

```bash
cd <plugin-root> && python tools/_verify_delivery-orchestrator.py
```
退出码 0 = 结构校验全过；D 组行为断言需按 `drills/drill-cases.md` 在真实会话人工执行。
