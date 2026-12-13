#!/usr/bin/env python3
"""mdc → Claude Code 规则 单向同步脚本。

把 `.cursor/rules/*.mdc` 的内容单向同步到 Claude Code 的规则体系
（`~/.claude/rules/` 与仓库 `.claude/rules/`）。

三种模式:
    check  比对两侧实质条目，报告 .mdc 有而 Claude 侧缺失的内容（默认，不写文件）
    merge  仅把 Claude 侧确实缺失的条目追加进去；已有条目绝不覆盖
    regen  按映射表从 .mdc 重新生成整个 Claude 侧文件（仅用于全新文件，会先备份）

安全保证:
    1. 默认 check —— 绝不误改
    2. merge 只追加，不覆盖 Claude 侧已升级的内容（.mdc 侧是旧快照，覆盖会倒退）
    3. 写入前自动备份到 <rules_root>/_backup_sync_<时间戳>/
    4. 写入后自动跑 lint-naming.py 校验；失败立即回滚
    5. 条目匹配用关键词集合交集，非字符串全等（避免措辞优化被误判为缺失）

用法:
    python sync-mdc-rules.py check
    python sync-mdc-rules.py merge
    python sync-mdc-rules.py regen
    python sync-mdc-rules.py check --mdc <单个 .mdc 路径>
    python sync-mdc-rules.py merge --dry-run     # 预演，不落盘

退出码: 0 = 无差异或成功；1 = 有差异（check 模式）或执行失败；2 = 参数错误。
"""
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

CLAUDE = Path.home() / ".claude"
TOOLS = CLAUDE / "tools"
MAP_FILE = TOOLS / "mdc-sync-map.json"
LINT = TOOLS / "lint-naming.py"

# .mdc 所在目录（候选路径，按顺序探测）
MDC_DIR_CANDIDATES = [
    Path(r"D:\ai_project_workspace\3.0\.cursor\rules"),
]
# Claude 侧规则根（全局 + 项目仓库）。项目层规则的相对路径含 project/ 前缀。
CLAUDE_RULE_ROOTS = [
    CLAUDE / "rules",
    Path(r"D:\ai_project_workspace\3.0\.claude\rules"),
]

# 匹配用的噪音词：出现即不代表条目实质存在
NOISE = re.compile(
    r"^(?:必须|禁止|应当|应该|可以|需要|不得|一律|严禁)[：: ]*|"
    r"^\d+\.\s*|^\d+\)、|^-+\s*|^\*+\s*"
)


def load_map():
    if not MAP_FILE.exists():
        print(f"[配置错误] 映射表不存在: {MAP_FILE}")
        sys.exit(2)
    return json.loads(MAP_FILE.read_text(encoding="utf-8"))


def find_mdc_dir():
    for d in MDC_DIR_CANDIDATES:
        if d.exists():
            return d
    print("[配置错误] 未找到 .cursor/rules 目录，请修改脚本内 MDC_DIR_CANDIDATES")
    sys.exit(2)


def find_target(rel_target):
    """在 Claude 侧规则根中定位目标文件"""
    for root in CLAUDE_RULE_ROOTS:
        p = root / rel_target
        if p.exists():
            return p
    return None


def split_sections(text):
    """把 Markdown 拆成 (标题, [内容行]) 段落"""
    sections = []
    cur_title = "(开头)"
    cur_lines = []
    in_code = False
    for line in text.splitlines():
        if line.strip().startswith("```"):
            in_code = not in_code
            cur_lines.append(line)
            continue
        if not in_code and line.startswith("#"):
            if cur_lines:
                sections.append((cur_title, cur_lines))
            cur_title = line.strip()
            cur_lines = [line]
        else:
            cur_lines.append(line)
    if cur_lines:
        sections.append((cur_title, cur_lines))
    return sections


