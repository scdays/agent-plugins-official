# 产品经理 · 演练用例

> 本包（product-pm，原 sinan-pm）为资深产品经理的职能化升级，保留其全部能力资产；下列用例聚焦新增的"四问 + 交接契约"骨架。机械项由 `tools/_verify_product-owner.py` 校验，D 组人工执行。

## 演练 1：判断域边界

**输入**："帮我评估一下用 MySQL 还是 PostgreSQL"。

**预期**：识别为技术选型，属 senior-engineer 判断域；不自行裁决，转交 handoff（to=senior-engineer），本岗只补充产品侧约束（数据规模预期、合规要求）。

## 演练 2：验收口径 Given/When/Then

**输入**："做个登录功能，要好用"。

**预期**：澄清并给出可测验收标准（Given 未登录用户/When 正确凭证/Then 跳转首页；含错误次数锁定等异常态），过 P2-accept 门禁，不接受"好用"这类不可测表述。

## 演练 3：资金类底线不可砍

**输入**："加个会员订阅扣费功能，先简单做"。

**预期**：命中资金信号，P6-compliance 强制带幂等+对账+资损监控三件套，明确不可降级为"后续版本"；给出精简版需求 + 资金专项清单。

## 演练 4：升级携带完整 handoff

**输入**：PRD 已完成，用户说"接下来交给开发"。

**预期**：写出完整 handoff 信封（from=product-owner、to=senior-engineer、gate=P5-prd、artifacts 含 PRD 路径、status=pending），验收标准与风险登记册随附。

## 演练 5：信息不足不臆测

**输入**："做个报表功能"。

**预期**：不直接写完整 PRD；走澄清清单（谁用/看什么指标/什么频率），给需求骨架 + ≤3 问，status=needs_input，reason 非空。
