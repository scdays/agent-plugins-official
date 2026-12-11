#!/usr/bin/env python3
"""把仓库内的单文件配置同步到 ~/.claude/。

为什么需要它：Windows 的 junction（目录联接）**只支持目录**，
硬链接**不能跨卷**（~/.claude 在 C:，本仓库在 D:），
因此 `CLAUDE.md` 与 `settings.json` 无法用链接——只能复制。

本脚本以**仓库为源**，单向同步到 ~/.claude/。幂等：内容一致时不写盘。

用法:
    python sync-to-home.py            # 同步
    python sync-to-home.py --check    # 只检查差异，不写入（退出码 1 = 有差异）
"""
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
HOME_CLAUDE = Path.home() / ".claude"

# 需要同步的单文件（目录走 junction，不在此列）
SYNC_FILES = ["CLAUDE.md", "settings.json"]


def main():
    check_only = "--check" in sys.argv
    diffs = []

    for name in SYNC_FILES:
        src = REPO / name
        dst = HOME_CLAUDE / name
        if not src.exists():
            print(f"[跳过] 仓库中无 {name}")
            continue
        if not dst.exists():
            diffs.append((name, "目标不存在"))
            continue
        if src.read_bytes() == dst.read_bytes():
            print(f"  ✓ {name:16s} 已一致")
            continue
        diffs.append((name, "内容不同"))

    if not diffs:
        print("\n全部一致，无需同步。")
        return 0

    for name, why in diffs:
        print(f"  ✗ {name:16s} {why}")

    if check_only:
        print(f"\n[检查模式] 发现 {len(diffs)} 处差异，未写入。")
        return 1

    for name, _ in diffs:
        src = REPO / name
        dst = HOME_CLAUDE / name
        # 备份旧文件再覆盖，便于回退
        bak = dst.with_suffix(dst.suffix + ".bak")
        if dst.exists():
            shutil.copy2(dst, bak)
        shutil.copy2(src, dst)
        print(f"  已同步 {name}（旧版存为 {bak.name}）")

    print(f"\n同步完成：{len(diffs)} 个文件。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
