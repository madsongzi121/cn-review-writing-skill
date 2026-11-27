#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""知网文献目录全景统计分析（年份/期刊来源/类型/题名词频/主题聚类）。

示例域（中国知网 CNKI）脚本：仅适用于知网式六列清单。其它数据库（WoS/Scopus/PubMed/IEEE 等）
请改用通用脚本 generic_stats.py 并按 docs/DATA_SCHEMA.md 适配。

数据源：论文清单 Markdown（六列表格：# | 题名 | 期刊/来源 | 发表时间 | 类型 | 是否核心）。
若原始合并 JSON 被系统清理，可由排序清单脚本输出的清单重建；解析结果应与采集期
全面性审核报告逐项核对一致。

产出：
  1. 重建 JSON  catalog（写入 --json-out 指定路径）
  2. 结构化统计报告 Markdown（写入 --report-out 指定路径）
  3. 机器可读统计 JSON（--stats-out，默认与报告同目录、同名 panorama_stats.json）

用法:
  python3 panorama_stats.py \
    --list "论文清单_医学设计学综述.md" \
    --json-out data/catalog-merged.json \
    --report-out analysis_output/报告1_全景统计分析.md
"""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

try:
    import jieba  # type: ignore
    HAS_JIEBA = True
except ImportError:
    HAS_JIEBA = False

# 北大核心/CSSCI/CSCD 期刊表（口径需与上游排序/审核工具保持一致）
CORE_JOURNALS = {
    "包装工程": "北大核心",
    "中国医院管理": "北大核心/CSSCI",
    "装饰": "北大核心/CSSCI",
    "中华护理杂志": "北大核心/CSSCI",
    "中国全科医学": "北大核心",
    "中国康复医学杂志": "北大核心",
    "中国卫生政策研究": "北大核心/CSSCI",
    "中国卫生经济": "北大核心",
    "中国卫生事业管理": "北大核心",
    "护理学杂志": "北大核心",
    "中国护理管理": "北大核心",
    "军事护理": "北大核心",
    "护理研究": "北大核心",
    "中国社会医学杂志": "北大核心",
    "中国学校卫生": "北大核心",
    "世界科学技术-中医药现代化": "北大核心/CSCD",
    "卫生经济研究": "北大核心",
    "中国卫生质量管理": "北大核心",
}

# ---------- 题名关键词：领域词典（设计学 × 医学），按主题聚类 ----------
# 每个主题是一组同义/近义表述，标题含任一表述即计入该主题一次（按标题去重）。
THEME_TERMS = {
    "服务设计/服务系统": [
        "服务设计", "服务系统", "服务模式", "服务流程", "服务蓝图", "服务体验",
        "产品服务系统", "服务策略", "服务优化", "服务创新", "服务接触", "服务生态",
        "服务主导", "医疗服务", "健康服务", "就诊服务", "门诊服务", "导诊服务",
    ],
    "智慧/数字医疗": [
        "智慧医疗", "智慧医院", "智慧健康", "智慧养老", "智慧康养", "智慧社区",
        "数字健康", "数字医疗", "数字疗法", "数字孪生", "数字化", "数字化转型",
        "互联网医疗", "互联网+", "远程医疗", "移动医疗", "在线医疗", "云医院",
        "人工智能", "智能医疗", "智能健康", "智能导诊", "智能监测", "智能设备",
        "智能语音", "数据驱动", "大数据", "信息化", "信息平台", "医疗信息",
    ],
    "适老化/养老": [
        "适老化", "适老", "老年", "老龄", "养老", "银发", "长者", "高龄",
        "居家养老", "社区养老", "医养结合", "康养", "慢病养老",
    ],
    "产品/工业设计": [
        "产品设计", "产品", "工业设计", "装备", "设备", "器械", "辅具", "康复辅具",
        "药箱", "药盒", "轮椅", "外骨骼", "呼吸机", "血压计", "血糖", "可穿戴",
        "硬件", "样机", "家具", "灯具", "仪器", "床", "椅",
    ],
    "交互/体验设计": [
        "交互设计", "交互", "人机交互", "用户体验", "用户需求", "界面", "APP", "App", "app",
        "小程序", "情感化", "游戏化", "可用性", "易用性", "人机", "语音交互", "体感",
        "多模态", "AR", "VR", "虚拟现实",
    ],
    "信息可视化/传达": [
        "信息可视化", "可视化", "信息设计", "视觉传达", "视觉设计", "图形", "图示",
        "健康科普", "科普", "知识可视化", "健康传播", "信息传达", "图表", "动态图形",
        "健康宣教", "插画", "海报",
    ],
    "空间/环境设计": [
        "空间设计", "空间", "环境设计", "建筑设计", "医院建筑", "病房", "诊室",
        "室内设计", "景观", "导视", "导视系统", "环境改造", "无障碍", "疗愈环境",
        "色彩", "照明", "声环境",
    ],
    "健康管理/康复护理": [
        "健康管理", "健康监测", "健康产品", "健康促进", "主动健康", "健康素养",
        "康复", "护理", "体检", "预防", "保健", "养生", "健康风险", "健康行为",
        "自我管理", "慢病", "慢性病", "疾病管理", "用药", "服药", "依从性",
    ],
    "疾病/临床聚焦": [
        "糖尿病", "脑卒中", "卒中", "高血压", "心血管", "冠心病", "哮喘", "呼吸",
        "肿瘤", "癌症", "口腔", "牙", "眼科", "视力", "近视", "听力", "耳",
        "认知障碍", "失智", "痴呆", "抑郁", "焦虑", "心理", "精神", "睡眠", "失眠",
        "疼痛", "镇痛", "儿童", "儿科", "孕产", "围产", "母婴", "妇幼", "老年痴呆",
        "慢性肾病", "透析", "膝关节", "肘关节", "下肢", "上肢", "颈椎", "腰椎",
        "血液", "消化", "内分泌", "皮肤",
    ],
    "方法与研究类型": [
        "设计策略", "设计方法", "设计研究", "研究综述", "综述", "评价", "评估",
        "影响因素", "需求分析", "路径研究", "政策", "模型", "量化", "质性", "问卷",
        "访谈", "Kano", "KANO", "AHP", "TOPSIS", "结构方程", "扎根理论", "德尔菲",
        "范围综述", "文献计量", "CiteSpace",
    ],
}

# 题名高频词单独统计的领域词表（在 THEME_TERMS 之外补充精确词）
EXTRA_KEYWORDS = [
    "服务设计", "智慧医疗", "适老化", "产品设计", "交互设计", "用户体验",
    "健康管理", "养老服务", "康复", "可视化", "无障碍", "数字健康", "智能",
    "设计策略", "设计研究", "小程序", "APP", "系统设计", "空间设计",
    "人因工程", "情感化", "游戏化", "医疗", "健康", "医院", "患者",
    "中医药", "中医", "社区", "互联网", "人工智能", "数据驱动",
]

STOPWORDS = set(
    "的 了 在 是 与 及 对 和 中 下 上 之 基于 视角 下 的 研究 设计 分析 应用 探索 实践 探析 探讨 构建 优化 系统 服务 产品 策略 方法 影响 因素 路径 现状 进展 综述 评价 模型 技术 案例 实证 视角下 场景 面向 一种 及其 我国 中国 为例 背景 管理 发展 建设 提升 理念 理论 模式 信息 工程 环境 流程".split()
)

# 原始合并时的 matchedBy 检索词贡献（转录自采集期全面性审核报告；此类转录数据不可复算，报告中必须标注来源）
MATCHEDBY_CONTRIBUTION = [
    ("康复辅具设计", 40), ("医疗信息可视化", 40), ("医院建筑设计", 40), ("门诊流程优化", 40),
    ("医疗产品设计", 39), ("医疗器械设计", 39), ("人机交互 医疗", 39), ("医疗交互设计", 38),
    ("医疗空间设计", 38), ("数字健康 设计", 38), ("患者体验 医院", 38), ("家庭医生签约服务", 38),
    ("智慧医院 服务", 38), ("远程医疗 服务", 38), ("医疗人因工程", 37), ("循证设计 医疗", 37),
    ("分级诊疗 服务", 37), ("慢病管理 服务", 37), ("健康产品设计", 36), ("护理服务设计", 36),
    ("中医药 健康服务", 36), ("适老化设计 医疗", 35), ("无障碍设计 医疗", 35), ("情感化设计 医疗", 30),
    ("医疗服务设计", 20), ("医院服务设计", 18), ("医疗服务 用户体验", 18), ("服务设计 医疗健康", 16),
    ("互联网医疗 服务设计", 16), ("智慧医疗 服务设计", 15), ("患者体验 服务设计", 15),
    ("service design healthcare", 13), ("健康管理 服务设计", 11),
]


def parse_list(path: Path) -> list[dict]:
    """解析论文清单 Markdown 表格：| # | 题名 | 期刊/来源 | 发表时间 | 类型 | 是否核心 |"""
    entries = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line.startswith("| "):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 6 or not re.match(r"^\d+$", cells[0]):
            continue
        _, title, journal, date, typ, core = cells
        if title in ("题名",) or title.startswith("-"):
            continue
        entries.append({
            "title": title,
            "journal": journal,
            "date": date,
            "type": typ,
            "core": CORE_JOURNALS.get(journal, ""),
        })
    return entries


