#!/usr/bin/env python3
"""
双闸门质检 - 闸门 1：结构与硬红线检查
检查 SKILL.md 和 reference/ 的结构完整性、字数、锚点、禁词等硬性指标。
"""

import sys
import re
from pathlib import Path


# 硬红线规则
RULES = {
    "skill_md_max_lines": 500,
    "skill_md_min_lines": 30,
    "reference_min_files": 1,
    "reference_min_chars_per_file": 500,
    "reference_max_chars_per_file": 50000,
    "min_principles": 5,
    "min_reference_anchor_ratio": 0.5,  # reference 文件中应引用原书锚点
}

# 禁词（通用腔/模糊表述）
FORBIDDEN_PHRASES = [
    "众所周知",
    "不言而喻",
    "显而易见",
    "众所周知地",
    "It is well known",
    "It goes without saying",
    "Obviously,",
    "As everyone knows",
]

# 必须出现的关键章节（按原型不同有差异，这里取并集）
REQUIRED_SECTIONS = ["概述", "按需参考"]


def check_skill_md(skill_dir: Path) -> list:
    """检查 SKILL.md"""
    errors = []
    warnings = []
    skill_md = skill_dir / "SKILL.md"

    if not skill_md.exists():
        errors.append(f"[FATAL] SKILL.md 不存在: {skill_md}")
        return errors, warnings

    content = skill_md.read_text(encoding="utf-8")
    lines = content.splitlines()

    # 行数检查
    if len(lines) > RULES["skill_md_max_lines"]:
        errors.append(
            f"[FAIL] SKILL.md 行数 {len(lines)} > 上限 {RULES['skill_md_max_lines']}"
        )
    if len(lines) < RULES["skill_md_min_lines"]:
        warnings.append(
            f"[WARN] SKILL.md 行数 {len(lines)} < 下限 {RULES['skill_md_min_lines']}，可能过于简略"
        )

    # frontmatter 检查
    if not content.startswith("---"):
        errors.append("[FAIL] SKILL.md 缺少 frontmatter（应以 --- 开头）")
    else:
        fm_match = re.match(r"^---\n(.*?)\n---", content, re.DOTALL)
        if not fm_match:
            errors.append("[FAIL] frontmatter 格式错误，缺少闭合 ---")
        else:
            fm = fm_match.group(1)
            if "name:" not in fm:
                errors.append("[FAIL] frontmatter 缺少 name 字段")
            if "description:" not in fm:
                errors.append("[FAIL] frontmatter 缺少 description 字段")
            if "allowed-tools:" not in fm:
                warnings.append("[WARN] frontmatter 缺少 allowed-tools 字段")

    # 必须章节检查
    for section in REQUIRED_SECTIONS:
        if f"## {section}" not in content and f"# {section}" not in content:
            warnings.append(f"[WARN] 缺少章节: {section}")

    # 核心原则数量检查
    principles_match = re.search(r"## 核心原则.*?(?=\n## |\Z)", content, re.DOTALL)
    if principles_match:
        principles = re.findall(r"^\d+\.\s|^\-\s|\*\*", principles_match.group(0), re.MULTILINE)
        if len(principles) < RULES["min_principles"]:
            warnings.append(
                f"[WARN] 核心原则数量 {len(principles)} < {RULES['min_principles']}"
            )

    # Fidelity Statement 检查
    if "信源声明" not in content and "Fidelity" not in content:
        warnings.append("[WARN] 缺少 Fidelity Statement（信源声明）")

    # 禁词检查
    for phrase in FORBIDDEN_PHRASES:
        if phrase in content:
            errors.append(f"[FAIL] 发现禁词: '{phrase}'（通用腔/模糊表述）")

    # reference 链接检查
    ref_links = re.findall(r"\[reference/[^\]]+\]\((reference/[^)]+)\)", content)
    if not ref_links:
        warnings.append("[WARN] SKILL.md 未引用任何 reference/ 文件")

    return errors, warnings


