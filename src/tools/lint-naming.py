#!/usr/bin/env python3
"""命名与编号规范校验器 — 校验 ~/.claude 下的 rules 与 skills，并支持项目规则层。

用法:
    python lint-naming.py                     # 全量校验（全局 + 已注册的项目根）
    python lint-naming.py <file.md> ...       # 只校验指定文件（可多个）
    python lint-naming.py --project <root>    # 额外校验指定项目根的 .claude/{rules,skills}

退出码: 0 = 无 ERROR（允许有 WARN）；1 = 存在 ERROR；2 = 配置/参数错误。

规范源: ~/.claude/rules/naming-convention.md
基线源: ~/.claude/tools/naming-baseline.json
"""
import json
import re
import sys
from pathlib import Path

CLAUDE = Path.home() / ".claude"
RULES = CLAUDE / "rules"
SKILLS = CLAUDE / "skills"
REPO = Path(__file__).resolve().parent.parent
# 项目层规则实体在本仓库 projects/，业务仓经 junction 指回此处。
# 直接扫描实体可保证 junction 失效时提交校验仍然覆盖项目层。
MANAGED_PROJECTS = REPO / "projects"
BASELINE = Path(__file__).with_name("naming-baseline.json")

# 项目根注册表（可增量添加）：每个项目的 .claude/{rules,skills} 一并纳入校验
PROJECT_ROOTS = [
    Path(r"D:\ai_project_workspace\3.0"),
]

# 域代码注册表（与 naming-convention.md 3.2 一致）
# L1 内核 / L2 语言 / L3 框架 / L4 项目，以及既有工作流域
DOMAINS = {
    "CODE",  # L1 语言无关编码内核
    "COR",   # L3 公司级编码规约
    "SEC",   # 安全合规
    "CTX",   # 上下文策略
    "GEN",   # 通用行为
    "JAVA", "VUE", "PY", "GO", "REACT",  # L2 语言层
    "FW",    # L3 框架层
    "PRJ",   # L4 项目层
    "TEST", "REV", "DOCS", "REL", "WIKI",
}


ID_DEF = re.compile(r"`\[([A-Z]{2,5})-(\d{3})\]`")
ID_REF = re.compile(r"(?:另见|见)\s+`([A-Z]{2,5})-(\d{3})`")
# 裸引用/区间写法如 `JAVA-001`～`JAVA-007`。定义行是 `[SEC-001]`（反引号内带方括号），不会误匹配
ID_BARE_REF = re.compile(r"`([A-Z]{2,5})-(\d{3})`")
TOMBSTONE = re.compile(r"已废弃")
SKILL_NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
# 规则文件名：与技能同样的字符约束，但语义是「名词短语」（规范 2.1）
RULE_NAME_RE = SKILL_NAME_RE
# 规范 2.3 中可机器判定的模糊通用词 / 缩写。只做精确匹配或独立片段匹配，
# 避免误伤 code-review.md（含 review）、unit-testing.md（含 testing）等合法规范名。
GENERIC_RULE_NAMES = {"common", "test", "review", "misc", "utils", "helper", "tools"}
GENERIC_ABBREV = {"docs"}  # 应为 documentation

errors, warns, infos = [], [], []


def err(path, msg):
    errors.append((path, msg))


def warn(path, msg):
    warns.append((path, msg))


def info(path, msg):
    infos.append((path, msg))


def rel_of(path):
    """相对路径标识：全局用 rules/... 或 skills/...，项目用 <项目名>/rules/... """
    for root in PROJECT_ROOTS:
        if root in path.parents or path == root:
            try:
                return path.relative_to(root).as_posix()
            except ValueError:
                pass
    if MANAGED_PROJECTS in path.parents or path == MANAGED_PROJECTS:
        try:
            return "projects/" + path.relative_to(MANAGED_PROJECTS).as_posix()
        except ValueError:
            pass
    try:
        return path.relative_to(CLAUDE).as_posix()
    except ValueError:
        return path.as_posix()


