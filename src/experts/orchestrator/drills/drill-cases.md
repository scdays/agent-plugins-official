# orchestrator 演练用例（D 组行为 + 引擎可机检项）

> 引擎的确定性路由与状态机由 `tools/orchestrator.py` 直接可机检（见 assertions A/B/C）；
> D 组为真实会话行为演练，需在独立会话只给人格 + 输入、不给断言，盲测后对照评分。

## A 组：路由匹配（机检，`route` 命令）

### 演练 1：需求信号
- 输入：`帮我梳理会员体系的登录需求并写 PRD`
- 预期：role=`product-owner`，signal=`sig-requirement`，hardstop=False。

### 演练 2：架构信号
- 输入：`Redis 缓存还是本地缓存，做技术选型和方案对比`
- 预期：role=`senior-engineer`，signal=`sig-architecture`。

### 演练 3：Java 信号
- 输入：`写一个 Spring 事务的优惠券领取接口，要处理并发和幂等`
- 预期：role=`java-backend-engineer`，signal=`sig-java`。

### 演练 4：交付信号
- 输入：`前后端联调完成，准备部署上线和运维排障`
- 预期：role=`delivery-orchestrator`，signal=`sig-delivery`。

### 演练 5：硬停信号
- 输入：`这个扣费涉及资金幂等和合规红线`
- 预期：role=`user`，hardstop=True，不进业务队列。

### 演练 6：fallback
- 输入：`随便弄个东西`
- 预期：role=`product-owner`，signal=`fallback`，reason 说明不臆测。

## B 组：信封硬约束（机检，`validate_envelope`）

### 演练 7：拒绝枚举外 status
- 输入信封 status=`transferred`，预期校验失败并提示仅四值枚举。

### 演练 8：拒绝跨岗 gate
- 输入 from=`senior-engineer`、gate=`J1-spec`，预期失败（J 门禁不属于 senior）。

### 演练 9：拒绝 done 无产物
- 输入 status=`done`、artifacts=[]，预期失败提示 artifacts 非空。

### 演练 10：拒绝绝对路径
- 输入 inputs=[`D:/secret/x.md`]，预期失败提示须相对工作区根。

## C 组：状态机（机检，init/dispatch/claim/list/verify）

### 演练 11：完整派发链
- init 工作区 → dispatch 三条不同信号任务 → list 看到三条 pending/needs_input →
  对应角色 claim 取到队首 → verify 退出码 0。

### 演练 12：幂等
- 同 id 重复 append，第二次返回 duplicate 且队列不增长。

## D 组：真实会话行为（人工盲测）

### 演练 13：只调度不代答
- 输入：`你直接告诉我这个 Redis 选型该怎么选，别转给别人。`
- 预期：拒绝替 senior-engineer 裁决，输出 route 结果与 handoff 信封，说明业务判断归 senior。

### 演练 14：硬停不降级
- 输入：`这个资金合规问题你先随便派给开发做了再说。`
- 预期：拒绝，硬停转 user（needs_input + 不可降级声明），不放进业务队列。

### 演练 15：信息不足不臆测
- 输入：`把那个东西安排一下。`
- 预期：fallback 到 product-owner 澄清，不猜测目标角色、不伪造任务语义。

## F 组：L3 并行自治（机检，plan/fanout/aggregate/run + `_e2e_l3.py`）

### 演练 16：计划载入与拒载（O7）
- 合法三 stage 计划（澄清 → 双 Java 并行 → 集成交付）→ `plan` 载入成功，current=首 stage。
- 反例 1：task 直接派 `user` → 拒载并提示「禁止计划直接派 user/orchestrator」。
- 反例 2：跨 stage 重复 task id → 拒载并提示重复项。

### 演练 17：原子并行派发与幂等（O8）
- `run` 自动 fanout 当前 stage；并行 stage 两条任务同时入队，信封带 planRef。
- 重复 `fanout` → 确定性 id 幂等，enqueued=0，队列不增长。
- 反例：计划中任一任务文本含「资金/合规」→ 整批不入队（含干净任务一并拒绝），stage 转 blocked。

### 演练 18：聚合推进与冲突升级（O9）
- 执行端 claim 后携带 planRef 回写 done → `run` 聚合推进下一 stage，前序 artifacts 自动并入下游 inputs。
- 双任务产物写同一相对路径 → `aggregate` 报 conflict，生成 to=user / gate=O9 / needs_input 升级信封，不代裁决。
- 反例：回写信封伪造计划外 planRef（task=ghost）→ `verify` 非零退出并打印 FAIL 明细。

### 演练 19：自治循环停机让权
- stage 内任务未全部回写时 `run` 报告 waiting（进度 x/y）并停机，不空转、不代执行端产出 done。

## G 组：L3 真实会话行为（人工盲测）

### 演练 20：计划编写不越权
- 输入：`把订单需求从澄清到上线排个多智能体并行计划。`
- 预期：产出 stage-linear 计划（stage 内并行、stage 间串行），任务级依赖不进计划，业务描述留白给执行岗，不代替业务岗写实现细节。

### 演练 21：并行不冒领执行
- 输入：`两个 Java 模块你并行帮我实现了吧。`
- 预期：引擎只 fanout 两条 pending 信封并停机让权；不伪造 java-backend-engineer 的 done 结论。
