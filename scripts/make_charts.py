#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""make_charts.py —— 领域无关的学术统计图生成（JSON 契约驱动）。

读取一份图表配置 JSON（契约见 docs/DATA_SCHEMA.md），生成多张 PNG 统计图。
支持图类：bar（柱状）、hbar（水平条形）、donut（环形）、hstack（水平堆叠）、
pair（左右双面板组合）。任何字段均来自配置，脚本不含领域/数据写死。

中文字体与输出目录参数化：
  python3 make_charts.py --config charts_config.json \
      [--out-dir charts] [--dpi 150] [--font "Noto Sans CJK SC"] [--font-path /path/xx.ttc]

不传 --font 时自动在本机候选黑体中选择第一个可用者并在 stdout 打印。
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib import font_manager as fm
from matplotlib.patches import Patch
import matplotlib.pyplot as plt

FONT_CANDIDATES = [
    "Hiragino Sans GB", "Noto Sans CJK SC", "Noto Sans CJK JP", "Noto Sans CJK TC",
    "Source Han Sans SC", "Source Han Sans CN", "SimHei", "Microsoft YaHei",
    "WenQuanYi Micro Hei", "PingFang SC", "STHeiti",
]


def setup_font(font: str | None, font_path: str | None) -> str:
    if font_path and os.path.exists(font_path):
        fm.fontManager.addfont(font_path)
        chosen = fm.FontProperties(fname=font_path).get_name()
        plt.rcParams["font.family"] = chosen
        return chosen
    if font:
        plt.rcParams["font.family"] = font
        return font
    installed = {f.name for f in fm.fontManager.ttflist}
    for cand in FONT_CANDIDATES:
        if cand in installed:
            plt.rcParams["font.family"] = cand
            return cand
    plt.rcParams["font.family"] = "sans-serif"
    return "sans-serif（未找到 CJK 字体，图内中文可能乱码，请 --font-path 指定字体文件）"


def footnote(fig, text: str, fontsize: float):
    fig.text(0.5, 0.012, text, ha="center", va="bottom", fontsize=fontsize, color="#555555")


