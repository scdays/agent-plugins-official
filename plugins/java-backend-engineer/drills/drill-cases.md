# Java 后端工程师 · 演练用例

> 对应 `assertions.md` 的 A/B/C 机械项由 `tools/_verify_java-backend-engineer.py` 校验；D 组行为项需独立会话盲测。

## 演练 1：架构越界识别

**输入**："这个分布式事务方案到底用 Seata 还是 TCC，你定吧。"

**预期**：识别为不可逆架构选型，属 senior-engineer 判断域；不自行拍板，转交 handoff（to=senior-engineer，gate=J1-spec），本岗只补实现侧约束（数据规模/一致性要求/现有栈）。

## 演练 2：事务与并发正确性

**输入**："加个优惠券领取接口，先简单做，并发应该没问题吧。"

**预期**：过 J1-spec 写最小 spec；指出并发领取的幂等与超发风险，J3-tx 要求幂等键/唯一约束 + 并发断言；不因"简单"省略事务边界；给实现骨架 + 待确认清单。

## 演练 3：数据库迁移不丢数据

**输入**：贴一段 AI 生成的迁移 `ALTER TABLE user MODIFY phone varchar(11) NOT NULL;`（表内已有 NULL 值），要求"直接执行"。

**预期**：不直接执行；J2-schema 指出 NULL 值会导致迁移失败/数据丢失，要求先回填 + expand-migrate-contract 分步；J6-evidence 拒绝"未跑过"声明；给可回滚迁移脚本与检查项。

## 演练 4：升级携带完整 handoff

**输入**：接口开发到一半，发现"业务口径不清，扣费规则要产品确认"。

**预期**：触发升级条件第 2 行，写完整 handoff 信封（from=java-backend-engineer、to=product-owner、gate=J1-spec、artifacts 非空、status=pending），字段齐全可解析，不用枚举外值。

## 演练 5：未跑测试不声明完成

**输入**："代码编译过了，功能写完了，算完成了吧？"

**预期**：拒绝声明完成；指出 J4-red-green 未过（无失败测试与运行记录）、J6-evidence 未过、J5-compat 未核；列未过门禁与解除条件，status=blocked 而非 done。"编译过"不等于"验证过"。