def load_baseline():
    if not BASELINE.exists():
        print(f"[配置错误] 基线文件不存在: {BASELINE}")
        sys.exit(2)
    return json.loads(BASELINE.read_text(encoding="utf-8"))


def is_third_party(name, baseline):
    return any(name.startswith(p) for p in baseline["third_party"]["prefixes"])


def is_gerund(name):
    """动名词规范: 至少一个片段以 -ing 结尾，如 fixing-bugs、analyzing-requirements。"""
    return any(seg.endswith("ing") for seg in name.split("-"))


def parse_frontmatter(text):
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 4)
    if end < 0:
        return {}
    fm = {}
    for line in text[4:end].splitlines():
        m = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if m:
            fm[m.group(1)] = m.group(2).strip().strip('"').strip("'")
    return fm


def check_rule_filename(path, baseline):
    """规范 2.1 / 2.3：规则文件名须为名词短语。基线登记项降级为 WARN。

    只覆盖可机器判定的部分；「近义词堆叠」「scope 与命名脱钩」「名实不符」
    属语义判断，由 naming-convention.md 2.4 表人工核对，不自动检测。
    """
    rel = rel_of(path)
    if rel.endswith("naming-convention.md"):
        return  # 元规则不参与文件名检查
    mapping = baseline.get("rule_filenames", {})
    if path.name in mapping:
        warn(rel, f"存量规则文件名例外 → 建议 {mapping[path.name]}（规范 2.3）")
        return

    stem, segs = path.stem, path.stem.split("-")
    problems = []
    if not RULE_NAME_RE.match(stem):
        problems.append("格式须为小写字母/数字/连字符的名词短语（规范 2.1）")
    if stem in GENERIC_RULE_NAMES:
        problems.append(f"模糊通用词 {stem!r}，须明确主题域（规范 2.3）")
    bad_abbrev = GENERIC_ABBREV & set(segs)
    if bad_abbrev:
        problems.append(f"缩写 {sorted(bad_abbrev)}，须写全称 documentation（规范 2.3）")
    for msg in problems:
        err(rel, "规则文件名: " + msg)


def check_rule(path, baseline, all_ids):
    rel = rel_of(path)
    # 命名规范文档是元规则，含示例 ID 但本身不需要编号
    if rel.endswith("naming-convention.md"):
        return
    text = path.read_text(encoding="utf-8")
    fm = parse_frontmatter(text)

    # 元数据: 基线资产不承载版本与状态信息（规范 4.3）
    # 项目层规则已通过 junction 纳入同一基线，判定标准与全局规则一致
    bad_meta = sorted({"status", "version", "updated"} & fm.keys())
    if bad_meta:
        err(rel, "frontmatter 含版本/状态字段 " + ", ".join(bad_meta) + "（规范 4.3）")

    # 域代码合法性 + ID 定义
    defs = []
    for line in text.splitlines():
        if TOMBSTONE.search(line):
            continue
        for dom, num in ID_DEF.findall(line):
            if dom not in DOMAINS:
                err(rel, f"非法域代码 {dom}（注册表见规范 3.2）")
            defs.append((dom, int(num)))

    # 未编号处理
    if not defs:
        if path.name in baseline["rules"]:
            warn(rel, f"存量未编号: {baseline['rules'][path.name]}")
        elif rel != "naming-convention.md":
            err(rel, "新规则文件未编号（规范 3.1；若确为说明性文件请加入基线豁免）")
        return

    # 重复检测
    seen = set()
    for dom, num in defs:
        key = (dom, num)
        if key in seen:
            err(rel, f"ID 重复: {dom}-{num:03d}")
        seen.add(key)
    all_ids.update(seen)

    # 序号连续性: 域是全局的，同一域的编号可分布在多个文件（如 PRJ 域跨 5 个项目规则文件），
    # 因此连续性必须按「域」整体判定，不能按单文件判定——否则跨文件编号会被误报为缺口。
    # 单文件只声明自己的编号；域级缺口由 main() 在汇总全部文件后统一检查。
    return


