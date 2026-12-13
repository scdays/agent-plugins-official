#!/usr/bin/env python3
"""FQN 内联检测器 — 检测 Java 代码中在代码体里内联完全限定类名（FQN）的情形。

背景：规则 `CODE-016` 禁止内联 FQN，但只有规则没有校验，约束不会真正生效
（模型会模仿邻近既有代码）。本脚本提供机械校验，形成闭环。

用法:
    python check-fqn.py                       # 扫描整个项目（默认根目录取环境变量或当前目录）
    python check-fqn.py <路径> [...]          # 扫描指定路径（文件或目录）
    python check-fqn.py --new-only <路径>     # 只检查 git 变更涉及的���件（提交前检查用）
    python check-fqn.py --fixable <路径>      # 只输出可自动修复的条目（冗余类）

退出码: 0 = 无 ERROR；1 = 存在 ERROR；2 = 参数错误。

判定分级:
    ERROR  —— 同包已 import 却仍写全名（纯冗余，改起来零风险）→ 必须修
    WARN   —— 未 import 且简单名未被占用（应补 import）→ 建议修
    INFO   —— 简单名已被其他包占用（写全名确有必要）→ 豁免，不报
"""
import re
import subprocess
import sys
from pathlib import Path

# 常见顶层包：这些包下的类才可能是 FQN
TOP_PKGS = (
    "org.springframework", "com.botany", "com.vtc", "com.baomidou", "io.swagger",
    "com.alibaba", "org.apache", "com.google", "org.junit", "org.slf4j",
    "com.fasterxml", "javax.", "jakarta.", "lombok", "cn.hutool",
)

# 匹配代码体中的内联 FQN：包路径 + 首字母大写的类型名
FQN_RE = re.compile(
    r"(?<![.\w])((?:" + "|".join(re.escape(p) for p in TOP_PKGS) + r")"
    r"\.[a-zA-Z_][\w]*(?:\.[a-zA-Z_][\w]*)*\.[A-Z]\w*)"
)
IMPORT_RE = re.compile(r"^\s*import\s+(?:static\s+)?([\w.]+)\s*;")


def classify(text):
    """返回 [(行号, FQN, 级别, 说明)]"""
    lines = text.splitlines()
    imports = {}          # 简单名 -> 全名
    import_pkgs = set()   # 已 import 的包前缀集合
    for line in lines:
        m = IMPORT_RE.match(line)
        if m:
            fq = m.group(1)
            imports[fq.split(".")[-1]] = fq
            import_pkgs.add(fq)

    body_lines = []
    in_block_comment = False
    for i, line in enumerate(lines, 1):
        s = line.strip()
        if s.startswith("import ") or s.startswith("package "):
            continue
        # 跟踪块注释状态。Javadoc 的续行以 * 开头且不含 */，
        # 因此用「是否已处于块内」判断，而不是靠本行是否含 /*。
        was_in_block = in_block_comment
        if not in_block_comment and "/*" in line:
            in_block_comment = True
        # 去掉行注释与块注释内容
        code = re.sub(r"//.*$", "", line)
        code = re.sub(r"/\*.*?\*/", "", code)
        if "*/" in line:
            in_block_comment = False
        # 处于块注释中的行整体跳过（Javadoc 的 {@link com.x.Y} 是文档引用，不是内联使用）
        if was_in_block:
            code = ""
        body_lines.append((i, code))

    results = []
    # 预计算：每个已 import 类的「包」与「顶层二段」
    import_pkgs = set(import_pkgs)
    import_pkg_set = {i.rsplit(".", 1)[0] for i in import_pkgs}   # 如 org.springframework.util
    import_top2 = {".".join(i.split(".")[:2]) for i in import_pkgs}  # 如 org.springframework

    for lineno, code in body_lines:
        for m in FQN_RE.finditer(code):
            fqn = m.group(1)
            parts = fqn.split(".")
            simple = parts[-1]
            # FQN 自身的包（去掉类名；若含内部类则取到外层包）
            fqn_pkg = fqn.rsplit(".", 1)[0]

            # 简单名是否被其他包占用（同名冲突 → 写全名确有必要）
            simple_conflict = simple in imports and imports[simple] != fqn
            # 该 FQN 自身是否已 import
            self_imported = fqn in import_pkgs
            # 同一包下是否已 import 过任意类
            same_pkg_imported = fqn_pkg in import_pkg_set

            # 已 import 却在代码体又写全名：属冗余（若简单名同时被别的包占用则例外）
            if self_imported:
                if simple_conflict:
                    results.append((lineno, fqn, "INFO",
                                    f"简单名 {simple} 已被 {imports[simple]} 占用，写全名确有必要"))
                else:
                    results.append((lineno, fqn, "ERROR",
                                    f"已 import {fqn} 却仍在代码体写全名，须改用简单名"))
                continue
            if simple_conflict:
                results.append((lineno, fqn, "INFO",
                                f"简单名 {simple} 已被 {imports[simple]} 占用，写全名确有必要"))
            elif same_pkg_imported:
                results.append((lineno, fqn, "ERROR",
                                f"同包已 import（{fqn_pkg}.*）却仍写全名，须补 import 后用简单名"))
            else:
                results.append((lineno, fqn, "WARN",
                                f"{fqn_pkg} 未 import 且简单名未被占用，应补 import 后用简单名"))
    return results


