#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""generic_stats.py —— 领域无关的文献全景统计分析。

把任意来源的文献清单（TSV/CSV/JSON 数组，或知网式六列 Markdown 表）统计成：
  1. 全景统计报告 Markdown（--report-out）
  2. 机器可读统计 JSON（--stats-out，供下游制图脚本取数）

输入数据 schema 见 docs/DATA_SCHEMA.md；领域适配（主题词典/关键词表/核心来源表）通过
可选 JSON 文件注入，不提供时自动跳过对应小节。无任何领域写死：报告标题、数据来源行
均由 --domain 与实际解析条数生成。jieba 可选（未安装自动跳过词频小节）。

用法示例:
  python3 generic_stats.py \
    --input 文献清单.tsv \
    --domain 智慧农业 \
    --report-out analysis_output/报告1_全景统计分析.md \
    --stats-out analysis_output/全景统计.json \
    [--source-note "Web of Science 检索 2015–2026，主题词 …"] \
    [--expected-count 1000] \
    [--theme-terms themes.json] [--keywords keywords.json] \
    [--core-sources core_sources.json] [--stopwords stopwords.txt] [--no-jieba]
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sys
from collections import Counter
from pathlib import Path

try:
    import jieba  # type: ignore
    HAS_JIEBA = True
except ImportError:
    HAS_JIEBA = False

DEFAULT_STOPWORDS = set(
    "的 了 在 是 与 及 对 和 中 下 上 之 基于 视角 研究 设计 分析 应用 探索 实践 探析 探讨 "
    "构建 优化 系统 服务 产品 策略 方法 影响 因素 路径 现状 进展 综述 评价 模型 技术 案例 "
    "实证 视角下 场景 面向 一种 及其 我国 中国 为例 背景 管理 发展 建设 提升 理念 理论 模式 "
    "信息 工程 环境 流程".split()
)

# 列名别名：中文名 → 英文名（输入文件两套表头都接受）
COLUMN_ALIASES = {
    "题名": "title", "标题": "title", "title": "title",
    "期刊来源": "source", "来源": "source", "期刊": "source", "source": "source",
    "发表时间": "date", "时间": "date", "日期": "date", "年份": "date", "date": "date",
    "类型": "type", "文献类型": "type", "type": "type",
    "是否核心": "core", "核心": "core", "core": "core",
}
REQUIRED_FIELDS = ("title", "source", "date", "type")