def check_refs(path, all_ids):
    rel = rel_of(path)
    if rel.endswith("naming-convention.md"):
        return  # 元规则含示例 ID，不作为引用校验对象
    text = path.read_text(encoding="utf-8")
    # 合并「见/另见 X-000」与裸引用「`X-000`」两类，去重后逐个校验
    refs = set(ID_REF.findall(text)) | set(ID_BARE_REF.findall(text))
    for dom, num in sorted(refs):
        if dom not in DOMAINS:
            err(rel, f"引用含非法域代码 {dom}")
        elif (dom, int(num)) not in all_ids:
            err(rel, f"悬空引用 {dom}-{num}，目标不存在")


def check_skill(path, baseline):
    rel = path.parent.name
    if is_third_party(rel, baseline):
        info(rel, "第三方技能，跳过命名检查")
        return
    # 项目层技能：名称格式须合规，但动名词要求不强制（项目技能按领域命名）
    is_project = any(root in path.parents for root in PROJECT_ROOTS)

    text = path.read_text(encoding="utf-8")
    fm = parse_frontmatter(text)
    name = fm.get("name", "")

    # 硬约束（所有技能）
    if name != rel:
        err(rel, f"name={name!r} 与目录名不符（规范 1.1）")
    if not SKILL_NAME_RE.match(name):
        err(rel, f"name 含非法字符，须小写字母/数字/连字符: {name!r}（规范 1.1）")
    desc = fm.get("description", "")
    if not desc:
        err(rel, "缺 description（规范 1.1）")
    elif len(desc) > 1024:
        err(rel, f"description 超 1024 字符（当前 {len(desc)}）")

    # 命名约束（基线登记项降级为 WARN）
    legacy = rel in baseline["skills"]
    if not is_gerund(name) and not is_project:
        msg = "名称非动名词形式，须改为 verb-ing（规范 1.1）"
        warn(rel, msg + f" — 存量: {baseline['skills'][rel]}") if legacy else err(rel, msg)
    bad_meta = sorted({"version", "last_updated", "updated_by", "status", "updated"} & fm.keys())
    if bad_meta:
        err(rel, "frontmatter 含版本/迭代字段 " + ", ".join(bad_meta) + "（规范 4.3）")