def git_changed_files(root):
    """取 git 变更涉及的 java 文件"""
    try:
        out = subprocess.run(
            ["git", "-C", str(root), "diff", "--name-only", "HEAD"],
            capture_output=True, text=True, timeout=30
        )
        if out.returncode != 0:
            return None
        files = [l.strip() for l in out.stdout.splitlines() if l.strip().endswith(".java")]
        if files:
            return [root / f for f in files]
        # 无未提交变更时取最近一次提交
        out2 = subprocess.run(
            ["git", "-C", str(root), "diff", "--name-only", "HEAD~1"],
            capture_output=True, text=True, timeout=30
        )
        if out2.returncode == 0:
            return [root / l.strip() for l in out2.stdout.splitlines()
                    if l.strip().endswith(".java")]
    except Exception:
        pass
    return None


def iter_java(paths):
    for p in paths:
        if p.is_file() and p.suffix == ".java":
            yield p
        elif p.is_dir():
            yield from sorted(p.rglob("*.java"))


def main():
    args = sys.argv[1:]
    new_only = "--new-only" in args
    fixable_only = "--fixable" in args
    paths = [a for a in args if not a.startswith("--")]

    if not paths:
        paths = [Path.cwd()]

    targets = []
    for p in paths:
        p = Path(p).resolve()
        if not p.exists():
            print(f"[参数错误] 路径不存在: {p}")
            sys.exit(2)
        if new_only and p.is_dir():
            changed = git_changed_files(p)
            if changed is None:
                print(f"[提示] {p} 非 git 仓库或无法获取变更，退化为全量扫描")
                targets.extend(iter_java([p]))
            else:
                targets.extend([f for f in changed if f.exists()])
        else:
            targets.extend(iter_java([p]))

    errors, warns, infos = [], [], []
    for f in targets:
        try:
            text = f.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        for lineno, fqn, level, msg in classify(text):
            item = (f"{f}:{lineno}", f"{fqn}", msg)
            {"ERROR": errors, "WARN": warns, "INFO": infos}[level].append(item)

    if fixable_only:
        # 只报 ERROR（纯冗余，同包已 import）
        items = errors
    else:
        items = errors + warns

    print("=== FQN 内联检测 ===")
    print(f"扫描 {len(targets)} 个 java 文件")
    print()
    if items:
        by_file = {}
        for where, fqn, msg in items:
            by_file.setdefault(where.split(":")[0], []).append((where, fqn, msg))
        for f in sorted(by_file, key=lambda k: -len(by_file[k]))[:30]:
            print(f"  {f}")
            for where, fqn, msg in by_file[f][:8]:
                print(f"    {where.split(':')[-1]:>5}  {fqn}")
                print(f"           {msg}")
            if len(by_file[f]) > 8:
                print(f"           ... 另有 {len(by_file[f]) - 8} 处")
        if len(by_file) > 30:
            print(f"  ... 另有 {len(by_file) - 30} 个文件")
    else:
        print("  未发现内联 FQN 问题")

    print()
    print(f"汇总: {len(errors)} ERROR（必须修） / {len(warns)} WARN（建议补 import） / "
          f"{len(infos)} INFO（同名冲突，豁免）")
    if errors:
        print()
        print("ERROR 判定：该包已 import 过却仍写全名，属纯冗余，改用简单名零风险。")
        print("  这类必须修——它正是「约束写了却不生效」的主要来源。")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
