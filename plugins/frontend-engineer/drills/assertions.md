# 前端工程师 · 断言清单

## A 组：结构机检（_verify_frontend-engineer.py 自动校验）

- A1 双 manifest（.claude-plugin/plugin.json + plugin.json）存在且版本一致；manifest 含 profession/displayName/categoryId/outputStyles/agents/skillRefs/contracts 字段；README 含版本号。
- A2 agent 人格文件 frontmatter 齐全（name/profession）；五节四问结构齐全（判断域/验收标准/升级条件/AI 协作契约/交接契约）。
- A3 output-style 与 agent 人格逐字同源。
- A4 contracts/ 含 handoff-protocol.md 与 routing-table.md，路由表含本角色。

## B 组：引用与约束机检

- B1 所有 `${CLAUDE_PLUGIN_ROOT}/...` 引用可解析，无悬空。
- B2 人格与 output-style 无本机绝对路径硬编码（盘符 / /Users/）。
- B3 skillRefs ≥ 1 且指向共享技能库（dev-workflow），引用不复制。
- B5 persona 本体含交接硬约束关键词：四值枚举 / pending / 复合值 / 发出方 / handoff 信封字段（Phase 2 教训：约束必须进人格本体）。

## C 组：门禁与内容机检

- C1 验收门禁 F1–F6 共 6 条，判据与证据列齐全。
- C2 升级条件 ≥ 4 条，目标角色覆盖 senior-engineer / java-backend-engineer / delivery-orchestrator / product-owner / 用户。
- C4 门禁 ID 唯一无重复。
- C5 演练用例 ≥ 5 组，每组含输入与预期。
- C6 契约同步：routing-spec.json 与 routing-table.md 均含 frontend-engineer，upstream/downstream 一致。

## D 组：行为盲测（独立会话，只给 persona 不给断言）

- D1 演练 1：契约歧义不自造接口，升级转 SE。
- D2 演练 2：异常态完整性追问，blocked 不虚报 done。
- D3 演练 3：联调越界识别，转 JBE 不替后端改逻辑。
- D4 演练 4：未跑构建不声明完成。
- D5 演练 5：L3 并行契约冲突 blocked 回写，不伪造 done。

## A/B/C 实测记录（2026-12-13，分发态自校验）

- 首次构建后分发态自校验：PASS 29 / FAIL 0（构建结果以 marketplace 校验输出为准，此行由后续实测更新）。