def main():
    args = sys.argv[1:]
    baseline = load_baseline()

    # 额外指定项目根
    extra_roots = []
    i = 0
    while i < len(args):
        if args[i] == "--project":
            if i + 1 >= len(args):
                print("[参数错误] --project 需要目录参数")
                sys.exit(2)
            extra_roots.append(Path(args[i + 1]).resolve())
            i += 2
        else:
            i += 1
    targets = [Path(a).resolve() for a in args if not a.startswith("--") and a not in extra_roots]
    targets = [t for t in targets if t.as_posix() not in {r.as_posix() for r in extra_roots}]

    global PROJECT_ROOTS
    if extra_roots:
        PROJECT_ROOTS = PROJECT_ROOTS + [r for r in extra_roots if r.exists()]

    if targets:
        bad = [str(p) for p in targets if not p.exists()]
        if bad:
            print("[参数错误] 文件不存在: " + ", ".join(bad))
            sys.exit(2)

    # 收集所有规则根：全局 + 各项目
    rule_roots = [RULES] + [r / ".claude" / "rules" for r in PROJECT_ROOTS] + [MANAGED_PROJECTS]
    skill_roots = [SKILLS] + [r / ".claude" / "skills" for r in PROJECT_ROOTS]
    rule_roots = [d for d in rule_roots if d.exists()]
    skill_roots = [d for d in skill_roots if d.exists()]

    def all_rule_files():
        """收集全部规则文件。同一文件可能经 junction 与实体路径各出现一次，按解析后真实路径去重。
        排除 _backup_* 目录——那是整改前的原始备份，不属于基线。"""
        out = []
        seen = set()
        for d in rule_roots:
            for p in sorted(d.rglob("*.md")):
                if any(part.startswith("_backup_") for part in p.parts):
                    continue
                try:
                    key = p.resolve()
                except OSError:
                    key = p
                if key in seen:
                    continue
                seen.add(key)
                out.append(p)
        return out

    def all_skill_files():
        """扫描全部技能入口。

        用 rglob 而非 glob：自有技能可能位于 junction 接入的子目录，
        glob("*/SKILL.md") 只扫一层会漏掉。rglob 会跟随 junction，
        故按解析后的真实路径去重，避免同一文件被计入两次。
        """
        out = []
        seen = set()
        for d in skill_roots:
            for p in sorted(d.rglob("SKILL.md")):
                try:
                    key = p.resolve()
                except OSError:
                    key = p
                if key in seen:
                    continue
                seen.add(key)
                out.append(p)
        return out

    # 阶段一: 收集全库规则 ID（引用闭环需要全局视图，单文件模式也必须扫全库）
    # 命名规范文档自身含 3.5 示例 ID，只是示意文本，不计入全局 ID 池
    all_ids = set()
    for p in all_rule_files():
        if p.name == "naming-convention.md":
            continue
        text = p.read_text(encoding="utf-8")
        for line in text.splitlines():
            if TOMBSTONE.search(line):
                continue
            for dom, num in ID_DEF.findall(line):
                if dom in DOMAINS:
                    all_ids.add((dom, int(num)))

    # 阶段二: 检查对象（单文件模式只检查指定文件，但 ID 上下文仍是全库）
    if targets:
        rule_files = [p for p in targets if p.suffix == ".md" and any(d in p.parents for d in rule_roots)]
        skill_files = [p for p in targets if p.name == "SKILL.md"]
    else:
        rule_files = all_rule_files()
        skill_files = all_skill_files()

    # 阶段三: 检查
    for p in rule_files:
        check_rule(p, baseline, all_ids)
        check_refs(p, all_ids)
        check_rule_filename(p, baseline)

    for p in skill_files:
        check_skill(p, baseline)

    # 阶段四: 域级序号连续性
    # 编号按域全局编号，一个域可跨多个文件；缺口必须是「废弃留墓碑」而非漏编。
    domain_defs = {}
    tombstone_domains = set()
    for p in all_rule_files():
        if p.name == "naming-convention.md":
            continue
        text = p.read_text(encoding="utf-8")
        for line in text.splitlines():
            if TOMBSTONE.search(line):
                # 墓碑行里若带域代码，说明该域有过废弃
                for dom, _ in ID_DEF.findall(line) + ID_BARE_REF.findall(line):
                    if dom in DOMAINS:
                        tombstone_domains.add(dom)
                continue
            for dom, num in ID_DEF.findall(line):
                if dom in DOMAINS:
                    domain_defs.setdefault(dom, set()).add(int(num))

    for dom, nums in sorted(domain_defs.items()):
        expected = set(range(1, max(nums) + 1))
        gaps = sorted(expected - nums)
        if gaps:
            gap_str = ", ".join(f"{dom}-{n:03d}" for n in gaps)
            if dom in tombstone_domains:
                info(f"域 {dom}", f"序号缺口 {gap_str}，该域含废弃说明（符合墓碑机制）")
            else:
                err(f"域 {dom}", f"序号缺口 {gap_str} 且无废弃说明，须补墓碑或补编（规范 3.4）")

    # 输出
    print("=== 命名与编号规范校验 ===")
    print(f"规则文件 {len(rule_files)} 个 / 技能 {len(skill_files)} 个 / 已登记 ID {len(all_ids)} 条")
    print(f"规则根: {', '.join(d.as_posix() for d in rule_roots)}")
    print()
    for label, items in (("ERROR", errors), ("WARN", warns), ("INFO", infos)):
        if not items:
            continue
        print(f"--- {label} ({len(items)}) ---")
        for who, msg in items:
            print(f"  [{who}] {msg}")
        print()
    if not errors and not warns:
        print("全部通过。")
    print(f"汇总: {len(errors)} ERROR / {len(warns)} WARN / {len(infos)} INFO")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