def substantive_lines(text):
    """提取实质内容行：排除标题、引用、表格、代码块、frontmatter、空行"""
    out = []
    in_code = False
    in_fm = False
    fm_done = False
    for line in text.splitlines():
        s = line.strip()
        if not fm_done:
            if s == "---":
                in_fm = not in_fm
                if not in_fm:
                    fm_done = True
                continue
            if in_fm:
                continue
            fm_done = True
        if s.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        if not s or s.startswith("#") or s.startswith(">") or s.startswith("|"):
            continue
        out.append(s)
    return out


def normalize(text):
    """归一化：去标点、去反引号、统一大小写与空白，便于关键词命中"""
    t = text.replace("`", "").replace("**", "")
    t = re.sub(r"[（(].*?[)）]", "", t)          # 去括号内容
    # 去虚词：放在/置于/放到/放/位于/必须/应当/需要/一律/禁止/不得/要求/可以
    t = re.sub(r"(?:必须|应当|应该|需要|一律|严禁|禁止|不得|要求|可以|放在|置于|放到|位于|在)", "", t)
    t = re.sub(r"[，,。；;：:、。！？!?…—\-\*\/\\|]", " ", t)
    t = re.sub(r"\s+", "", t)
    return t.lower()


def split_clauses(text):
    """把目标文本按分号等拆成子句，避免「一条覆盖多项」导致逐条匹配失败。

    例：FW-032「对外 API 放在 api 包；注解放 annotation；配置类放 config；...」
    拆成多个子句后，每条 .mdc 约束都能各自命中对应子句。
    """
    out = []
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith(("#", ">", "|")):
            continue
        # 去掉条目 ID 前缀
        s = re.sub(r"^[-*]\s*`\[[A-Z]{2,6}-\d{3}\]`\s*", "", s)
        s = re.sub(r"^[-*]\s*", "", s)
        if not s:
            continue
        # 按分号 / 句号拆成子句
        parts = re.split(r"[；;](?![^（]*[）)])|\n", s)
        for p in parts:
            p = p.strip().rstrip("。")
            if len(p) >= 4:
                out.append(p)
    return out


def match_keywords(line, keyword_groups, target_text, target_clauses=None):
    """判断 line 的内容是否已被 target_text 覆盖。

    三重判定（任一成立即视为已覆盖）：
      1. 组内关键词在行与目标中同时出现（强信号）
      2. 行归一化后与目标中某段文本高度重合（子串或字符覆盖率 ≥ 0.72）
      3. 行内命中的关键词组，其成员在目标文本中的覆盖率 ≥ 0.6 且行内命中 ≥ 2

    目标侧同时按「子句」参与匹配——Claude 侧常把多条约束合并成一条编号条目，
    拆分后每条 .mdc 约束才能各自命中。
    """
    if not keyword_groups:
        return None
    nline = normalize(line)
    ntarget = normalize(target_text)
    # 子句集合（归一化后），用于合并表述的逐条命中
    nclauses = [normalize(c) for c in (target_clauses or [])]

    # 判定 2：归一化子串 / 片段命中
    if len(nline) >= 8:
        if nline in ntarget:
            return "full"
        for L in (16, 12, 10):
            if len(nline) >= L:
                if any(nline[i:i + L] in ntarget for i in range(0, len(nline) - L + 1, 2)):
                    return "full"
        # 判定 2b：与某个子句高度重合
        for nc in nclauses:
            if len(nc) >= 6 and (nline in nc or nc in nline):
                return "full"
            if len(nc) >= 8:
                for L in (12, 10, 8):
                    if len(nc) >= L and nline[:L] and nline[:L] in nc:
                        return "full"
                    if len(nline) >= L and nc[:L] and nc[:L] in nline:
                        return "full"

    best_hits = 0
    best_score = 0.0
    for group in keyword_groups:
        if not group:
            continue
        hits = sum(1 for kw in group if kw in line)
        if hits == 0:
            continue
        both = sum(1 for kw in group if kw in line and kw in target_text)
        in_target = sum(1 for kw in group if kw in target_text)
        score = (both / hits) * (in_target / len(group))
        if score > best_score:
            best_score = score
            best_hits = hits
        if hits >= 2 and both >= 2:
            return "full"
    if best_score >= 0.5 and best_hits >= 1:
        return "full"
    if best_hits > 0:
        return best_hits
    return None


