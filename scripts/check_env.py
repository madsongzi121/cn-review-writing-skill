#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""环境自检：核对本技能系列全部脚本所需的依赖、中文字体与视觉核验桥梁。

检测项：
  - Python >= 3.8
  - python-docx（子技能 05 学术综述排版 / format_docx.py）
  - matplotlib（子技能 02 统计图表生成 / make_charts.py）
  - jieba（子技能 01 全景统计题名分词 / panorama_stats.py）
  - pypdf、PyMuPDF(fitz)（前置文献采集与 PDF 转换管线）
  - 中文字体：本机至少一种 CJK 黑体（Hiragino Sans GB / Noto Sans CJK SC /
    Source Han Sans / SimHei / Microsoft YaHei 等）
  - modlens（视觉核验桥梁，可选；缺失时给出安装提示）

退出码：0 = 关键依赖全部就绪（modlens 缺失仅提示）；1 = 存在缺失的关键依赖。
只读检测，不安装、不改动任何环境。
"""
from __future__ import annotations

import importlib
import shutil
import sys

MIN_PY = (3, 8)

# (导入名, 包名, 是否核心必需, 用途, 安装命令)
PACKAGES = [
    ("docx", "python-docx", True, "子技能05 学术综述排版Word（format_docx.py）", "pip install python-docx==1.2.0"),
    ("matplotlib", "matplotlib", True, "子技能02 统计图表生成（make_charts.py）", "pip install matplotlib"),
    ("jieba", "jieba", False, "子技能01 全景统计题名分词（generic_stats.py，可选）", "pip install jieba==0.42.1"),
    ("pypdf", "pypdf", False, "前置文献 PDF 处理管线（可选）", "pip install pypdf"),
    ("fitz", "PyMuPDF", False, "前置文献 PDF 转换管线（可选）", "pip install PyMuPDF"),
]

# 候选 CJK 黑体字体名（matplotlib font_manager 检测）
CJK_FONTS = [
    "Hiragino Sans GB", "Noto Sans CJK SC", "Noto Sans CJK JP",
    "Source Han Sans SC", "Source Han Sans CN", "SimHei", "Microsoft YaHei",
    "WenQuanYi Micro Hei", "PingFang SC", "STHeiti",
]


def check_python() -> tuple[bool, str]:
    ok = sys.version_info >= MIN_PY
    return ok, f"Python {sys.version.split()[0]}（要求 >= {MIN_PY[0]}.{MIN_PY[1]}）"


def check_package(import_name: str, pkg_name: str, purpose: str, install_cmd: str):
    try:
        mod = importlib.import_module(import_name)
        version = getattr(mod, "__version__", "已安装（版本未知）")
        return True, f"{pkg_name} {version}（{purpose}）"
    except ImportError:
        return False, f"缺少 {pkg_name}（{purpose}）→ 安装：{install_cmd}"


def check_cjk_fonts() -> tuple[bool, str]:
    try:
        from matplotlib import font_manager
    except ImportError:
        return False, "matplotlib 未安装，跳过字体检测（安装后重跑本脚本）"
    installed = {f.name for f in font_manager.fontManager.ttflist}
    hits = [name for name in CJK_FONTS if name in installed]
    if hits:
        return True, f"检测到 CJK 黑体：{'、'.join(hits)}"
    return False, "未检测到常见 CJK 黑体；请安装 Noto Sans CJK SC / Source Han Sans SC 或使用系统自带黑体，并把字体路径写入绘图脚本的 FONT_PATH"


def check_modlens() -> tuple[bool, str]:
    if shutil.which("modlens"):
        return True, "modlens 命令可用"
    return False, "modlens 未检测到（可选）：视觉核验桥梁，安装后运行 `npx @liustack/modlens doctor` 检查配置"


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    print("=" * 60)
    print("cn-review-writing-skill 环境自检")
    print("=" * 60)
    critical_fail = 0

    ok, msg = check_python()
    print(f"[{'OK ' if ok else 'MISS'}] {msg}")
    critical_fail += 0 if ok else 1

    for import_name, pkg_name, required, purpose, install_cmd in PACKAGES:
        ok, msg = check_package(import_name, pkg_name, purpose, install_cmd)
        tag = "OK " if ok else ("MISS" if required else "OPT ")
        print(f"[{tag}] {msg}")
        if required and not ok:
            critical_fail += 1

    ok, msg = check_cjk_fonts()
    print(f"[{'OK ' if ok else 'WARN'}] {msg}")
    if not ok:
        # 字体缺失只警告：绘图脚本自带 FONT_PATH 可手工指定
        pass

    ok, msg = check_modlens()
    print(f"[{'OK ' if ok else 'INFO'}] {msg}")

    print("=" * 60)
    if critical_fail:
        print(f"结果：{critical_fail} 项关键依赖缺失，请先按提示安装。")
        return 1
    print("结果：关键依赖全部就绪。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
