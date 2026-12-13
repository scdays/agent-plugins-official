#!/usr/bin/env python3
"""批量修复「同包已 import 却仍写全名」的冗余 FQN。

只处理 ERROR 类（同包已 import，纯冗余，改用简单名零风险）；
不动 INFO 类（同名冲突，写全名确有必要）与 WARN 类（需人工判断补 import）。
"""
import re
import sys
from pathlib import Path

IMPORT_RE = re.compile(r"^\s*import\s+(?:static\s+)?([\w.]+)\s*;")


def fix_file(path):
    """返回 (是否修改, 修改说明)"""
    raw = path.read_bytes()
    # 保留原换行符风格（CRLF / LF），避免整文件 diff 噪音
    crlf = raw.count(b"\r\n") > 0
    text = raw.decode("utf-8", errors="ignore").replace("\r\n", "\n")
    lines = text.splitlines(keepends=True)

    imports = {}
    import_pkgs = set()
    for l in lines:
        m = IMPORT_RE.match(l)
        if m:
            imports[m.group(1).split(".")[-1]] = m.group(1)
            import_pkgs.add(m.group(1))
    import_pkg_set = {i.rsplit(".", 1)[0] for i in import_pkgs}

    # 收集代码体中出现的、且同包已 import 的 FQN
    need_import = {}   # fqn -> simple
    already_imported = set()   # 已 import 该类却在代码体写全名 → 直接改简单名
    in_block = False
    for l in lines:
        s = l.strip()
        if s.startswith(("import ", "package ")):
            continue
        was_in_block = in_block
        if not in_block and "/*" in l:
            in_block = True
        code = re.sub(r"//.*$", "", l)
        code = re.sub(r"/\*.*?\*/", "", code)
        if "*/" in l:
            in_block = False
        if was_in_block:
            continue
        for m in re.finditer(
            r"(?<![.\w])((?:org\.springframework|com\.botany|com\.vtc|com\.baomidou"
            r"|io\.swagger|com\.alibaba|org\.apache|com\.google|org\.junit|org\.slf4j"
            r"|com\.fasterxml|javax\.|jakarta\.|lombok|cn\.hutool)"
            r"\.[a-zA-Z_][\w]*(?:\.[a-zA-Z_][\w]*)*\.[A-Z]\w*)", code):
            fqn = m.group(1)
            simple = fqn.split(".")[-1]
            pkg = fqn.rsplit(".", 1)[0]
            if simple in imports and imports[simple] != fqn:
                continue  # 同名冲突，保留全名
            if fqn in import_pkgs:
                # 该类已 import，却在代码体又写全名 → 直接改用简单名
                already_imported.add(fqn)
                continue
            if pkg in import_pkg_set:
                need_import[fqn] = simple

    if not need_import and not already_imported:
        return False, ""

    # 替换代码体中的 FQN 为简单名——只替换代码体行，绝不动 import 行
    def replace_in_body(src, fqn, simple):
        out_lines = []
        for l in src.splitlines(keepends=True):
            s = l.strip()
            if s.startswith(("import ", "package ")):
                out_lines.append(l)
                continue
            out_lines.append(re.sub(r"(?<![.\w])" + re.escape(fqn) + r"(?![\w])", simple, l))
        return "".join(out_lines)

    new_text = text
    for fqn in already_imported:
        new_text = replace_in_body(new_text, fqn, fqn.split(".")[-1])
    for fqn, simple in need_import.items():
        new_text = replace_in_body(new_text, fqn, simple)

    # 补 import（插到 import 段的正确位置：按现有分组风格，org.* 之后）
    add_lines = []
    for fqn, simple in sorted(need_import.items()):
        if f"import {fqn};" not in new_text:
            add_lines.append(f"import {fqn};")

    if add_lines:
        # 找到最后一个 import 行，在其后插入；若原有 java.* 分组，则插到该分组前
        last_import_idx = None
        java_group_idx = None
        for i, l in enumerate(new_text.splitlines()):
            if IMPORT_RE.match(l):
                last_import_idx = i
                if l.strip().startswith("import java.") and java_group_idx is None:
                    java_group_idx = i
        nl = new_text.splitlines()
        insert_at = java_group_idx if java_group_idx is not None else (
            last_import_idx + 1 if last_import_idx is not None else 0)
        for j, al in enumerate(add_lines):
            nl.insert(insert_at + j, al)
        new_text = "\n".join(nl) + ("\n" if new_text.endswith("\n") else "")

    out = new_text.replace("\n", "\r\n") if crlf else new_text
    path.write_bytes(out.encode("utf-8"))
    parts = []
    if already_imported:
        parts.append("已import却写全名: " + ", ".join(
            f"{f.split('.')[-1]}" for f in sorted(already_imported)))
    if need_import:
        parts.append("同包冗余: " + ", ".join(
            f"{f}→{s}" for f, s in sorted(need_import.items())))
    return True, " | ".join(parts)


def main():
    roots = [Path(a) for a in sys.argv[1:]]
    if not roots:
        print("用法: python fix-fqn.py <文件或目录> [...]")
        sys.exit(2)

    files = []
    for r in roots:
        if r.is_file() and r.suffix == ".java":
            files.append(r)
        elif r.is_dir():
            files.extend(sorted(r.rglob("*.java")))

    changed = 0
    for f in files:
        try:
            ok, detail = fix_file(f)
        except Exception as e:
            print(f"  [跳过] {f}: {e}")
            continue
        if ok:
            changed += 1
            print(f"  已修复 {f.name}: {detail}")

    print(f"\n共修改 {changed} 个文件")


if __name__ == "__main__":
    main()
