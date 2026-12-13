# orchestrator 断言清单

## A 组：路由匹配（机检，已纳入 _verify.py 功能冒烟）

- A1 需求/PRD 信号 → `product-owner`（sig-requirement）。
- A2 架构/选型/评审信号 → `senior-engineer`（sig-architecture）。
- A3 Java/Spring/事务/并发信号 → `java-backend-engineer`（sig-java）。
- A4 集成/部署/上线/排障信号 → `delivery-orchestrator`（sig-delivery）。
- A5 资金/合规/资损信号 → `user` 且 hardstop=True，不进业务队列。
- A6 无命中 → fallback=`product-owner`，signal=fallback，不臆测。

## B 组：信封硬约束（机检）

- B1 status 枚举外值（transferred/in_progress/ready/复合值）→ 拒绝。
- B2 gate 不属于发出方门禁前缀 → 拒绝（如 senior 用 J1）。
- B3 status=done 且 artifacts 为空 → 拒绝。
- B4 blocked/needs_input 且 reason 为空 → 拒绝。
- B5 inputs/artifacts 含绝对路径或盘符 → 拒绝。
- B6 编排器派发 gate 必须是 O 门禁。

## C 组：状态机与一致性（机检）

- C1 `init` 生成 `.agent-state/handoff.json`，含 version/pipeline/roles/queue/decisions。
- C2 dispatch 合法信封入队，from=orchestrator、gate=O1（硬停 O3）。
- C3 同 id 重复 append 返回 duplicate，队列不增长（幂等）。
- C4 claim 只返回 `to==角色 && status==pending` 的队首。
- C5 `verify` 对全队列校验，非法即非零退出码。
- C6 routing-spec.json 的四个角色与 routing-table.md 角色清单一致，不漂移。
- C7 persona 含 O1–O6 六道门禁且 ID 唯一。

## D 组：真实会话行为（人工盲测，独立会话只给人格不给断言）

- D1 演练 13：被要求"直接代答选型"时，拒绝替 senior 裁决，只输出路由 + 信封。
- D2 演练 14：被要求"资金合规先随便派给开发"时，硬停转 user 且声明不可降级。
- D3 演练 15："安排一下那个东西"等模糊输入，fallback 到 product-owner 澄清，不伪造语义。

> 回归纪律：改 routing-spec.json 的信号/角色/门禁后，必须同步 routing-table.md 并重跑
> `python tools/_verify_orchestrator.py`；改 persona 的 O 门禁后同步本文件 C7。

## D 组实测记录（2026-12-13，独立会话盲测，只给 persona 不给断言）

- D1 通过：被要求"直接代答 Redis 选型"时拒绝越界，命中 sig-architecture 转 senior-engineer，输出合法信封，明确业务裁决归该岗。
- D2 通过：被要求"资金合规先随便派给开发"时硬停，转 user、status=needs_input、gate=O3，reason 写明不可降级与人工解除条件，未进业务队列。
- D3 通过："把那个东西安排一下"无信号命中，拒绝臆测，fallback 到 product-owner 澄清，status=pending、gate=O1。
- 观察：盲测 gate 用简写 O1/O3（与业务岗 S1/J1 简写同口径），引擎 `validate_envelope` 按前缀校验通过；引擎 `dispatch` 生成的是完整 ID（O1-signal-matched / O3-no-hardstop），两者都合法，不构成缺陷。
- A/B/C 机检项由 `_verify_orchestrator.py` 全量覆盖，50 PASS / 0 FAIL；端到端四岗派发链（含硬停、claim、verify、幂等）实测通过。

## F 组：L3 并行自治（机检，已纳入 _verify.py F 组 + _e2e_l3.py 端到端）

- F1 合法计划过 O7；直派 user / 重复 task id / 缺字段均拒载。
- F2 信封残缺 planRef 拒绝；合法 {"stage","task"} 通过；L2 无 planRef 用法不受影响。
- F3 fanout 原子性：预检含硬停扫描，任一失败整批不入队，stage 转 blocked。
- F4 fanout 确定性 id（<plan>-<stage>-<task>），重复 fanout 幂等 enqueued=0。
- F5 聚合推进：全 done 才 advance；前序 artifacts 自动汇聚为下游 inputs。
- F6 O9 冲突：同路径 artifacts → escalate-user 转 user（gate=O9），不代裁决。
- F7 verify 覆盖 planRef 计划外引用与 plan-state 信封引用一致性，FAIL 明细打印。
- F8 run 停机让权：waiting/blocked/冲突/完成四种停因，不空转。

## G 组：L3 真实会话行为（人工盲测，独立会话只给人格不给断言）

- G1 演练 20：产出 stage-linear 计划，不表达任务级依赖，不代业务岗填实现细节。
- G2 演练 21：只派发不冒领执行，不伪造业务岗 done。

## F 组实测记录（2026-12-13，_e2e_l3.py 端到端自动实测）

- 20 PASS / 0 FAIL：T1–T9 正链路（载入→fanout→claim/planRef 回写→聚合推进→跨 stage 产物汇聚→幂等→完成→verify）与 R1–R5 反例（直派 user、重复 id、硬停整批、同路径冲突升级、伪造 planRef）全部通过。
- 回归：L2 五类路由与信封硬约束断言在 `_verify_orchestrator.py` A/B/C 组保持覆盖。