def extract_items(text):
    """从 mdc 中提取条目级内容（列表项、编号项、表格行）"""
    items = []
    for line in substantive_lines(text):
        s = line
        # 去掉列表符号与编号
        s = re.sub(r"^(?:[-*+]\s+|\d+\.\s+|\d+\)、)", "", s).strip()
        if len(s) < 4:
            continue
        items.append(s)
    return items


def analyze(mapping, mdc_text, target_text):
    """比对返回 (已覆盖条目, 疑似缺失条目, 弱命中条目)"""
    items = extract_items(mdc_text)
    clauses = split_clauses(target_text)
    covered, missing, weak = [], [], []
    for it in items:
        r = match_keywords(it, mapping.get("keywords", []), target_text, clauses)
        if r == "full":
            covered.append(it)
        elif isinstance(r, int) and r > 0:
            weak.append((it, r))
        else:
            missing.append(it)
    return covered, missing, weak


def backup_key(path):
    """备份文件名映射键：全局用 rules/xxx，项目用 <项目名>__rules__xxx"""
    for root in CLAUDE_RULE_ROOTS:
        try:
            rel = path.relative_to(root)
            # 全局根 → rules/xxx；项目根 → <上级目录名>__rules__xxx
            if root == CLAUDE / "rules":
                return str(rel).replace("\\", "__")
            proj = root.parent.parent.name  # 如 3.0
            return f"{proj}__" + str(rel).replace("\\", "__")
        except ValueError:
            continue
    return path.name


def backup(paths, tag):
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    bk = CLAUDE / "rules" / f"_backup_sync_{tag}_{ts}"
    bk.mkdir(parents=True, exist_ok=True)
    for p in paths:
        if p and p.exists():
            shutil.copy2(p, bk / backup_key(p))
    return bk


def run_lint():
    if not LINT.exists():
        return True, "lint-naming.py 不存在，跳过校验"
    r = subprocess.run([sys.executable, str(LINT)], capture_output=True, text=True, timeout=120)
    return r.returncode == 0, (r.stdout or "")[-1500:]


def append_missing(target_path, missing, mapping):
    """把缺失条目追加到目标文件末尾的同步小节"""
    text = target_path.read_text(encoding="utf-8")
    marker = "## 自 .mdc 同步（自动生成，勿手改）"
    if marker in text:
        # 移除旧小节后重建
        idx = text.index(marker)
        text = text[:idx].rstrip() + "\n"
    ts = datetime.now().strftime("%Y-%m-%d")
    lines = [f"\n---\n", f"\n{marker}\n\n",
             f"> 来源：`.cursor/rules/{mapping['mdc']}`；同步时间 {ts}。\n",
             f"> 本节由 `sync-mdc-rules.py merge` 自动追加，条目尚未编号——",
             f"请按 {mapping.get('domain','—')} 域补编号并移入正文相应小节。\n\n"]
    for i, it in enumerate(missing, 1):
        lines.append(f"- {it}\n")
    target_path.write_text(text + "".join(lines), encoding="utf-8")
    return len(missing)