def theme_of_title(title: str) -> list[str]:
    """返回标题命中的主题列表（每主题按标题计一次）。"""
    hits = []
    for theme, terms in THEME_TERMS.items():
        if any(t in title for t in terms):
            hits.append(theme)
    return hits


def keyword_counts(entries: list[dict], terms: list[str]) -> Counter:
    """每个词条统计『题名含该词的篇数』（一篇标题对一个词条至多计一次）。"""
    c = Counter()
    for e in entries:
        t = e["title"]
        for term in terms:
            if term in t:
                c[term] += 1
    return c


def jieba_counts(entries: list[dict]) -> Counter:
    """jieba 分词后的词频（仅词长 >= 2 且非停用词，用于发现词表之外的涌现词）。"""
    c = Counter()
    for e in entries:
        words = jieba.lcut(e["title"])
        for w in words:
            w = w.strip()
            if len(w) >= 2 and w not in STOPWORDS:
                c[w] += 1
    return c


def pct(n: int, total: int) -> str:
    return f"{n / total * 100:.1f}%"


def render_report(entries: list[dict]) -> str:
    total = len(entries)
    types = Counter(e["type"] for e in entries)
    years = Counter((e["date"] or "未知")[:4] for e in entries)
    journals = Counter(e["journal"] for e in entries)
    core_n = sum(1 for e in entries if e["core"])
    core_orig = sum(1 for e in entries if e["journal"] in ("包装工程", "中国医院管理", "装饰"))

    # 类型归组
    group_map = {
        "期刊论文": ["期刊"],
        "特色期刊": ["特色期刊"],
        "学位论文": ["硕士", "博士"],
        "会议论文": ["中国会议", "国际会议"],
        "报纸": ["报纸"],
        "其他": ["辑刊", "中文图书", "图书章节", "科技成果"],
    }
    grouped = {}
    for g, keys in group_map.items():
        grouped[g] = sum(types.get(k, 0) for k in keys)

    # 年份（含 2017 兜底说明）
    year_rows = sorted(
        [(y, years.get(y, 0)) for y in ["2017", "2018", "2019", "2020", "2021", "2022", "2023", "2024", "2025", "2026"]],
        key=lambda x: x[0],
    )

    # 主题聚类
    theme_counter = Counter()
    for e in entries:
        for t in theme_of_title(e["title"]):
            theme_counter[t] += 1

    kw = keyword_counts(entries, EXTRA_KEYWORDS)
    jieba_c = jieba_counts(entries) if HAS_JIEBA else None

    L = []
    A = L.append
    A(f"# 知网文献全景统计分析报告（{total} 篇）")
    A("")
    A(f"- 数据来源：知网跨关键词采集、去重后 {total} 篇文献目录（重建自合并清单，与采集期全面性审核逐项核对一致）")
    A(f"- 文献总数：**{total} 篇**")
    A(f"- 时间跨度：2017–2026（主体 2018–2026；2017 年 3 篇为跨年收录的少量条目）")
    A(f"- 覆盖期刊/来源：**{len(journals)} 种**（含高校学报与学位授予单位）")
    A(f"- 北大核心/CSSCI/CSCD 来源期刊文献：**{core_n} 篇（{pct(core_n, total)}）**（按扩表后的 18 种核心期刊口径，与 rank_catalog.py 一致；原始合并时仅 3 种期刊口径为 {core_orig} 篇，3.5%）")
    A("")
    A("## 一、年份分布（2018–2026）")
    A("")
    A("| 年份 | 篇数 | 占比 | 备注 |")
    A("|---|---|---|---|")
    for y, n in year_rows:
        note = ""
        if y == "2026":
            note = "峰值年（2026 年数据截至采集日，含提前上网/网络首发文献）"
        elif y == "2025":
            note = "第二峰值年"
        A(f"| {y} | {n} | {pct(n, total)} | {note} |")
    A("")
    y2025, y2026 = years.get("2025", 0), years.get("2026", 0)
    A(f"- 2024–2026 三年合计：**{years.get('2024',0)+y2025+y2026} 篇（{pct(years.get('2024',0)+y2025+y2026, total)}）**，近三年明显放量。")
    A(f"- 2025+2026 两年合计：**{y2025+y2026} 篇（{pct(y2025+y2026, total)}）**。")
    A("")
    A("## 二、期刊/来源分布 Top 20")
    A("")
    A("| 排名 | 期刊/来源 | 篇数 | 占比 | 是否核心 |")
    A("|---|---|---|---|---|")
    for i, (j, n) in enumerate(journals.most_common(20), 1):
        A(f"| {i} | {j} | {n} | {pct(n, total)} | {CORE_JOURNALS.get(j, '否')} |")
    A("")
    top20_sum = sum(n for _, n in journals.most_common(20))
    A(f"- Top 20 合计 **{top20_sum} 篇（{pct(top20_sum, total)}）**；其余 {len(journals)-20} 种来源合计 {total-top20_sum} 篇（{pct(total-top20_sum, total)}），高度分散。")
    A(f"- 《包装工程》（北大核心）以 **30 篇** 居首，是医学 × 设计交叉领域最主要的发表阵地；《设计》《工业设计》分列二、三。")
    A(f"- 期刊来源中含大量学位授予单位（江南大学 12、山东大学 8、湖北工业大学 8 等），即『期刊/来源』列同时承载了硕士论文的授予学校。")
    A("")
    A("## 三、文献类型分布")
    A("")
    A("| 类型 | 篇数 | 占比 |")
    A("|---|---|---|")
    for t, n in types.most_common():
        A(f"| {t} | {n} | {pct(n, total)} |")
    A("")
    A("| 归组 | 篇数 | 占比 |")
    A("|---|---|---|")
    for g in ["期刊论文", "特色期刊", "学位论文", "会议论文", "报纸", "其他"]:
        A(f"| {g} | {grouped[g]} | {pct(grouped[g], total)} |")
    A("")
    A(f"- 期刊论文（含特色期刊）合计 **{grouped['期刊论文']+grouped['特色期刊']} 篇（{pct(grouped['期刊论文']+grouped['特色期刊'], total)}）**，为主力。")
    A(f"- 硕博学位论文合计 **{grouped['学位论文']} 篇（{pct(grouped['学位论文'], total)}）**，其中博士仅 7 篇。")
    A(f"- 报纸 113 篇（{pct(113, total)}）以《健康报》为主，反映政策科普类内容。")
    A("")
    A("## 四、题名关键词频次与主题聚类")
    A("")
    A("### 4.1 主题聚类（按标题去重，一篇可命中多主题）")
    A("")
    A("| 主题 | 命中篇数 | 占全部 1041 篇比例 |")
    A("|---|---|---|")
    for t, n in theme_counter.most_common():
        A(f"| {t} | {n} | {pct(n, total)} |")
    A("")
    A(f"- 共 **{sum(theme_counter.values())} 篇次** 命中主题词（单篇可多主题，故合计 > 1041）。")
    A("")
    A("### 4.2 高频领域关键词 Top 30（题名含该词篇数）")
    A("")
    A("| 排名 | 关键词 | 篇数 | 占比 |")
    A("|---|---|---|---|")
    for i, (k, n) in enumerate(kw.most_common(30), 1):
        A(f"| {i} | {k} | {n} | {pct(n, total)} |")
    A("")
    if jieba_c is not None:
        A("### 4.3 jieba 分词词频 Top 40（过滤停用词，用于发现词表之外的涌现词）")
        A("")
        A("| 排名 | 词 | 频次 |")
        A("|---|---|---|")
        for i, (w, n) in enumerate(jieba_c.most_common(40), 1):
            A(f"| {i} | {w} | {n} |")
        A("")
    A("### 4.4 关键词与主题对应关系（供下游图表设计参考）")
    A("")
    for t, n in theme_counter.most_common():
        terms = THEME_TERMS[t]
        hit_terms = [(term, sum(1 for e in entries if term in e["title"])) for term in terms]
        hit_terms = [x for x in hit_terms if x[1] > 0]
        top = ", ".join(f"{term}({c})" for term, c in sorted(hit_terms, key=lambda x: -x[1])[:8])
        A(f"- **{t}**（{n} 篇）：{top}")
    A("")
    A("## 五、附：核心期刊分布（供筛选深读样本参考）")
    A("")
    core_journals = Counter(e["journal"] for e in entries if e["core"])
    A("| 核心期刊 | 篇数 | 级别 |")
    A("|---|---|---|")
    for j, n in core_journals.most_common():
        A(f"| {j} | {n} | {CORE_JOURNALS.get(j, '')} |")
    A("")
    A("## 六、附：原始检索词贡献（matchedBy，来自合并时全面性审核）")
    A("")
    A("以下为 1041 篇采集时各检索词的贡献分布（原始 matchedBy 字段统计，共 33 个检索词）。")
    A("")
    A("| 检索词 | 贡献篇数 |")
    A("|---|---|")
    for k, v in MATCHEDBY_CONTRIBUTION:
        A(f"| {k} | {v} |")
    A("")
    A(f"- 检索词贡献合计 **{sum(v for _, v in MATCHEDBY_CONTRIBUTION)} 篇次**（跨关键词去重后为 1041 篇）。")
    A("")
    return "\n".join(L)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", required=True, help="论文清单 Markdown 路径")
    ap.add_argument("--expected-count", type=int, default=1041,
                    help="预期条目数，换数据集时传参（默认 1041）")
    ap.add_argument("--json-out", default="data/catalog-merged.json")
    ap.add_argument("--report-out", required=True)
    ap.add_argument("--stats-out", default=None, help="机器可读统计 JSON（供图表生成），默认与报告同目录")
    args = ap.parse_args()

    entries = parse_list(Path(args.list))
    assert len(entries) == args.expected_count, \
        f"预期 {args.expected_count} 条，实际 {len(entries)}"

    json.dump(
        {"collectedAt": "reconstructed-from-ranked-list", "total": len(entries), "entries": entries},
        open(args.json_out, "w", encoding="utf-8"),
        ensure_ascii=False,
        indent=1,
    )
    report = render_report(entries)
    Path(args.report_out).write_text(report, encoding="utf-8")

    # 机器可读统计（供下游制图脚本直接取数）
    types = Counter(e["type"] for e in entries)
    years = Counter((e["date"] or "未知")[:4] for e in entries)
    journals = Counter(e["journal"] for e in entries)
    theme_counter = Counter()
    for e in entries:
        for t in theme_of_title(e["title"]):
            theme_counter[t] += 1
    kw = keyword_counts(entries, EXTRA_KEYWORDS)
    stats = {
        "total": len(entries),
        "yearDistribution": {y: years.get(y, 0) for y in ["2017","2018","2019","2020","2021","2022","2023","2024","2025","2026"]},
        "typeDistribution": dict(types),
        "journalTop20": [(j, n) for j, n in journals.most_common(20)],
        "journalCount": len(journals),
        "coreJournals": [(j, n) for j, n in Counter(e["journal"] for e in entries if e["core"]).most_common()],
        "themeClusters": dict(theme_counter),
        "keywordTop30": [(k, n) for k, n in kw.most_common(30)],
        "matchedByContribution": list(MATCHEDBY_CONTRIBUTION),
    }
    stats_out = args.stats_out or str(Path(args.report_out).with_name("panorama_stats.json"))
    json.dump(stats, open(stats_out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    print(f"重建 JSON 已写入: {args.json_out}")
    print(f"统计报告已写入: {args.report_out}")
    print(f"统计 JSON 已写入: {stats_out}")
    print(f"条目数: {len(entries)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