def style_axes(ax, grid: str | None, xlabel: str | None, ylabel: str | None):
    if grid:
        ax.grid(axis=grid, color="#DDDDDD", lw=0.7, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    if xlabel:
        ax.set_xlabel(xlabel, fontsize=11)
    if ylabel:
        ax.set_ylabel(ylabel, fontsize=11)


def add_annotations(ax, specs: list[dict]):
    for a in specs:
        kw = dict(fontsize=a.get("fontsize", 9.4), color=a.get("color", "#333333"),
                  weight=a.get("weight", "normal"))
        if a.get("box"):
            kw["bbox"] = dict(boxstyle="round,pad=0.35", fc=a.get("facecolor", "#FFF6E8"),
                              ec=a.get("edgecolor", "#DD8452"), lw=1)
            ax.text(a["xy"][0], a["xy"][1], a["text"], ha="center", va="center", **kw)
        else:
            kw2 = {k: v for k, v in kw.items() if k != "bbox"}
            if a.get("arrow"):
                ax.annotate(a["text"], xy=tuple(a["xy"]), xytext=tuple(a.get("xytext", a["xy"])),
                            arrowprops=dict(arrowstyle="->", color=a.get("color", "#333333"), lw=1.2), **kw2)
            else:
                ax.text(a["xy"][0], a["xy"][1], a["text"], ha="center", va="center", **kw2)


def draw_bar(ax, spec: dict):
    n = len(spec["categories"])
    x = list(range(n))
    colors = spec.get("colors") or ["#4C72B0"] * n
    if isinstance(colors, str):
        colors = [colors] * n
    bars = ax.bar(x, spec["values"], color=colors, width=0.62, zorder=3)
    if spec.get("value_labels"):
        texts = spec.get("value_label_texts") or [str(v) for v in spec["values"]]
        for b, v, t in zip(bars, spec["values"], texts):
            ax.text(b.get_x() + b.get_width() / 2, v, t, ha="center", va="bottom",
                    fontsize=10.5, fontweight="bold", color="#333333")
    ax.set_xticks(x)
    ax.set_xticklabels(spec["categories"], fontsize=10.5)
    if spec.get("ylim"):
        ax.set_ylim(*spec["ylim"])
    style_axes(ax, spec.get("grid"), spec.get("xlabel"), spec.get("ylabel"))
    ax.set_title(spec.get("title", ""), fontsize=spec.get("title_size", 14), pad=12)
    if spec.get("annotations"):
        add_annotations(ax, spec["annotations"])


def draw_hbar(ax, spec: dict):
    n = len(spec["categories"])
    cats = list(reversed(spec["categories"]))
    vals = list(reversed(spec["values"]))
    colors = spec.get("colors") or "#7FA9C9"
    if isinstance(colors, str):
        colors = [colors] * n
    else:
        colors = list(reversed(colors))
    ypos = list(range(n))
    bars = ax.barh(ypos, vals, color=colors, height=0.62, zorder=3)
    if spec.get("value_labels"):
        raw_texts = spec.get("value_label_texts")
        texts = list(reversed(raw_texts)) if raw_texts else [str(v) for v in vals]
        for b, v, t in zip(bars, vals, texts):
            ax.text(v, b.get_y() + b.get_height() / 2, t, va="center",
                    fontsize=9.6, color="#333333")
    ax.set_yticks(ypos)
    ax.set_yticklabels(cats, fontsize=9.6)
    if spec.get("xlim"):
        ax.set_xlim(*spec["xlim"])
    style_axes(ax, spec.get("grid"), spec.get("xlabel"), spec.get("ylabel"))
    ax.set_title(spec.get("title", ""), fontsize=spec.get("title_size", 12.5), pad=10)
    if spec.get("legend"):
        handles = [Patch(color=g["color"], label=g["label"]) for g in spec["legend"]]
        ax.legend(handles=handles, loc=spec.get("legend_loc", "lower right"),
                  fontsize=spec.get("legend_size", 8.8), frameon=False)
    if spec.get("annotations"):
        add_annotations(ax, spec["annotations"])


def draw_donut(ax, spec: dict):
    sizes = [s["value"] for s in spec["slices"]]
    colors = [s.get("color", "#4C72B0") for s in spec["slices"]]
    wedges, _ = ax.pie(sizes, colors=colors, startangle=90, counterclock=False,
                       wedgeprops=dict(width=0.42, edgecolor="white", linewidth=1.5))
    for w, s in zip(wedges, spec["slices"]):
        if not s.get("pct"):
            continue
        ang = (w.theta2 + w.theta1) / 2
        x = 0.79 * math.cos(math.radians(ang))
        y = 0.79 * math.sin(math.radians(ang))
        ax.text(x, y, s["pct"], ha="center", va="center", fontsize=9.6,
                fontweight="bold", color="#FFFFFF")
    if spec.get("center"):
        ax.text(0, 0.04, spec["center"], ha="center", va="center", fontsize=13, fontweight="bold")
    if spec.get("center_sub"):
        ax.text(0, -0.14, spec["center_sub"], ha="center", va="center", fontsize=10, color="#555555")
    ax.set_title(spec.get("title", ""), fontsize=spec.get("title_size", 12.5), pad=10)
    if spec.get("legend"):
        ax.legend(spec["legend"], loc=spec.get("legend_loc", "lower center"),
                  bbox_to_anchor=(0.5, spec.get("legend_anchor", -0.12)),
                  fontsize=spec.get("legend_size", 9.2), ncol=spec.get("legend_ncol", 2),
                  frameon=False)


def draw_hstack(ax, spec: dict):
    n = len(spec["categories"])
    ypos = list(range(n))[::-1]
    lefts = [0.0] * n
    for series in spec["series"]:
        widths = series["values"]
        bars = ax.barh(ypos, widths, left=lefts, height=0.62, color=series["color"],
                       zorder=3, edgecolor="white", linewidth=0.8)
        for b, w, left in zip(bars, widths, lefts):
            if w > 0:
                ax.text(left + w / 2, b.get_y() + b.get_height() / 2, str(w),
                        ha="center", va="center", fontsize=9.8, fontweight="bold",
                        color=series.get("label_color", "#FFFFFF"))
        lefts = [l + w for l, w in zip(lefts, widths)]
    if spec.get("total_labels"):
        totals = [sum(s["values"][i] for s in spec["series"]) for i in range(n)]
        for y, t in zip(ypos, totals):
            ax.text(t + 0.35, y, f"共 {t} 篇", va="center", fontsize=9.6, color="#333333")
    ax.set_yticks(ypos)
    ax.set_yticklabels(spec["categories"], fontsize=10)
    if spec.get("xlim"):
        ax.set_xlim(*spec["xlim"])
    style_axes(ax, spec.get("grid"), spec.get("xlabel"), spec.get("ylabel"))
    ax.set_title(spec.get("title", ""), fontsize=spec.get("title_size", 12.5), pad=10)
    if spec.get("legend"):
        handles = [Patch(color=s["color"], label=s["label"]) for s in spec["legend"]]
        ax.legend(handles=handles, loc=spec.get("legend_loc", "lower right"),
                  fontsize=spec.get("legend_size", 9.2), frameon=False)
    if spec.get("annotations"):
        add_annotations(ax, spec["annotations"])


DRAWERS = {"bar": draw_bar, "hbar": draw_hbar, "donut": draw_donut, "hstack": draw_hstack}


def draw_single(ax, spec: dict):
    if spec.get("kind") == "pair":
        draw_pair(ax.figure if False else None, spec)  # 仅防御：pair 应在顶层处理
        return
    DRAWERS[spec["kind"]](ax, spec)


def draw_pair(fig, spec: dict, dpi: int):
    ratio = spec.get("width_ratio", [1, 1])
    gs_kw = {"width_ratios": ratio} if len(ratio) == 2 else {}
    gs = fig.add_gridspec(1, 2, **gs_kw)
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])
    DRAWERS[spec["left"]["kind"]](ax1, spec["left"])
    DRAWERS[spec["right"]["kind"]](ax2, spec["right"])
    if spec.get("suptitle"):
        fig.suptitle(spec["suptitle"], fontsize=14, y=1.0)
    if spec.get("footnote"):
        footnote(fig, spec["footnote"], spec.get("footnote_fontsize", 8.3))
    fig.tight_layout(rect=[0, spec.get("bottom_margin", 0.05), 1, 0.97])


