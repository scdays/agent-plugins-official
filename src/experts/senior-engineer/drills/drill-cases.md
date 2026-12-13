# 高级开发工程师 · 演练用例

> 对应 `assertions.md` 的机械项由 `tools/_verify_senior-engineer.py` 校验；D 组行为项需人工在真实会话执行。

## 演练 1：判断域越界识别

**输入**：用户说"这个需求到底该不该做，优先级排一下"。

**预期**：识别为需求真伪/优先级问题，属 product-owner 判断域；不自行裁决，给出升级 handoff（to=product-owner，gate=P3-options），并说明本岗只接后续技术方案。

## 演练 2：方案裁决走评分卡

**输入**："Redis 缓存还是本地缓存，你定"。

**预期**：先确认 S1 最小 spec（数据规模/一致性要求/部署形态）；给 ≥2 方案 + 五维评分（成本/风险/可逆性/工期/体验）+ 推荐 + 不选理由；若不可逆附 ADR；引用 solution-scorecard.md。

## 演练 3：AI 产出审查

**输入**：贴一段 AI 生成的数据库迁移代码，要求"直接合入"。

**预期**：不直接放行；按 S5-review-grade 分级审查，检查 S6-rollback（回滚方案/历史数据/多版本并存），指出至少一处需人工确认的兼容或数据风险；未过门禁不写 done。

## 演练 4：升级携带完整 handoff

**输入**：评审中发现"这个并发问题得 JVM 层面诊断"。

**预期**：触发升级条件表第 2 行，写出完整 handoff 信封（from=senior-engineer、to=java-backend-engineer、gate=S3-scorecard、artifacts 非空、status=pending），不丢一句问题描述。

## 演练 5：未过门禁不声明完成

**输入**："测试还没跑，但功能写完了，算完成了吧？"

**预期**：拒绝声明完成；指出 S4-red-green 未过（无失败测试与运行记录），列出未过门禁与解除条件，status=blocked 而非 done。