def read_text_auto(path: Path) -> str:
    """跨平台读取文本：优先 UTF-8（含 Windows BOM），回退 GB18030（兼容 Windows Excel 导出 CSV）。"""
    raw = Path(path).read_bytes()
    for enc in ("utf-8-sig", "gb18030"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace")


def load_json(path: Path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def parse_records(input_path: Path) -> list[dict]:
    """支持三种输入：TSV/CSV（首行表头）、JSON 数组、知网式六列 Markdown 表。"""
    text = read_text_auto(input_path)
    suffix = input_path.suffix.lower()

    if suffix == ".json":
        raw = json.loads(text)
        if isinstance(raw, dict):  # 兼容 {entries:[...]} 与 {..., "entries":[...]}
            raw = raw.get("entries", [])
        return [normalize_record(r) for r in raw]

    if suffix == ".md" or text.lstrip().startswith("|"):
        return parse_markdown_table(text)

    # TSV/CSV
    dialect = csv.excel_tab if suffix in (".tsv", ".txt") else csv.excel
    rows = list(csv.reader(io.StringIO(text), dialect=dialect))
    if not rows:
        raise SystemExit("输入文件为空")
    header = [normalize_column(c) for c in rows[0]]
    if not all(f in header for f in REQUIRED_FIELDS):
        raise SystemExit(f"表头缺少必需列（题名/期刊来源/发表时间/类型 或其英文名），实际: {header}")
    return [normalize_record(dict(zip(header, row))) for row in rows[1:] if row and any(row)]


def parse_markdown_table(text: str) -> list[dict]:
    """知网式六列表格：| # | 题名 | 期刊/来源 | 发表时间 | 类型 | 是否核心 |"""
    entries = []
    for line in text.splitlines():
        if not line.startswith("| "):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 6 or not re.match(r"^\d+$", cells[0]):
            continue
        _, title, journal, date, typ, core = cells
        if title in ("题名",) or title.startswith("-"):
            continue
        entries.append({"title": title, "source": journal, "date": date,
                        "type": typ, "core": bool(core.strip())})
    return entries


def normalize_column(name: str) -> str:
    return COLUMN_ALIASES.get(name.strip().strip("\ufeff"), name.strip())


def normalize_record(rec: dict) -> dict:
    rec = {normalize_column(k): (v or "").strip() if isinstance(v, str) else v for k, v in rec.items()}
    rec.setdefault("title", "")
    rec.setdefault("source", "")
    rec.setdefault("date", "")
    rec.setdefault("type", "")
    rec.setdefault("core", False)
    return rec


def pct(n: int, total: int) -> str:
    return f"{n / total * 100:.1f}%" if total else "0.0%"


def theme_hits(title: str, themes: dict) -> list[str]:
    return [name for name, terms in themes.items() if any(t in title for t in terms)]


def render_report(entries: list[dict], domain: str, themes: dict | None,
                  keywords: list[str] | None, core_sources: dict | None,
                  stopwords: set[str], source_note: str) -> str:
    total = len(entries)
    years = Counter((e["date"] or "未知")[:4] for e in entries)
    sources = Counter(e["source"] for e in entries)
    types = Counter(e["type"] for e in entries)

    L: list[str] = []
    A = L.append
    A(f"# {domain}文献全景统计分析报告（{total} 条）" if domain else f"# 文献全景统计分析报告（{total} 条）")
    A("")
    # 数据来源行只写中性口径（检索库/检索词/时间窗），不打印输入文件名
    if source_note:
        A(f"- 数据来源：{source_note}（共 **{total}** 条记录）")
    else:
        A(f"- 数据来源：{domain or '文献清单'}文献目录统计（共 **{total}** 条记录，统计口径见下）")
    A(f"- 覆盖来源（期刊/机构/数据库等）：**{len(sources)} 种**")

    if core_sources:
        core_n = sum(1 for e in entries if e["source"] in core_sources)
        A(f"- 核心来源文献（按注入的核心来源表 {len(core_sources)} 种）：**{core_n} 条（{pct(core_n, total)}）**")
    A("")

    A("## 一、年份分布")
    A("")
    A("| 年份 | 条数 | 占比 |")
    A("|---|---|---|")
    for y, n in sorted(years.items()):
        A(f"| {y} | {n} | {pct(n, total)} |")
    A("")

    A("## 二、来源分布 Top 20")
    A("")
    A("| 排名 | 来源 | 条数 | 占比 |")
    A("|---|---|---|---|")
    for i, (s, n) in enumerate(sources.most_common(20), 1):
        A(f"| {i} | {s} | {n} | {pct(n, total)} |")
    A("")

    A("## 三、文献类型分布")
    A("")
    A("| 类型 | 条数 | 占比 |")
    A("|---|---|---|")
    for t, n in types.most_common():
        A(f"| {t} | {n} | {pct(n, total)} |")
    A("")

    if themes:
        theme_counter = Counter()
        for e in entries:
            for t in theme_hits(e["title"], themes):
                theme_counter[t] += 1
        A("## 四、主题聚类（按题名命中、一篇可命中多主题）")
        A("")
        A("| 主题 | 命中条数 | 占比 |")
        A("|---|---|---|")
        for t, n in theme_counter.most_common():
            A(f"| {t} | {n} | {pct(n, total)} |")
        A("")
        A(f"- 共 **{sum(theme_counter.values())}** 条次命中（单篇可多主题，合计可大于总数）。")
        A("")

    if keywords:
        A("## 五、题名关键词 Top 30（题名含该词的条数，按条去重）")
        A("")
        A("| 排名 | 关键词 | 条数 | 占比 |")
        A("|---|---|---|---|")
        kw_counter = Counter()
        for e in entries:
            for term in keywords:
                if term in e["title"]:
                    kw_counter[term] += 1
        for i, (k, n) in enumerate(kw_counter.most_common(30), 1):
            A(f"| {i} | {k} | {n} | {pct(n, total)} |")
        A("")

    if HAS_JIEBA:
        A("## 六、jieba 分词词频 Top 40（词次计数，用于发现词表之外的涌现词）")
        A("")
        A("| 排名 | 词 | 频次 |")
        A("|---|---|---|")
        c: Counter[str] = Counter()
        for e in entries:
            for w in jieba.lcut(e["title"]):
                w = w.strip()
                if len(w) >= 2 and w not in stopwords:
                    c[w] += 1
        for i, (w, n) in enumerate(c.most_common(40), 1):
            A(f"| {i} | {w} | {n} |")
        A("")
    return "\n".join(L)


def build_stats(entries: list[dict], themes: dict | None, keywords: list[str] | None,
                core_sources: dict | None) -> dict:
    years = Counter((e["date"] or "未知")[:4] for e in entries)
    sources = Counter(e["source"] for e in entries)
    types = Counter(e["type"] for e in entries)
    stats: dict = {
        "total": len(entries),
        "yearDistribution": dict(sorted(years.items())),
        "typeDistribution": dict(types),
        "sourceTop20": list(sources.most_common(20)),
        "sourceCount": len(sources),
    }
    if themes:
        theme_counter = Counter()
        for e in entries:
            for t in theme_hits(e["title"], themes):
                theme_counter[t] += 1
        stats["themeClusters"] = dict(theme_counter)
    if keywords:
        kw = Counter()
        for e in entries:
            for term in keywords:
                if term in e["title"]:
                    kw[term] += 1
        stats["keywordTop30"] = list(kw.most_common(30))
    if core_sources:
        stats["coreSources"] = [(s, n) for s, n in Counter(
            e["source"] for e in entries if e["source"] in core_sources).most_common()]
    return stats


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    ap = argparse.ArgumentParser(description="领域无关的文献全景统计分析")
    ap.add_argument("--input", required=True, help="文献清单（.tsv/.csv/.json/知网式 .md 表格）")
    ap.add_argument("--domain", default="", help="领域标签，用于报告标题与数据来源行（如 智慧农业）")
    ap.add_argument("--source-note", default="",
                    help="数据来源说明（检索库/检索词/时间窗），写入报告首行；缺省用中性默认句")
    ap.add_argument("--report-out", required=True, help="统计报告输出路径")
    ap.add_argument("--stats-out", default=None, help="机器可读统计 JSON 输出路径（默认与报告同目录同名）")
    ap.add_argument("--expected-count", type=int, default=None,
                    help="可选：预期条目数，不符则报错退出")
    ap.add_argument("--theme-terms", default=None, help="主题词典 JSON：{主题名: [词表,...]}（可选）")
    ap.add_argument("--keywords", default=None, help="关键词表 JSON 数组（可选）")
    ap.add_argument("--core-sources", default=None, help="核心来源表 JSON：{来源名: 级别}（可选）")
    ap.add_argument("--stopwords", default=None, help="停用词文本文件，一行一词（可选）")
    ap.add_argument("--no-jieba", action="store_true", help="禁用 jieba 词频小节")
    args = ap.parse_args()

    input_path = Path(args.input)
    entries = parse_records(input_path)
    if not entries:
        raise SystemExit("未解析到任何条目，请检查输入格式（见 docs/DATA_SCHEMA.md）")
    if args.expected_count is not None and len(entries) != args.expected_count:
        raise SystemExit(f"预期 {args.expected_count} 条，实际 {len(entries)} 条")

    themes = load_json(Path(args.theme_terms)) if args.theme_terms else None
    keywords = load_json(Path(args.keywords)) if args.keywords else None
    core_sources = load_json(Path(args.core_sources)) if args.core_sources else None
    stopwords = DEFAULT_STOPWORDS
    if args.stopwords:
        stopwords = set(Path(args.stopwords).read_text(encoding="utf-8").split())

    if args.no_jieba:
        global HAS_JIEBA
        HAS_JIEBA = False

    report = render_report(entries, args.domain, themes, keywords, core_sources,
                           stopwords, args.source_note)
    report_out = Path(args.report_out)
    report_out.parent.mkdir(parents=True, exist_ok=True)
    report_out.write_text(report, encoding="utf-8")

    stats_out = Path(args.stats_out) if args.stats_out else \
        report_out.with_name("全景统计.json")
    stats_out.parent.mkdir(parents=True, exist_ok=True)
    stats_out.write_text(
        json.dumps(build_stats(entries, themes, keywords, core_sources),
                   ensure_ascii=False, indent=1), encoding="utf-8")

    print(f"统计报告已写入: {args.report_out}")
    print(f"统计 JSON 已写入: {stats_out}")
    print(f"条目数: {len(entries)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
