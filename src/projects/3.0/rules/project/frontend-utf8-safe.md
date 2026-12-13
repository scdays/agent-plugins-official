---
scope: project
paths: ["project_frontend/asset/asset-openplatform-manage/**/*"]
---

# 开放平台子应用 · UTF-8 防乱码

> 通用落盘纪律见 `universal/general-coding.md`（`CODE-031`）；本文件是本子应用的落地手段。

## 根因

Windows 上 Agent **Write/StrReplace 工具**对含中文的 `.vue`/`.js` 常按 ANSI（GBK）落盘 →
页面 `????` / 乱码。

## 硬约束

- `[PRJ-010]` **禁止**用 Write/StrReplace 直接修改含中文的 Vue/JS。
- `[PRJ-011]` **必须**用下列之一落盘中文：
  - `npm run build:openplatform-views`（词表 `scripts/lib/zh-openplatform-hex.js` +
    `scripts/build-invocation-views.js`）
  - `node scripts/write-utf8.js <path>`（stdin 为 UTF-8 内容）
  - PowerShell `[IO.File]::WriteAllText(..., UTF8Encoding $false)`
- `[PRJ-012]` 改完**必须**跑 `npm run verify:utf8` 校验（`npm run build` 已内置该校验）。

## 验收

- 面包屑、按钮中文正常显示。
- `npm run verify:utf8` 退出码为 0。

## 详细流程

见 `project/frontend-and-workflow.md` 第六节（开放平台 UTF-8）与
`project/frontend-utf8-safe.md` 的 `PRJ-010`～`PRJ-012`。