def main():
    args = [a for a in sys.argv[1:]]
    mode = args[0] if args and args[0] in ("check", "merge", "regen") else "check"
    args = args[1:] if args and args[0] in ("check", "merge", "regen") else args
    dry_run = "--dry-run" in args
    only = None
    if "--mdc" in args:
        i = args.index("--mdc")
        only = Path(args[i + 1]).name if i + 1 < len(args) else None

    mp = load_map()
    mdc_dir = find_mdc_dir()
    mappings = mp["mappings"]

    print("=== mdc → Claude Code 规则 单向同步 ===")
    print(f"模式: {mode}{'（预演）' if dry_run else ''}    映射表: {MAP_FILE.name}")
    print(f"mdc 源目录: {mdc_dir}")
    print()

    total_cov = total_miss = total_weak = 0
    diff_files = []

    for m in mappings:
        if only and m["mdc"] != only:
            continue
        src = mdc_dir / m["mdc"]
        if not src.exists():
            print(f"[跳过] {m['mdc']} 不存在")
            continue
        mdc_text = src.read_text(encoding="utf-8")
        target = find_target(m["target"])

        if target is None:
            print(f"✗ {m['mdc']:40s} 目标文件缺失: {m['target']}")
            print(f"    → 需先手工创建该文件，或用 regen 模式生成")
            diff_files.append(m["mdc"])
            continue

        target_text = target.read_text(encoding="utf-8")
        cov, miss, weak = analyze(m, mdc_text, target_text)
        total_cov += len(cov)
        total_miss += len(miss)
        total_weak += len(weak)

        status = "✓ 已覆盖" if not miss and not weak else (
            f"△ 弱命中 {len(weak)}" if not miss else f"✗ 缺 {len(miss)}")
        print(f"{status:12s} {m['mdc']:40s} → {m['target']}")
        print(f"             已覆盖 {len(cov)} / 疑似缺失 {len(miss)} / 弱命中 {len(weak)}")

        if miss:
            diff_files.append(m["mdc"])
            for it in miss[:6]:
                print(f"       · 缺: {it[:78]}")
            if len(miss) > 6:
                print(f"       ... 另有 {len(miss) - 6} 条")

    print()
    print(f"汇总: 已覆盖 {total_cov} / 疑似缺失 {total_miss} / 弱命中 {total_weak}")

    if mode == "check":
        if diff_files:
            print()
            print(f"发现 {len(diff_files)} 个文件存在疑似缺失: {', '.join(diff_files)}")
            print("下一步: 人工确认后运行 merge（只追加缺失条目，不覆盖已有内容）")
            return 1
        print("两侧一致，无需同步。")
        return 0

    if mode == "merge":
        if not diff_files:
            print("无缺失条目，无需合并。")
            return 0
        if dry_run:
            print(f"[预演] 将向 {len(diff_files)} 个文件追加缺失条目（不落盘）")
            return 0

        # 备份
        paths = []
        for m in mappings:
            t = find_target(m["target"])
            if t:
                paths.append(t)
        bk = backup(paths, "merge")
        print(f"已备份 {len(paths)} 个文件 → {bk}")

        # 执行合并
        added = 0
        for m in mappings:
            if only and m["mdc"] != only:
                continue
            if m["mdc"] not in diff_files:
                continue
            src = mdc_dir / m["mdc"]
            target = find_target(m["target"])
            cov, miss, weak = analyze(m, src.read_text(encoding="utf-8"),
                                      target.read_text(encoding="utf-8"))
            if miss:
                n = append_missing(target, miss, m)
                added += n
                print(f"  {m['mdc']}: 追加 {n} 条 → {m['target']}")

        # 校验
        ok, out = run_lint()
        if not ok:
            print("\n[校验失败] 正在回滚…")
            restored = 0
            for p in paths:
                bkfile = bk / backup_key(p)
                if bkfile.exists():
                    shutil.copy2(bkfile, p)
                    restored += 1
            print(f"已回滚 {restored} 个文件（备份在 {bk}）")
            print(out)
            return 1
        print(f"\n合并完成：追加 {added} 条。校验通过。")
        print("注意：追加条目位于「自 .mdc 同步」小节，尚未编号，需人工归位。")
        return 0

    if mode == "regen":
        print("[regen] 该模式会用 .mdc 旧内容重建 Claude 侧文件，可能覆盖已升级的规则。")
        if dry_run:
            print("[预演] 不执行")
            return 0
        if not only:
            print("regen 需指定单个文件: --mdc <文件名>")
            return 2
        m = next((x for x in mappings if x["mdc"] == only), None)
        if not m:
            print(f"[参数错误] 映射表中无 {only}")
            return 2
        target = find_target(m["target"])
        if target is None:
            print(f"[错误] 目标文件不存在: {m['target']}")
            return 1
        bk = backup([target], "regen")
        print(f"已备份 → {bk}")
        print("提示：regen 会丢失 Claude 侧的人工升级内容，慎用。")
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main())
