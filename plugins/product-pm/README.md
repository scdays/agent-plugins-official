# 司南 · 资深产品经理

**版本：1.24.0**

司南（Compass）资深产品经理专家：需求梳理与澄清、用户故事与场景、原型思路、方案设计与对比、需求风险评估、15 段结构 PRD 撰写、多角色评审、资金幂等对账资损检查、数据合规与出稿自检。v1.20.0 升级为职能化专家（四问人格 + 交接契约，可接入多智能体流水线）；v1.22.0 迁并能力资产自包含；v1.23.0 包定名 product-pm；v1.24.0 技能定名 product-pm。

由 `tools/build_experts.py` 从事实源 `src/experts/` 自动生成，请勿手工编辑本目录（merge 模式的原有资产除外）。
本包由司南专家包（原 `sinan-pm`）演进而来：能力资产自包含（`skills/product-pm/assets/`），叠加职能化专家层，包与技能均定名 `product-pm`。

## 组成

- `agents/product-owner.md`：Agent 人格定义（四问结构）。
- `output-styles/product-owner.md`：可切换人格，`/output-style product-owner`。
- `contracts/`：交接契约（handoff 信封 + 路由表），多智能体预埋。
- `drills/`：演练用例与断言清单；`tools/_verify_product-owner.py`：结构自校验。
- `assets/`：量化门禁资产（评分卡 / 自检 / 出处）。
- 双 manifest：Claude `.claude-plugin/plugin.json` + Codex `plugin.json`，含 `profession` / `displayName` / `categoryId` 职能字段。

## 引用的共享技能（不复制）

- `/product-pm:product-pm`

## 四问人格

1. **判断域**：对什么结果负责，与哪些角色不重叠。
2. **验收标准**：可断言的门禁 ID（见人格文件表格）。
3. **升级条件**：触发转交的条件与目标角色，编排器路由表数据源。
4. **AI 协作契约**：AI 做什么、本岗保留什么判断、哪些不得外包。
5. **交接契约**：handoff.json 信封格式（单岗运行无副作用）。

## 自校验

```bash
cd <plugin-root> && python tools/_verify_product-owner.py
```
退出码 0 = 结构校验全过；D 组行为断言需按 `drills/drill-cases.md` 在真实会话人工执行。
