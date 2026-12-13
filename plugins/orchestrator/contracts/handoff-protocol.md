# 多智能体交接协议（Handoff Protocol）

> 单一事实源：所有职能专家包的 `${CLAUDE_PLUGIN_ROOT}/contracts/handoff-protocol.md` 由本文件生成。改此文件 → 重跑 `build_plugins.py --all` → 所有专家包同步。
> 用途：为 L1 串行交接 / L2 条件编排预留结构化契约。L0 单岗运行时本节不产生副作用。

## 1. 设计原则

1. **单一状态载体**：流水线各岗读写同一份 `.agent-state/handoff.json`，禁止各写私有副本。
2. **先追加后确认**：写回时追加条目，不覆盖他人条目；状态迁移用新条目表达，不原地改写历史。
3. **门禁驱动**：任何 `done` 必须引用一个可判定的 `gate`；未过门禁只能写 `blocked` / `needs_input`。
4. **可追溯**：每条交接带唯一 `id`、时间戳 `ts`、发起方 `from`、目标 `to`、产物路径 `artifacts`。
5. **幂等**：同 `id` 重复投递不产生重复副作用；消费方按 `id` 去重。

## 2. handoff 信封结构（JSON）

```json
{
  "id": "<UUID 或 <岗>-<序号>>",
  "from": "<product-owner | senior-engineer | java-backend-engineer | delivery-orchestrator | user>",
  "to": "<目标角色 | user>",
  "task": "<一句话任务描述>",
  "inputs": ["<输入产物路径或引用>"],
  "artifacts": ["<本岗产出路径>"],
  "gate": "<验收标准中的门禁 ID>",
  "status": "pending | done | blocked | needs_input",
  "reason": "<blocked/needs_input 时必填：原因与解除条件>",
  "ts": "<ISO-8601 时间戳>"
}
```

字段约束（**硬约束，违反即信封无效**）：
- `from` / `to` 必须是注册角色名（见路由表 `roles`）。
- `gate` 是**发出方据以放行的门禁 ID**（发出方视角："我凭什么转交"），必须能在**发出方** `persona.md`「验收标准」表中找到同名门禁。转交时填本岗已过的门禁；被阻断时填本岗未过的门禁并在 `reason` 说明解除条件。不得自造门禁 ID。
- `status` **只能取四个枚举值**：`pending`（待接收）、`done`（门禁全过）、`blocked`（门禁未过，需 `reason`）、`needs_input`（信息不足，需 `reason`）。**禁止自造** `transferred`、`in_progress`、`ready`、`blocked→ready` 等枚举外值——多智能体编排靠 status 过滤队列，枚举外值无法被识别。转交动作统一用 `pending` 表示"已发出待下游接收"，不要用 `transferred`。
- `status=done` 时 `artifacts` 非空；`status=blocked|needs_input` 时 `reason` 非空。
- `inputs` / `artifacts` 路径相对工作区根，禁止绝对路径。

## 3. 共享状态文件

路径：`<workspace>/.agent-state/handoff.json`

```json
{
  "version": 1,
  "pipeline": "<流水线标识，如 feature-001>",
  "roles": ["product-owner", "senior-engineer", "java-backend-engineer", "delivery-orchestrator"],
  "queue": [ <handoff 信封>, ... ],
  "decisions": [ "<ADR / 关键决策记录>" ],
  "updated": "<ISO-8601>"
}
```

- `queue` 为 append-only 数组；消费方读 `to == 自己` 且 `status == pending` 的条目。
- `decisions` 记录跨岗裁决，避免下游重复讨论已定结论（对齐 code-architect 的「项目工程档案」ADR 段）。
- 文件不存在时，单岗按无状态模式运行，不创建该文件。

## 4. 消费与产出协议

**入口（消费）**：
1. 读 `handoff.json`（不存在则跳过）。
2. 过滤 `to == 本岗 && status == pending`，按 `ts` 升序取第一条。
3. 校验 `inputs` 存在、`gate` 可判定；不满足则写 `needs_input` 并说明。
4. 执行本岗判断域，产出 `artifacts`。

**出口（产出）**：
1. 按「验收标准」逐条核对门禁，得到 `gate` 结果。
2. 追加一条新信封：`from=本岗`、`to=下一岗`、`status=done|blocked`、`gate=<门禁ID>`、`artifacts=[...]`。
3. 需要回执时，下游完成后追加 `status=done` 的回执条目（同 `id`，`to=本岗`）。

## 5. 角色注册

| 角色 | 判断域 | 上游 | 下游 |
|---|---|---|---|
| `product-owner` | 需求真伪、优先级、验收口径 | user | senior-engineer |
| `senior-engineer` | 技术取舍、质量红线、风险兜底 | product-owner | java-backend-engineer / delivery-orchestrator |
| `java-backend-engineer` | 企业级后端业务正确性 | senior-engineer | delivery-orchestrator |
| `delivery-orchestrator` | 端到端交付闭环、集成验收 | senior-engineer / java-backend-engineer | user |

**meta 角色**：`orchestrator`（调度官）是 L2 编排器，只做确定性路由与状态机，不在业务路由目标内；它派发的信封 `from=orchestrator`、`gate` 用 O1–O6 门禁（O1 路由命中、O2 信封合法、O3 硬停转人工、O4 幂等、O5 裁决序、O6 可追溯）。可运行实现见各专家包 `tools/orchestrator.py`，机器路由规格见 `routing-spec.json`。

> 角色扩展：新增角色须同时更新本表、路由表 `roles` 段、`routing-spec.json` 的 `roles` 与 `build_experts.py` 的 `EXPERTS` 配置，四处一致。