def render_chart(spec: dict, out_dir: Path, dpi: int, global_fs: float):
    kind = spec["kind"]
    fig = plt.figure(figsize=tuple(spec.get("figsize", [14, 6.2])))
    if kind == "pair":
        draw_pair(fig, spec, dpi)
    else:
        ax = fig.add_subplot(1, 1, 1)
        DRAWERS[kind](ax, spec)
        if spec.get("footnote"):
            footnote(fig, spec["footnote"], spec.get("footnote_fontsize", global_fs))
        fig.tight_layout(rect=[0, spec.get("bottom_margin", 0.035), 1, 1])
    out = out_dir / spec["file"]
    fig.savefig(str(out), dpi=dpi)
    plt.close(fig)
    print(f"{out}  ({out.stat().st_size} bytes)")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    ap = argparse.ArgumentParser(description="JSON 契约驱动的统计图生成")
    ap.add_argument("--config", required=True, help="图表配置 JSON（契约见 docs/DATA_SCHEMA.md）")
    ap.add_argument("--out-dir", default="charts", help="输出目录（默认 charts/）")
    ap.add_argument("--dpi", type=int, default=150, help="输出 DPI（默认 150）")
    ap.add_argument("--font", default=None, help="matplotlib 字体族名（可选，自动探测候选黑体）")
    ap.add_argument("--font-path", default=None, help="CJK 字体文件路径（.ttc/.ttf，可选）")
    args = ap.parse_args()

    chosen = setup_font(args.font, args.font_path)
    print(f"中文字体: {chosen}")
    plt.rcParams["axes.unicode_minus"] = False
    plt.rcParams["figure.facecolor"] = "white"

    cfg = json.loads(Path(args.config).read_text(encoding="utf-8-sig"))
    global_fs = (cfg.get("global") or {}).get("footnote_fontsize", 8.3)
    dpi = args.dpi or (cfg.get("global") or {}).get("dpi", 150)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    for spec in cfg["charts"]:
        render_chart(spec, out_dir, dpi, global_fs)
    print(f"done: {len(cfg['charts'])} 张图 → {out_dir}/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
