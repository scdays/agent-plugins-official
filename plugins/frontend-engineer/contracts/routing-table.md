# 职能专家路由表（Routing Table）

> 单一事实源：所有职能专家包的 `${CLAUDE_PLUGIN_ROOT}/contracts/routing-table.md` 由本文件生成。
> 用途：L2 条件编排的路由数据源；L0/L1 供人工参考。改此文件后重跑构建，所有专家包同步。

## 1. 角色清单

| 角色 | 判断域（独占） | 明确不负责 | 上游 | 下游 |
|---|---|---|---|---|
| `product-owner` | 需求真伪、优先级、验收口径、范围界定 | 技术实现、代码质量 | user | senior-engineer |
| `senior-engineer` | 技术取舍、架构裁决、质量红线、疑难攻坚 | 需求真伪、业务数据口径 | product-owner | java-backend-engineer / frontend-engineer / delivery-orchestrator |
| `java-backend-engineer` | Java/Spring 企业级后端业务正确性、事务/并发/兼容 | 全栈前端、架构最终拍板 | senior-engineer | frontend-engineer / delivery-orchestrator |
| `frontend-engineer` | Web 前端实现正确性、组件/状态/交互异常态、浏览器兼容 | 后端事务并发、契约定义、部署上线 | senior-engineer / java-backend-engineer | delivery-orchestrator |
| `delivery-orchestrator` | 端到端交付闭环、集成验收、部署排障 | 深度性能攻坚、需求定义 | senior-engineer / java-backend-engineer / frontend-engineer | user |

## 2. 信号 → 角色路由

| 输入信号 | 命中角色 | 主判据 | 排除条件 |
|---|---|---|---|
| 需求澄清、PRD、用户故事、原型、需求风险、优先级 | `product-owner` | 要定义"做什么/为什么/怎么验收" | 已定方案只要实现 |
| 架构决策、技术选型、方案对比、代码审查、疑难故障、质量红线 | `senior-engineer` | 要裁决"怎么做/够不够好" | 纯业务口径问题 |
| Java/Spring 后端、接口/领域/数据访问、事务并发、企业级业务系统 | `java-backend-engineer` | 单栈深度实现与正确性 | 需要跨栈端到端 |
| 前端页面/组件/交互、Vue/React、状态管理、样式、表单、联调前端侧 | `frontend-engineer` | 单栈前端实现与界面正确性 | 后端事务、契约定义 |
| 从需求到上线的完整交付、前后端集成、部署、排障、多任务派发 | `delivery-orchestrator` | 要"跑通并交付闭环" | 单点深度攻坚 |

## 3. 升级（转交）规则

| 当前角色 | 触发条件 | 转交目标 | 交接物 |
|---|---|---|---|
| 任意 | 需求语义不明 / 验收口径缺失 | `product-owner` | 澄清清单 + 需求骨架 |
| `product-owner` | 需求已定、进入技术实现 | `senior-engineer` | PRD + 验收标准 + 风险登记册 |
| `senior-engineer` | Java 单栈深度实现 | `java-backend-engineer` | 技术方案 + 契约 + 门禁 |
| `senior-engineer` | 前端页面/组件实现 | `frontend-engineer` | 技术方案 + 契约 + 门禁 |
| `java-backend-engineer` | 前端联调与界面侧实现 | `frontend-engineer` | 接口契约 + 复现证据 |
| `senior-engineer` / `java-backend-engineer` / `frontend-engineer` | 进入集成与上线 | `delivery-orchestrator` | 实现产物 + 接口契约 + 验收用例 |
| 任意 | 命中合规 / 资金底线硬约束 | 本岗保留并升级人工确认 | 风险条目 + 不可降级声明 |

## 4. 裁决序（多信号冲突）

1. 合规 / 资金底线（硬约束，不可降级，升级人工）
2. 安全红线
3. 判断域独占性（各岗只裁自己的域，交叉时按上表升级）
4. 主链路功能
5. 附属清单（全部带上）

## 5. 编排器接入点（L2 已落地，L3 并行自治已落地）

L2 条件编排由 `orchestrator` 专家的确定性引擎实现：机器可读规格见同目录 `routing-spec.json`（与本表同源，改任一处须同步并跑 `_verify_orchestrator.py`），可运行引擎为各专家包 `tools/orchestrator.py`（纯标准库，不调 LLM）。

```
init <workspace>                 建 .agent-state/handoff.json
dispatch <workspace> "<任务>"     解析信号 → 查「信号→角色路由」→ 校验信封 → append 入队
claim  <workspace> <role>        目标角色取 to==自己 && status==pending 的队首
list / verify                    审计队列 / 全量状态机校验
```

- 未命中任何信号 → 转 `product-owner` 做需求澄清（signal=fallback），不臆测。
- 多角色命中 → 按「裁决序」取最高优先级，其余进入 `decisions` 备查。
- 合规/资金硬约束 → 硬停转 `user`（status=needs_input，gate=O3），不进业务队列、不可降级。
- 引擎只做确定性调度，不产出业务内容；业务判断仍归五个业务岗。`orchestrator` 是 meta 角色，不在本表第 1 节业务角色清单内，也不作为业务路由目标。

## 6. L3 并行自治（plan 驱动 fan-out / fan-in）

在 L2 之上叠加执行计划：**stage 间串行聚合、stage 内任务并行派发**（stage-linear 模型，不做任意 DAG）。计划契约见 `handoff-protocol.md` 第 6 节。

```
plan     <workspace> <plan.json>    校验计划（O7：角色注册/task 唯一/stage 内可并行）→ 落盘 plan.json + 初始化 plan-state.json
fanout   <workspace> [--stage ID]   原子派发当前 stage 全部任务（O8：全量预检含硬停扫描，任一失败整批不入队；确定性 id 幂等）
claim    <workspace> <role>         各执行端并行领取本岗任务；回写 done 时必须携带所领信封的 planRef
aggregate <workspace> [--stage ID]  聚合当前 stage（O9：全 done 且 artifacts 无冲突才推进；blocked/needs_input 停机；冲突按 escalate-user 转 user）
run      <workspace> [--max-steps]  自治调度循环：fanout → 聚合推进 → 直到停因（blocked/硬停/冲突/完成）
```

- 计划内任务为**显式路由**（计划即上游澄清产物），fanout 不再走信号匹配，但保留硬停关键词扫描（O3 在 L3 依然成立）。
- 并行由多个执行端各自 claim 实现，引擎只推进状态机，不执行任务。
- 前序 stage 的 done 产物自动作为下一 stage 任务的 inputs，跨 stage 数据流由编排器汇聚，无需任务级依赖声明。
