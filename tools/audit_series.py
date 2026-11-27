#!/usr/bin/env python3
"""audit_series.py —— 系列技能一键自审（纯标准库，无需安装依赖，随包发布）。

对一套 DSH 技能集做客观检查：
  1) 每个 SKILL.md 都通过 scripts/validate_skill.py（YAML frontmatter name/description）
  2) 六段式结构关键词是否齐备（目标/何时用/前置条件/步骤/质量门/踩坑）
  3) 正文中引用的 scripts/ 相对路径是否存在（防"单独拷出子技能断链"）
  4) 无内部痕迹扫描：
       ERROR —— 个人家目录绝对路径、常见 token 前缀
       WARN  —— 内部角色/任务编号（analyst-N 类）、内部审核角色 id、
                修订者 id、"（修订后，tN）"类流水线版本标记
  5) scripts/ 下所有 *.py 可编译（py_compile）

用法：
  python3 audit_series.py [技能根目录]     # 默认本包根（本脚本上一级目录 = cn-review-writing-skill/）
退出码：0=无 ERROR；1=存在 ERROR。WARN 仅提示不失败。

注：全部正则模式均写成不匹配自身源码的形式（如 "/Users[/]"），因此本脚本可安全自审。
"""

from __future__ import annotations

import py_compile
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE.parent

STRUCTURE_KEYS = ["目标", "何时用", "前置条件", "步骤", "质量门", "踩坑"]
ERROR_PATTERNS = [
    (re.compile(r"/Users[/]"), "个人 macOS 绝对路径"),
    (re.compile(r"[A-Za-z]:\\Users[\\]"), "个人 Windows 绝对路径"),
    (re.compile(r"github_pat_[A-Za-z0-9_]+"), "GitHub token"),
]
WARN_PATTERNS = [
    (re.compile(r"/tmp[/]"), "硬编码系统临时目录（建议改为可配置/相对默认，提升可移植性）"),
    (re.compile(r"analyst-[0-9]"), "内部角色编号 analyst-N"),
    (re.compile(r"glm[-]audit|ds[-]audit"), "内部审核角色 id"),
    (re.compile(r"data[-]reviser|content[-]reviser|chart[-]maker"), "内部角色 id"),
    (re.compile(r"修订后[，,]\s*t\d+"), "流水线版本标记"),
    (re.compile(r"writer-[1-4]\b"), "内部写手编号"),
]


def find_skill_files(root: Path) -> list[Path]:
    return sorted(p for p in root.rglob("SKILL.md"))


def scan_text(text: str, patterns: list[tuple[re.Pattern, str]]) -> list[str]:
    hits: list[str] = []
    for i, line in enumerate(text.splitlines(), 1):
        for pat, label in patterns:
            if pat.search(line):
                hits.append(f"  行 {i} [{label}]: {line.strip()[:120]}")
    return hits


def main() -> int:
    if not ROOT.is_dir():
        print(f"[FATAL] 找不到技能根目录: {ROOT}")
        return 2

    validate_py = ROOT / "scripts" / "validate_skill.py"
    errors: list[str] = []
    warns: list[str] = []
    ok_flags: list[str] = []

    skills = find_skill_files(ROOT)
    print(f"== 技能集根目录: {ROOT}")
    print(f"== 发现 SKILL.md: {len(skills)} 个\n")

    # 1) validate_skill.py
    for sk in skills:
        if validate_py.exists():
            r = subprocess.run([sys.executable, str(validate_py), str(sk)],
                               capture_output=True, text=True)
            if r.returncode == 0:
                ok_flags.append(f"  [OK] validate_skill: {sk.relative_to(ROOT)}")
            else:
                errors.append(f"  [FAIL] validate_skill: {sk.relative_to(ROOT)}\n{r.stdout.strip()}\n{r.stderr.strip()}")
        # 2) 六段式结构
        text = sk.read_text(encoding="utf-8")
        missing = [k for k in STRUCTURE_KEYS if k not in text]
        if missing:
            warns.append(f"  [WARN] {sk.relative_to(ROOT)} 缺结构关键词: {', '.join(missing)}")

    # 3) scripts/ 相对路径存在性
    script_ref = re.compile(r"scripts/[A-Za-z0-9_\u4e00-\u9fff\-]+\.(py|md)")
    for md in list(skills) + [ROOT / "README.md", ROOT / "SKILL.md"]:
        if not md.exists():
            continue
        for m in script_ref.finditer(md.read_text(encoding="utf-8")):
            ref = m.group(0)
            if not (ROOT / ref).exists():
                errors.append(f"  [FAIL] {md.relative_to(ROOT)} 引用了不存在的 {ref}")

    # 4) 无内部痕迹（全目录文本文件）
    text_files = [p for p in ROOT.rglob("*") if p.is_file() and p.suffix.lower() in {".md", ".py", ".txt"}]
    for p in text_files:
        try:
            text = p.read_text(encoding="utf-8")
        except Exception:
            continue
        for hit in scan_text(text, ERROR_PATTERNS):
            errors.append(f"  [ERROR] {p.relative_to(ROOT)} {hit}")
        for hit in scan_text(text, WARN_PATTERNS):
            warns.append(f"  [WARN] {p.relative_to(ROOT)} {hit}")

    # 5) py_compile
    for py in (ROOT / "scripts").glob("*.py"):
        try:
            py_compile.compile(str(py), doraise=True)
            ok_flags.append(f"  [OK] py_compile: scripts/{py.name}")
        except py_compile.PyCompileError as e:
            errors.append(f"  [FAIL] py_compile: scripts/{py.name}: {e}")

    print("-- 通过项 --")
    print("\n".join(ok_flags) if ok_flags else "  (无)")
    print("\n-- WARN（提示，不阻塞） --")
    print("\n".join(warns) if warns else "  (无)")
    print("\n-- ERROR（须修复） --")
    print("\n".join(errors) if errors else "  (无)")
    print(f"\n== 结果: SKILL.md {len(skills)} 个 | WARN {len(warns)} | ERROR {len(errors)} ==")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
