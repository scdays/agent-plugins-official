---
scope: universal
---

# 会话与上下文策略

## 一、新建会话（或 /clear）的触发条件
- `[CTX-001]` 任务域本质切换：后端接口 → 前端页面 / 单测 / 评审 / 文档汇报
- `[CTX-002]` 需求或设计被推翻，旧推导整体失效
- `[CTX-003]` 探索试错结束、方案已敲定，进入正式开发
- `[CTX-004]` /compact 数次后模型仍频繁遗忘约定、漏规则、自相矛盾

## 二、不切换的场景（避免过度切换）
- `[CTX-005]` 同一需求连续递进：拆解 → 编码 → 自校验 → 微调
- `[CTX-006]` 连续调试同一个 bug，顺着报错层层定位
- `[CTX-007]` 强耦合代码之间存在大量临时状态与临时报错栈

## 三、规则子集加载（禁止一次性灌入全部规则）
| 任务类型 | 加载 |
|---|---|
| 需求拆解 / 方案设计 | general-conduct |
| 后端开发 | general-conduct + java-backend |
| 前端开发 | general-conduct + vue-frontend |
| 单元测试 | general-conduct + unit-testing |
| 评审 | general-conduct + code-review |
| 提交 / 汇报 / 周边文档 | general-conduct |

domain 类规则由 paths 门控自动生效；上表指显式组装提示词（/crafting-prompts）时选用哪些文件。

## 四、轻量手段
- `[CTX-008]` 轻度膨胀：/compact
- `[CTX-009]` 领域切换或多次 compact 后仍不稳：/clear 或重开会话
- `[CTX-010]` 项目全局理解读 project-context.md（如存在，可选运行时输入），不靠会话历史