def check_reference_dir(skill_dir: Path) -> list:
    """检查 reference/ 目录"""
    errors = []
    warnings = []
    ref_dir = skill_dir / "reference"

    if not ref_dir.exists():
        errors.append(f"[FATAL] reference/ 目录不存在: {ref_dir}")
        return errors, warnings

    ref_files = list(ref_dir.glob("*.md"))
    if len(ref_files) < RULES["reference_min_files"]:
        errors.append(
            f"[FAIL] reference/ 文件数 {len(ref_files)} < {RULES['reference_min_files']}"
        )

    for rf in ref_files:
        content = rf.read_text(encoding="utf-8")
        char_count = len(content)

        if char_count < RULES["reference_min_chars_per_file"]:
            warnings.append(
                f"[WARN] {rf.name} 字符数 {char_count} < {RULES['reference_min_chars_per_file']}，内容过少"
            )
        if char_count > RULES["reference_max_chars_per_file"]:
            warnings.append(
                f"[WARN] {rf.name} 字符数 {char_count} > {RULES['reference_max_chars_per_file']}，建议拆分"
            )

        # Fidelity Statement 检查（reference 文件也应有）
        if "信源" not in content and "Fidelity" not in content:
            warnings.append(f"[WARN] {rf.name} 缺少信源声明")

        # 禁词检查
        for phrase in FORBIDDEN_PHRASES:
            if phrase in content:
                errors.append(f"[FAIL] {rf.name} 发现禁词: '{phrase}'")

    return errors, warnings


def check_consistency(skill_dir: Path) -> list:
    """检查 SKILL.md 引用的 reference 文件是否都存在"""
    errors = []
    warnings = []
    skill_md = skill_dir / "SKILL.md"

    if not skill_md.exists():
        return errors, warnings

    content = skill_md.read_text(encoding="utf-8")
    ref_links = re.findall(r"\[reference/[^\]]+\]\((reference/[^)]+)\)", content)

    for link in ref_links:
        ref_path = skill_dir / link
        if not ref_path.exists():
            errors.append(f"[FAIL] SKILL.md 引用的文件不存在: {link}")

    # 反向检查：reference/ 中未被引用的文件
    ref_dir = skill_dir / "reference"
    if ref_dir.exists():
        all_refs = {f"reference/{f.name}" for f in ref_dir.glob("*.md")}
        referenced = set(ref_links)
        unref = all_refs - referenced
        for u in unref:
            warnings.append(f"[WARN] {u} 未被 SKILL.md 引用")

    return errors, warnings


def main():
    if len(sys.argv) < 2:
        print("用法: python quality_check.py <skill-dir>")
        print("退出码: 0=通过, 1=有警告, 2=有错误（闸门失败）")
        sys.exit(2)

    skill_dir = Path(sys.argv[1]).resolve()
    if not skill_dir.exists():
        print(f"[FATAL] 目录不存在: {skill_dir}")
        sys.exit(2)

    print(f"=" * 60)
    print(f"双闸门质检 - 闸门 1：结构与硬红线检查")
    print(f"目标: {skill_dir}")
    print(f"=" * 60)

    all_errors = []
    all_warnings = []

    e, w = check_skill_md(skill_dir)
    all_errors.extend(e)
    all_warnings.extend(w)

    e, w = check_reference_dir(skill_dir)
    all_errors.extend(e)
    all_warnings.extend(w)

    e, w = check_consistency(skill_dir)
    all_errors.extend(e)
    all_warnings.extend(w)

    print()
    if all_errors:
        print(f"❌ 错误 ({len(all_errors)}):")
        for err in all_errors:
            print(f"  {err}")

    if all_warnings:
        print(f"\n⚠️  警告 ({len(all_warnings)}):")
        for warn in all_warnings:
            print(f"  {warn}")

    print()
    if all_errors:
        print("=" * 60)
        print("闸门 1 结果: ❌ 失败（需回炉修改）")
        print("=" * 60)
        sys.exit(2)
    elif all_warnings:
        print("=" * 60)
        print("闸门 1 结果: ⚠️  通过（有警告，建议优化）")
        print("=" * 60)
        sys.exit(1)
    else:
        print("=" * 60)
        print("闸门 1 结果: ✅ 通过")
        print("=" * 60)
        sys.exit(0)


if __name__ == "__main__":
    main()
