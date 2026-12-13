---
name: preparing-releases
description: 发布前检查单与发布单生成工具。当用户说 /preparing-releases、"发版"、"要发布了"、"出包部署"、"准备上线"、"做个发布单"、"怎么回滚"时使用。产出：核对结果 + 发布单（含回滚方案），确认后才允许执行部署动作。
---

# /preparing-releases 发布检查单

规则依据：${CLAUDE_PLUGIN_ROOT}/rules/workflow/release-deployment.md（发布纪律）、${CLAUDE_PLUGIN_ROOT}/rules/universal/general-conduct.md（完成判定）、${CLAUDE_PLUGIN_ROOT}/rules/workflow/unit-testing.md（测试口径）。

## 步骤
1. 圈定变更范围：本次发布的模块、分支、commit 区间（git log 核对，不凭记忆）。
2. 核对测试结论：全绿才发；有失败逐条列出并区分预存红灯与新增失败；新增失败未清零 → 终止，如实报告。
3. 核对配置与密钥：列出改动涉及的配置项；发布单中密钥只写名称不写值。
4. 生成发布单（骨架按 `${CLAUDE_PLUGIN_ROOT}/assets/doc-spec-quickref.md#B.10`）：变更范围 / 环境与顺序 / 部署步骤（含配置变更）/ 观测指标与阈值 / 验证步骤（过门标准）/ 回滚方案 / 已知风险。
5. 回滚方案必须具体可执行：触发条件（什么现象算失败）、回滚步骤、数据兼容性说明；写不出来 → 终止并报告缺什么。
6. 输出【核对结果】+【发布单】，等用户确认；未确认前不执行任何部署动作。

## 禁止事项
- 无发布单直接部署。
- 发布单里出现明文密钥、凭据、token。
- 把"大概率没问题"当验证结论；验证步骤必须可执行、可观察。
