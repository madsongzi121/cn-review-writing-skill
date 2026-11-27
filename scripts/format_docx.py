#!/usr/bin/env python3
"""把综述 Markdown 转成规范毕业论文风格的 Word 文档。

排版规范（毕业论文风格，在既有能力上扩展）：
- 页面 A4（21.0×29.7cm），页边距上下 2.54cm、左右 3.17cm，页脚居中页码（PAGE 域）
- 文档题名：黑体三号（16pt）加粗居中；副标题：宋体小四（12pt）居中
- 章标题（##）：黑体四号（14pt）加粗居中；节标题（###）：黑体小四（12pt）加粗左对齐；
  小节标题（####）：宋体小四（12pt）加粗左对齐
- 摘要/关键词：标签加粗，正文宋体小四（12pt），1.5 倍行距
- 正文：宋体小四（12pt），首行缩进 2 字符，1.5 倍行距，两端对齐
- 文内 [n] 引用：上标（vertAlign superscript），参考文献表内 [n] 不转上标
- 表：真实三线表（w:tbl；顶线/底线 1.5pt，栏目线 0.75pt，无竖线），
  表题在表上方（宋体五号加粗居中，keep_with_next），表内宋体五号居中，
  表注（以"注："开头）宋体小五（9pt）；表行禁跨页（cantSplit），表头行跨页重复（tblHeader）
- 图：【插图 chart_0X】占位替换为对应 PNG（宽 14.6cm 按版心等比缩放不变形），
  图注在图下方居中（宋体小五 9pt，图题部分加粗）；图与图注段落 keep_with_next 防跨页割裂
- 参考文献：[n] 悬挂缩进 2 字符，宋体五号（10.5pt），1.25 倍行距，GB/T 7714 挂接续排
- settings.xml 的 compatibilityMode 固定为 15（修复 python-docx 默认模板的 14）

用法: python3 format_docx.py <综述.md> <输出.docx>
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

SONG = "宋体"
HEI = "黑体"
TIMES = "Times New Roman"

# 图目录查找顺序（无 /tmp 硬编码，全部相对 md 所在目录或当前工作目录）：
DEFAULT_CHART_DIRS = [
    Path("charts"),
    Path("analysis_output") / "charts",
]

CIT_RE = re.compile(r"\[\d+(?:\s*[-–—,]\s*\d+)*\]")
BOLD_RE = re.compile(r"(\*\*[^*]+\*\*)")
TABLE_SEP_RE = re.compile(r":?-{2,}:?")


def set_font(run, east=SONG, ascii_=TIMES, size=10.5, bold=False):
    run.font.name = ascii_
    run.font.size = Pt(size)
    run.font.bold = bold
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = rpr.makeelement(qn("w:rFonts"), {})
        rpr.append(rfonts)
    rfonts.set(qn("w:ascii"), ascii_)
    rfonts.set(qn("w:hAnsi"), ascii_)
    rfonts.set(qn("w:eastAsia"), east)
    rfonts.set(qn("w:cs"), ascii_)


def add_para(doc, text, size=10.5, bold=False, align=None, indent_chars=0,
             line_spacing=1.5, space_after=0):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    if align is not None:
        p.alignment = align
    if indent_chars:
        # 用字符级首行缩进（中文习惯）
        ppr = p._p.get_or_add_pPr()
        ind = ppr.find(qn("w:ind"))
        if ind is None:
            ind = ppr.makeelement(qn("w:ind"), {})
            ppr.append(ind)
        ind.set(qn("w:firstLineChars"), str(indent_chars * 100))
        ind.set(qn("w:firstLine"), str(int(indent_chars * size * 20)))
    if line_spacing:
        pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
        pf.line_spacing = line_spacing
    pf.space_after = Pt(space_after)
    run = p.add_run(text)
    set_font(run, size=size, bold=bold)
    return p


def add_mixed_para(doc, label, content, size=10.5):
    """标签加粗 + 内容常规，同一段。"""
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf.line_spacing = 1.5
    r1 = p.add_run(label)
    set_font(r1, size=size, bold=True)
    r2 = p.add_run(content)
    set_font(r2, size=size, bold=False)
    return p


def add_body_para(doc, text, size=12, indent_chars=2, line_spacing=1.5,
                  space_after=0):
    """正文段落：首行缩进、1.5 倍行距、两端对齐，文内 [n] 引用转上标。"""
    p = doc.add_paragraph()
    pf = p.paragraph_format
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if indent_chars:
        ppr = p._p.get_or_add_pPr()
        ind = ppr.find(qn("w:ind"))
        if ind is None:
            ind = ppr.makeelement(qn("w:ind"), {})
            ppr.append(ind)
        ind.set(qn("w:firstLineChars"), str(indent_chars * 100))
        ind.set(qn("w:firstLine"), str(int(indent_chars * size * 20)))
    if line_spacing:
        pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
        pf.line_spacing = line_spacing
    pf.space_after = Pt(space_after)
    for seg in BOLD_RE.split(text):
        if not seg:
            continue
        is_bold = len(seg) > 4 and seg.startswith("**") and seg.endswith("**")
        clean_seg = seg[2:-2] if is_bold else seg
        pos = 0
        for m in CIT_RE.finditer(clean_seg):
            if m.start() > pos:
                run = p.add_run(clean_seg[pos:m.start()])
                set_font(run, size=size, bold=is_bold)
            run = p.add_run(m.group(0))
            set_font(run, size=size, bold=is_bold)
            run.font.superscript = True
            pos = m.end()
        if pos < len(clean_seg):
            run = p.add_run(clean_seg[pos:])
            set_font(run, size=size, bold=is_bold)
    return p


def add_heading(doc, text, level):
    """标题分级：1=章（黑体四号加粗居中），2=节（黑体小四加粗），3=小节（宋体小四加粗）；写入 w:outlineLvl。"""
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf.line_spacing = 1.5
    pf.keep_with_next = True
    ppr = p._p.get_or_add_pPr()
    ol = ppr.find(qn("w:outlineLvl"))
    if ol is None:
        ol = ppr.makeelement(qn("w:outlineLvl"), {})
        ppr.append(ol)
    ol.set(qn("w:val"), str(min(max(level, 1), 3)))
    if level == 1:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pf.space_before = Pt(12)
        pf.space_after = Pt(6)
        run = p.add_run(text)
        set_font(run, east=HEI, size=14, bold=True)
    elif level == 2:
        pf.space_before = Pt(6)
        pf.space_after = Pt(3)
        run = p.add_run(text)
        set_font(run, east=HEI, size=12, bold=True)
    else:
        pf.space_before = Pt(3)
        pf.space_after = Pt(3)
        run = p.add_run(text)
        set_font(run, east=SONG, size=12, bold=True)
    return p


def add_caption(doc, bold_text, rest, size=9, space_before=6, space_after=6,
                keep_with_next=False):
    """图注/表题：题名部分加粗 + 说明常规，居中。"""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf.line_spacing = 1.2
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.keep_with_next = keep_with_next
    r1 = p.add_run(bold_text)
    set_font(r1, size=size, bold=True)
    if rest:
        r2 = p.add_run(rest)
        set_font(r2, size=size, bold=False)
    return p


def add_note(doc, text, size=9):
    """表注（"注：…"开头行）：宋体小五，左对齐，不缩进。"""
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf.line_spacing = 1.2
    pf.space_after = Pt(6)
    run = p.add_run(text)
    set_font(run, size=size)
    return p


def _table_widths(rows):
    """按表头首个单元格匹配预设列宽（cm，合计 ≤14.6 版心宽），否则等分。"""
    total = 14.6
    n = max(len(r) for r in rows)
    hdr0 = rows[0][0] if rows and rows[0] else ""
    presets = {
        ("年份", 6): [2.44] * 6,
        ("排名", 5): [1.5, 5.5, 1.8, 1.9, 3.9],
        ("类型", 6): [2.44] * 6,
        ("主题", 3): [6.0, 3.3, 4.0],
        ("成熟度", 4): [3.0, 1.6, 1.6, 8.4],
    }
    for (key, m), widths in presets.items():
        if hdr0 == key and n == m:
            return widths
    return [total / n] * n


def _set_three_line_borders(table):
    """真实三线表：顶线/底线 1.5pt、表头下栏目线 0.75pt、无竖线。"""
    tbl = table._tbl
    tblPr = tbl.tblPr
    for el in tblPr.findall(qn("w:tblBorders")):
        tblPr.remove(el)
    borders = OxmlElement("w:tblBorders")
    for tag, val in (("top", "single"), ("bottom", "single"),
                     ("left", "none"), ("right", "none"),
                     ("insideH", "none"), ("insideV", "none")):
        el = OxmlElement("w:" + tag)
        el.set(qn("w:val"), val)
        el.set(qn("w:sz"), "12" if val == "single" else "0")
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), "000000")
        borders.append(el)
    layout = tblPr.find(qn("w:tblLayout"))
    if layout is not None:
        tblPr.insert(list(tblPr).index(layout), borders)
    else:
        tblPr.append(borders)
    # 表头行下边框（栏目线）
    for cell in table.rows[0].cells:
        tcPr = cell._tc.get_or_add_tcPr()
        for el in tcPr.findall(qn("w:tcBorders")):
            tcPr.remove(el)
        tcB = OxmlElement("w:tcBorders")
        bottom = OxmlElement("w:bottom")
        bottom.set(qn("w:val"), "single")
        bottom.set(qn("w:sz"), "6")
        bottom.set(qn("w:space"), "0")
        bottom.set(qn("w:color"), "000000")
        tcB.append(bottom)
        tcPr.append(tcB)


def add_three_line_table(doc, rows):
    """按行列表建真实 w:tbl 三线表；首行为表头（加粗、跨页重复），行禁跨页拆分。"""
    ncols = max(len(r) for r in rows)
    table = doc.add_table(rows=len(rows), cols=ncols)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    widths = _table_widths(rows)
    for i, row in enumerate(rows):
        trPr = table.rows[i]._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        if i == 0:
            hdr = OxmlElement("w:tblHeader")
            hdr.set(qn("w:val"), "true")
            trPr.append(hdr)
        for j in range(ncols):
            cell = table.cell(i, j)
            cell.width = Cm(widths[j])
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pf = p.paragraph_format
            pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
            pf.space_before = Pt(2)
            pf.space_after = Pt(2)
            run = p.add_run(row[j] if j < len(row) else "")
            set_font(run, size=10.5, bold=(i == 0))
    _set_three_line_borders(table)
    return table


def add_figure(doc, chart_name, chart_dirs):
    """嵌入图表：宽 14.6cm 等比缩放（不变形），图段落 keep_with_next 防与图注跨页割裂。"""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.keep_with_next = True
    pf.keep_together = True
    pf.space_before = Pt(6)
    pf.space_after = Pt(0)
    pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
    img = None
    for d in chart_dirs:
        cand = d / f"{chart_name}.png"
        if cand.exists():
            img = cand
            break
    if img is not None:
        run = p.add_run()
        run.add_picture(str(img), width=Cm(14.6))
    else:
        run = p.add_run(f"[缺图：{chart_name}.png]")
        set_font(run, size=9)
    return p


def add_page_number_footer(section):
    """页脚居中页码（PAGE 域，宋体/Times 9pt）。"""
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), " PAGE \\* MERGEFORMAT ")
    r = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    rfonts = OxmlElement("w:rFonts")
    rfonts.set(qn("w:ascii"), TIMES)
    rfonts.set(qn("w:hAnsi"), TIMES)
    rfonts.set(qn("w:eastAsia"), SONG)
    rPr.append(rfonts)
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), "18")
    rPr.append(sz)
    r.append(rPr)
    t = OxmlElement("w:t")
    t.text = "1"
    r.append(t)
    fld.append(r)
    p._p.append(fld)


def parse_markdown(path: Path) -> dict:
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    title = subtitle = abstract = keywords = None
    sections = []  # list of (level, heading, [items])
    refs = []
    cur_section = None
    in_refs = False
    pending_table = None  # 当前累积的 markdown 表格行

    def flush_table():
        nonlocal pending_table
        if pending_table is not None and cur_section is not None:
            cur_section[2].append(("table", pending_table))
        pending_table = None

    for line in lines:
        s = line.strip()
        if not s or s == "---":
            continue
        if s.startswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if all(TABLE_SEP_RE.fullmatch(c) for c in cells):
                continue
            if pending_table is None:
                pending_table = []
            pending_table.append(cells)
            continue
        flush_table()
        if s.startswith("[") and re.match(r"^\[\d+\]\s", s):
            in_refs = True
            refs.append(s)
            continue
        if s.startswith("# "):
            title = s[2:].strip()
            continue
        if s.startswith("## ——"):
            subtitle = s[3:].strip()
            continue
        if s.startswith("#### "):
            heading = s[5:].strip()
            sections.append((3, heading, []))
            cur_section = sections[-1]
            continue
        if s.startswith("### "):
            heading = s[4:].strip()
            sections.append((2, heading, []))
            cur_section = sections[-1]
            continue
        if s.startswith("## "):
            heading = s[3:].strip()
            if heading.startswith("参考文献"):
                in_refs = True
                continue
            sections.append((1, heading, []))
            cur_section = sections[-1]
            continue
        if s.startswith("**摘要**"):
            abstract = s.replace("**摘要**", "").lstrip("：:").strip()
            continue
        if s.startswith("**关键词**"):
            keywords = s.replace("**关键词**", "").lstrip("：:").strip()
            continue
        m = re.match(r"^\*\*(图|表)(.+?)\*\*(.*)$", s)
        if m:
            if cur_section is not None:
                cur_section[2].append(
                    ("caption", m.group(1) + m.group(2), m.group(3)))
            continue
        m = re.match(r"^【插图\s+(chart_\d+)】$", s)
        if m:
            if cur_section is not None:
                cur_section[2].append(("figure", m.group(1)))
            continue
        if s.startswith("注："):
            if cur_section is not None:
                cur_section[2].append(("note", s))
            continue
        if s.startswith("- "):
            if cur_section is not None:
                cur_section[2].append(("bullet", s[2:].strip()))
            continue
        if in_refs:
            refs.append(s)
            continue
        if cur_section is not None:
            cur_section[2].append(("body", s))
    flush_table()
    return {"title": title, "subtitle": subtitle, "abstract": abstract,
            "keywords": keywords, "sections": sections, "refs": refs}


def set_compatibility_mode(doc, val="15"):
    """把 settings.xml 的 compatibilityMode 设为 val（默认 15），持久生效。"""
    settings = doc.settings._element
    compat = settings.find(qn("w:compat"))
    if compat is None:
        compat = OxmlElement("w:compat")
        settings.append(compat)
    for cs in compat.findall(qn("w:compatSetting")):
        if cs.get(qn("w:name")) == "compatibilityMode":
            cs.set(qn("w:val"), val)
            return
    cs = OxmlElement("w:compatSetting")
    cs.set(qn("w:name"), "compatibilityMode")
    cs.set(qn("w:uri"), "http://schemas.microsoft.com/office/word")
    cs.set(qn("w:val"), val)
    compat.append(cs)


def build(data: dict, out: Path, chart_dirs=None):
    doc = Document()
    # Normal 样式默认字体（避免表格等出现 Calibri）
    normal = doc.styles["Normal"]
    normal.font.name = TIMES
    normal.font.size = Pt(12)
    normal._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), SONG)

    # 页面设置：A4 + 页边距 + 页脚页码
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.54)
    sec.bottom_margin = Cm(2.54)
    sec.left_margin = Cm(3.17)
    sec.right_margin = Cm(3.17)
    add_page_number_footer(sec)

    chart_dirs = chart_dirs or [Path("charts")]

    # 题名与副标题
    if data["title"]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pf = p.paragraph_format
        pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
        pf.line_spacing = 1.5
        pf.space_after = Pt(6)
        run = p.add_run(data["title"])
        set_font(run, east=HEI, size=16, bold=True)
    if data["subtitle"]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pf = p.paragraph_format
        pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
        pf.line_spacing = 1.5
        pf.space_after = Pt(12)
        run = p.add_run(data["subtitle"])
        set_font(run, size=12)
    # 摘要 / 关键词
    if data["abstract"]:
        add_mixed_para(doc, "摘要：", data["abstract"], size=12)
    if data["keywords"]:
        add_mixed_para(doc, "关键词：", data["keywords"], size=12)
    add_para(doc, "", size=12, line_spacing=1.5)

    # 正文各章节
    for level, heading, items in data["sections"]:
        add_heading(doc, heading, level)
        for item in items:
            kind = item[0]
            if kind == "body":
                add_body_para(doc, item[1])
            elif kind == "bullet":
                add_body_para(doc, item[1])
            elif kind == "caption":
                bold_text, tail = item[1], item[2]
                is_table = bold_text.startswith("表")
                add_caption(doc, bold_text, tail,
                            size=10.5 if is_table else 9,
                            space_before=6,
                            space_after=3 if is_table else 6,
                            keep_with_next=is_table)
            elif kind == "table":
                add_three_line_table(doc, item[1])
                add_para(doc, "", size=6, line_spacing=1.0, space_after=3)
            elif kind == "note":
                add_note(doc, item[1])
            elif kind == "figure":
                add_figure(doc, item[1], chart_dirs)

    # 参考文献（GB/T 7714，悬挂缩进，挂接续排）
    if data["refs"]:
        add_heading(doc, "参考文献", 1)
        for ref in data["refs"]:
            p = doc.add_paragraph()
            pf = p.paragraph_format
            pf.left_indent = Cm(0.74)
            pf.first_line_indent = Cm(-0.74)
            pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
            pf.line_spacing = 1.25
            pf.space_after = Pt(0)
            run = p.add_run(ref)
            set_font(run, size=10.5)

    set_compatibility_mode(doc)

    out.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out))
    return out


def main():
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    if len(sys.argv) < 3:
        print("用法: format_docx.py <综述.md> <输出.docx> [图目录1 图目录2 ...]", file=sys.stderr)
        return 2
    md_path = Path(sys.argv[1])
    out_path = Path(sys.argv[2])
    # 图目录兜底链：命令行显式目录 > md 同目录 charts/ 与 analysis_output/charts/ > 当前目录 charts/
    chart_dirs = [Path(d) for d in sys.argv[3:]] or []
    chart_dirs += [md_path.parent / d for d in DEFAULT_CHART_DIRS]
    chart_dirs += [d for d in DEFAULT_CHART_DIRS]
    data = parse_markdown(md_path)
    out = build(data, out_path, chart_dirs=chart_dirs)
    print(f"已生成: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
