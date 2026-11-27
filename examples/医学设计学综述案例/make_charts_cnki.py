# -*- coding: utf-8 -*-
"""
1041 篇全景统计 + 47 篇核心文献六维度编码 可视化（示例域脚本，仅供医学×设计学案例使用）
生成 6 张 PNG（150 dpi，中文字体 Hiragino Sans GB）
输出: charts/chart_01.png ~ chart_06.png（相对当前工作目录，可用 --out 覆盖）
数据来源: 1041 篇知网全景统计与 47 篇核心文献六维编码结果
"""
import argparse
import os
import matplotlib
matplotlib.use("Agg")
from matplotlib import font_manager as fm
import matplotlib.pyplot as plt

FONT_PATH = "/System/Library/Fonts/Hiragino Sans GB.ttc"
if os.path.exists(FONT_PATH):
    fm.fontManager.addfont(FONT_PATH)
plt.rcParams["font.family"] = "Hiragino Sans GB"
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.facecolor"] = "white"

ap = argparse.ArgumentParser()
ap.add_argument("--out", default="charts", help="输出目录（默认 charts/）")
args = ap.parse_args()
DPI = 150
OUT = args.out
os.makedirs(OUT, exist_ok=True)

C_BLUE = "#4C72B0"
C_BLUE_L = "#7FA9C9"
C_BLUE_LL = "#B8CBE0"
C_ORANGE = "#DD8452"
C_RED = "#C44E52"
C_GREEN = "#2D6A4F"
C_TEAL = "#45A29E"
C_GRAY = "#9EA7B3"
C_GRAY_L = "#B0B8C2"

MAT_COLORS = {"概念方案": "#C4D6E8", "原型": "#7FA9C9", "已验证": "#45A29E", "已落地": "#2D6A4F"}


def footnote(fig, text, y=0.012):
    fig.text(0.5, y, text, ha="center", va="bottom", fontsize=8.3, color="#555555")


# =====================================================================
# chart_01  1041 篇年份分布（2017–2026）
# =====================================================================
def chart_01():
    years = list(range(2017, 2027))
    counts = [3, 4, 5, 13, 20, 39, 42, 56, 279, 580]
    colors = [C_BLUE_L] * 8 + [C_ORANGE, C_RED]

    fig, ax = plt.subplots(figsize=(12.4, 6.4))
    bars = ax.bar([str(y) for y in years], counts, color=colors, width=0.62, zorder=3)
    for b, c in zip(bars, counts):
        ax.text(b.get_x() + b.get_width() / 2, c + 12, str(c), ha="center", va="bottom",
                fontsize=10.5, fontweight="bold", color="#333333")

    ax.annotate("2025+2026 合计 859 篇（82.5%）", xy=(8.35, 570), xytext=(4.6, 520),
                fontsize=11, color=C_RED, weight="bold",
                arrowprops=dict(arrowstyle="->", color=C_RED, lw=1.4))
    ax.annotate("2024–2026 三年合计 915 篇（87.9%）", xy=(8.1, 340), xytext=(1.05, 330),
                fontsize=11, color=C_ORANGE, weight="bold",
                arrowprops=dict(arrowstyle="->", color=C_ORANGE, lw=1.4))
    ax.text(9.55, 700, "2026 年数据截至采集日，\n含提前上网/网络首发文献", fontsize=8.5,
            ha="right", va="top", color="#666666", style="italic")

    ax.set_ylim(0, 730)
    ax.set_ylabel("文献篇数", fontsize=11)
    ax.set_xlabel("年份", fontsize=11)
    ax.set_title("1041 篇知网文献年份分布（2017–2026）", fontsize=14, pad=12)
    ax.grid(axis="y", color="#DDDDDD", lw=0.7, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(labelsize=10.5)
    footnote(fig, "数据来源：中国知网医学与设计学交叉领域文献全景统计（33 个检索词检索去重，1041 篇）")
    fig.tight_layout(rect=[0, 0.035, 1, 1])
    fig.savefig(f"{OUT}/chart_01.png", dpi=DPI)
    plt.close(fig)


# =====================================================================
# chart_02  1041 篇来源构成（左：文献类型环形图；右：期刊/来源 Top20）
# =====================================================================
def chart_02():
    type_groups = [("期刊论文", 588, "56.5%"), ("学位论文", 270, "25.9%"), ("报纸", 113, "10.9%"),
                   ("会议论文", 35, "3.4%"), ("特色期刊", 26, "2.5%"), ("其他", 9, "0.9%")]
    pie_colors = [C_BLUE, "#6C8EBF", C_ORANGE, "#8C6BB1", "#55A868", C_GRAY]
    sizes = [x[1] for x in type_groups]
    labels = [f"{n} {c} 篇（{p}）" for n, c, p in type_groups]

    journals = [("包装工程", 30, True), ("设计", 27, False), ("工业设计", 26, False),
                ("健康报", 14, False), ("江南大学", 12, False), ("鞋类工艺与设计", 11, False),
                ("包装与设计", 9, False), ("中国建筑装饰装修", 9, False), ("中国设备工程", 8, False),
                ("中国卫生信息管理杂志", 8, False), ("山东大学", 8, False), ("湖北工业大学", 8, False),
                ("城市建筑", 7, False), ("美与时代(上)", 7, False), ("信息与电脑", 7, False),
                ("华东理工大学", 7, False), ("玩具世界", 6, False), ("医院管理论坛", 6, False),
                ("广西师范大学", 6, False), ("中国矿业大学", 6, False)]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.2, 6.6), gridspec_kw={"width_ratios": [1, 1.25]})

    # 左：文献类型环形图
    wedges, _ = ax1.pie(sizes, colors=pie_colors, startangle=90, counterclock=False,
                        wedgeprops=dict(width=0.42, edgecolor="white", linewidth=1.5))
    for w, (n, c, p) in zip(wedges, type_groups):
        ang = (w.theta2 + w.theta1) / 2
        x = 0.78 * matplotlib.pyplot.np.cos(matplotlib.pyplot.np.deg2rad(ang))
        y = 0.78 * matplotlib.pyplot.np.sin(matplotlib.pyplot.np.deg2rad(ang))
        ax1.text(x, y, f"{p}", ha="center", va="center", fontsize=9.6, fontweight="bold", color="#FFFFFF")
    ax1.text(0, 0.04, "1041 篇", ha="center", va="center", fontsize=13, fontweight="bold")
    ax1.text(0, -0.14, "文献类型", ha="center", va="center", fontsize=10, color="#555555")
    ax1.set_title("（a）文献类型分布（1041 篇）", fontsize=12.5, pad=10)
    ax1.legend(labels, loc="lower center", bbox_to_anchor=(0.5, -0.12), fontsize=9.2, ncol=2, frameon=False)

    # 右：期刊/来源 Top20
    names = [j[0] for j in journals][::-1]
    vals = [j[1] for j in journals][::-1]
    jcolors = [C_RED if j[2] else C_BLUE_L for j in journals][::-1]
    bars = ax2.barh(names, vals, color=jcolors, height=0.62, zorder=3)
    for b, v in zip(bars, vals):
        ax2.text(v + 0.35, b.get_y() + b.get_height() / 2, str(v), va="center", fontsize=9.6, color="#333333")
    ax2.set_xlim(0, 34)
    ax2.set_xlabel("篇数", fontsize=11)
    ax2.set_title("（b）期刊/来源 Top 20（1041 篇）", fontsize=12.5, pad=10)
    ax2.grid(axis="x", color="#DDDDDD", lw=0.7, zorder=0)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.tick_params(labelsize=9.6)
    from matplotlib.patches import Patch
    ax2.legend(handles=[Patch(color=C_RED, label="北大核心（包装工程，30 篇居首）"),
                        Patch(color=C_BLUE_L, label="普通期刊/报纸/学位授予单位")],
               loc="lower right", fontsize=8.8, frameon=False)
    # 修订记录：原位置 (31.8, 19.6) 遮挡"包装工程"条形末端数值"30"，移至右图中下部空白区
    ax2.text(13.5, 4.5, "Top20 合计 222 篇（21.3%）", fontsize=8.8, ha="center", va="center",
             bbox=dict(boxstyle="round,pad=0.35", fc="#FFF6E8", ec=C_ORANGE, lw=1))

    fig.suptitle("1041 篇文献的类型与来源构成", fontsize=14, y=1.0)
    footnote(fig, "数据来源：中国知网医学与设计学交叉领域文献全景统计（1041 篇）｜其余 555 种来源合计 819 篇（78.7%），高度分散；期刊论文含特色期刊共 614 篇（59.0%）；北大核心/CSSCI/CSCD 来源文献 66 篇（6.3%）")
    fig.tight_layout(rect=[0, 0.055, 1, 0.97])
    fig.savefig(f"{OUT}/chart_02.png", dpi=DPI)
    plt.close(fig)


# =====================================================================
# chart_03  1041 篇研究主题与关键词热点（左：主题聚类；右：题名关键词 Top15）
# =====================================================================
def chart_03():
    themes = [("方法与研究类型", 395), ("产品/工业设计", 210), ("健康管理/康复护理", 198),
              ("服务设计/服务系统", 178), ("适老化/养老", 174), ("智慧/数字医疗", 146),
              ("交互/体验设计", 144), ("疾病/临床聚焦", 124), ("空间/环境设计", 116),
              ("信息可视化/传达", 37)]
    kws = [("医疗", 249), ("设计研究", 235), ("健康", 172), ("医院", 166), ("服务设计", 84),
           ("康复", 78), ("智能", 67), ("患者", 62), ("系统设计", 60), ("社区", 54),
           ("产品设计", 52), ("适老化", 49), ("中医", 43), ("情感化", 36), ("中医药", 30)]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.2, 6.8), gridspec_kw={"width_ratios": [1.15, 1]})

    tn = [t[0] for t in themes][::-1]
    tv = [t[1] for t in themes][::-1]
    bars = ax1.barh(tn, tv, color=C_BLUE, height=0.6, zorder=3)
    for b, v in zip(bars, tv):
        ax1.text(v + 5, b.get_y() + b.get_height() / 2, str(v), va="center", fontsize=9.8, color="#333333")
    ax1.set_xlim(0, 445)
    ax1.set_xlabel("命中篇数（一篇可命中多主题，共 1722 篇次）", fontsize=10)
    ax1.set_title("（a）题名主题聚类 Top 10", fontsize=12.5, pad=10)
    ax1.grid(axis="x", color="#DDDDDD", lw=0.7, zorder=0)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.tick_params(labelsize=9.8)

    kn = [k[0] for k in kws][::-1]
    kv = [k[1] for k in kws][::-1]
    bars = ax2.barh(kn, kv, color=C_TEAL, height=0.6, zorder=3)
    for b, v in zip(bars, kv):
        ax2.text(v + 3, b.get_y() + b.get_height() / 2, str(v), va="center", fontsize=9.6, color="#333333")
    ax2.set_xlim(0, 285)
    ax2.set_xlabel("题名含该词的篇数（去重）", fontsize=10)
    ax2.set_title("（b）题名高频关键词 Top 15", fontsize=12.5, pad=10)
    ax2.grid(axis="x", color="#DDDDDD", lw=0.7, zorder=0)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.tick_params(labelsize=9.8)

    fig.suptitle("1041 篇文献的研究主题与关键词热点", fontsize=14, y=1.0)
    footnote(fig, "数据来源：中国知网医学与设计学交叉领域文献全景统计（1041 篇）｜左图按标题主题词命中计数；右图按题名含词去重计数（如“健康”172 个题名命中，占 16.5%）")
    fig.tight_layout(rect=[0, 0.045, 1, 0.97])
    fig.savefig(f"{OUT}/chart_03.png", dpi=DPI)
    plt.close(fig)


# =====================================================================
# chart_04  47 篇疾病/健康聚焦度（左：环形图；右：具体疾病细分）
# =====================================================================
def chart_04():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.6, 6.2), gridspec_kw={"width_ratios": [1, 1.35]})

    # 左：通用 vs 具体
    sizes = [30, 17]
    colors = [C_BLUE, C_ORANGE]
    wedges, _ = ax1.pie(sizes, colors=colors, startangle=90, counterclock=False,
                        wedgeprops=dict(width=0.4, edgecolor="white", linewidth=1.5))
    for w, p in zip(wedges, ["63.8%", "36.2%"]):
        ang = (w.theta2 + w.theta1) / 2
        x = 0.74 * matplotlib.pyplot.np.cos(matplotlib.pyplot.np.deg2rad(ang))
        y = 0.74 * matplotlib.pyplot.np.sin(matplotlib.pyplot.np.deg2rad(ang))
        ax1.text(x, y, p, ha="center", va="center", fontsize=11, fontweight="bold", color="#FFFFFF")
    ax1.text(0, 0.06, "47 篇", ha="center", va="center", fontsize=14, fontweight="bold")
    ax1.text(0, -0.12, "核心期刊文献", ha="center", va="center", fontsize=9.5, color="#555555")
    ax1.set_title("（a）疾病/健康聚焦度（N=47）", fontsize=12.5, pad=10)
    ax1.legend(["通用健康/适老 30 篇（63.8%）", "锁定具体疾病/特定健康问题 17 篇（36.2%）"],
               loc="lower center", bbox_to_anchor=(0.5, -0.16), fontsize=9.6, ncol=1, frameon=False)

    # 右：17 篇具体疾病细分
    groups = [("其他单病种（糖尿病/脑瘫/膝关节损伤/冠心病）", 4),
              ("呼吸系统疾病（儿童哮喘/支气管哮喘/儿童呼吸）", 3),
              ("孕产/围产健康（生育健康/产检/围产期丧失）", 3),
              ("早产儿（家庭病房/护理服务）", 2),
              ("脑卒中相关（肘关节/下肢运动功能障碍）", 2),
              ("慢性病（社区慢病/老年慢病）", 2),
              ("儿科检查人群（门诊患儿 MRI 镇静）", 1)]
    names = [g[0] for g in groups][::-1]
    vals = [g[1] for g in groups][::-1]
    bars = ax2.barh(names, vals, color=C_ORANGE, height=0.58, zorder=3)
    for b, v in zip(bars, vals):
        ax2.text(v + 0.06, b.get_y() + b.get_height() / 2, str(v), va="center", fontsize=10.5, fontweight="bold", color="#333333")
    ax2.set_xlim(0, 4.6)
    ax2.set_xlabel("篇数", fontsize=11)
    ax2.set_title("（b）17 篇具体疾病/健康问题细分", fontsize=12.5, pad=10)
    ax2.grid(axis="x", color="#DDDDDD", lw=0.7, zorder=0)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.tick_params(labelsize=9.3)

    fig.suptitle("47 篇核心文献的疾病/健康聚焦度", fontsize=14, y=1.0)
    footnote(fig, "数据来源：47 篇核心期刊文献六维编码结果（疾病/健康聚焦度：通用健康/适老 30 篇，具体疾病/特定健康问题 17 篇）")
    fig.tight_layout(rect=[0, 0.045, 1, 0.97])
    fig.savefig(f"{OUT}/chart_04.png", dpi=DPI)
    plt.close(fig)


# =====================================================================
# chart_05  47 篇设计类型与产出成熟度（左：多选标签；右：主导类型×成熟度堆叠）
# =====================================================================
def chart_05():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.4, 7.0), gridspec_kw={"width_ratios": [1, 1.35]})

    # 左：设计类型多选标签（82 个，40 篇有产出；另有 7 篇无产出）
    tags = [("服务", 23, 48.9), ("产品", 15, 31.9), ("交互", 14, 29.8), ("系统", 13, 27.7),
            ("界面", 8, 17.0), ("人因工程", 5, 10.6), ("信息可视化", 3, 6.4), ("空间", 1, 2.1),
            ("未明确（无设计产出物）", 7, 14.9)]
    names = [t[0] for t in tags][::-1]
    vals = [t[1] for t in tags][::-1]
    pcts = [t[2] for t in tags][::-1]
    tcolors = [C_BLUE] * 8 + [C_GRAY_L]
    tcolors = tcolors[::-1]
    bars = ax1.barh(names, vals, color=tcolors, height=0.6, zorder=3)
    for b, v, p in zip(bars, vals, pcts):
        ax1.text(v + 0.3, b.get_y() + b.get_height() / 2, f"{v}（{p:.1f}%）", va="center", fontsize=9.6, color="#333333")
    ax1.set_xlim(0, 28.5)
    ax1.set_xlabel("标注篇数（设计类型可多选，合计 82 个标签）", fontsize=10)
    ax1.set_title("（a）设计类型标签分布（47 篇）", fontsize=12.5, pad=10)
    ax1.grid(axis="x", color="#DDDDDD", lw=0.7, zorder=0)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.tick_params(labelsize=9.6)

    # 右：主导设计类型 × 成熟度 堆叠
    rows = [("研究综述/理论", [14, 0, 2, 0]),
            ("服务设计", [2, 2, 4, 4]),
            ("产品设计", [1, 6, 4, 0]),
            ("交互设计", [2, 0, 3, 0]),
            ("视觉传达/信息设计", [1, 1, 0, 0]),
            ("环境空间设计", [0, 0, 0, 1])]
    cats = ["概念方案", "原型", "已验证", "已落地"]
    ypos = list(range(len(rows)))[::-1]
    for ci, cat in enumerate(cats):
        widths = [r[1][ci] for r in rows]
        lefts = [sum(r[1][:ci]) for r in rows]
        color = MAT_COLORS[cat]
        bars = ax2.barh(ypos, widths, left=lefts, height=0.62, color=color, zorder=3,
                        edgecolor="white", linewidth=0.8)
        for b, w, left in zip(bars, widths, lefts):
            if w > 0:
                tcolor = "#1F3B57" if cat == "概念方案" else "#FFFFFF"
                ax2.text(left + w / 2, b.get_y() + b.get_height() / 2, str(w),
                         ha="center", va="center", fontsize=9.8, fontweight="bold", color=tcolor)
    totals = [sum(r[1]) for r in rows]
    for y, t in zip(ypos, totals):
        ax2.text(t + 0.35, y, f"共 {t} 篇", va="center", fontsize=9.6, color="#333333")
    ax2.set_yticks(ypos)
    ax2.set_yticklabels([r[0] for r in rows], fontsize=10)
    ax2.set_xlim(0, 20.5)
    ax2.set_xlabel("篇数", fontsize=11)
    ax2.set_title("（b）主导设计类型 × 产出成熟度（47 篇）", fontsize=12.5, pad=10)
    ax2.grid(axis="x", color="#DDDDDD", lw=0.7, zorder=0)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    from matplotlib.patches import Patch
    ax2.legend(handles=[Patch(color=MAT_COLORS[c], label=f"{c}（{n} 篇）")
                        for c, n in zip(cats, [20, 9, 13, 5])],
               loc="lower right", fontsize=9.2, frameon=False)
    ax2.annotate("已落地 5 篇全部出自\n服务设计（4）+ 环境空间设计（1）",
                 xy=(16.0, 4.3), xytext=(14.2, 1.6), fontsize=9.4, color=C_GREEN, weight="bold",
                 arrowprops=dict(arrowstyle="->", color=C_GREEN, lw=1.2))
    ax2.annotate("产品设计 11 篇中 6 篇止步原型、0 篇落地",
                 xy=(4.5, 3.0), xytext=(8.6, 0.15), fontsize=9.4, color="#B06020", weight="bold",
                 arrowprops=dict(arrowstyle="->", color="#B06020", lw=1.2))

    fig.suptitle("47 篇核心文献的设计类型分布与产出成熟度", fontsize=14, y=1.0)
    footnote(fig, "数据来源：47 篇核心期刊文献六维编码结果｜成熟度总体：概念方案 20 篇（42.6%）/ 原型 9 篇（19.1%）/ 已验证 13 篇（27.7%）/ 已落地 5 篇（10.6%）")
    fig.tight_layout(rect=[0, 0.05, 1, 0.97])
    fig.savefig(f"{OUT}/chart_05.png", dpi=DPI)
    plt.close(fig)


# =====================================================================
# chart_06  47 篇研究方法证据强度（左：验证等级；右：医疗数据使用）
# =====================================================================
def chart_06():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.0, 6.2), gridspec_kw={"width_ratios": [1.3, 1]})

    # 左：验证等级（证据阶梯，L5 置顶）
    levels = [("L5 · RCT/临床对照", 2, C_RED),
              ("L4 · 仿真验证（Jack/ANSYS）", 2, "#3D5C8F"),
              ("L3 · 可用性测试/原型验证", 7, C_BLUE),
              ("L2 · 实证调查非对照", 18, "#6C8EBF"),
              ("L1 · 概念方案", 7, "#9DB8D4"),
              ("L0 · 综述/理论思辨", 11, C_BLUE_LL)]
    names = [l[0] for l in levels][::-1]
    vals = [l[1] for l in levels][::-1]
    lcolors = [l[2] for l in levels][::-1]
    bars = ax1.barh(names, vals, color=lcolors, height=0.6, zorder=3)
    for b, v in zip(bars, vals):
        ax1.text(v + 0.3, b.get_y() + b.get_height() / 2, str(v), va="center", fontsize=11, fontweight="bold", color="#333333")
    ax1.set_xlim(0, 21.5)
    ax1.set_xlabel("篇数", fontsize=11)
    ax1.set_title("（a）研究验证等级分布（47 篇）", fontsize=12.5, pad=10)
    ax1.grid(axis="x", color="#DDDDDD", lw=0.7, zorder=0)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.tick_params(labelsize=9.8)
    ax1.annotate("达到临床对照级证据仅 2 篇：\n50 例患儿分层随机 RCT（儿童哮喘治疗套装）\n门诊患儿 MRI 镇静非同期准实验（各 80 例）",
                 xy=(2, 5.0), xytext=(4.6, 4.35), fontsize=9.2, color=C_RED,
                 arrowprops=dict(arrowstyle="->", color=C_RED, lw=1.1))

    # 右：医疗数据使用
    sizes = [39, 6, 2]
    colors = ["#6C8EBF", C_GREEN, C_TEAL]  # 修订记录：#8FA9C4 → #6C8EBF 提升 83.0% 白字对比度
    labels = ["未使用医疗数据 39 篇（83.0%）", "一手真实医疗数据 6 篇（12.8%）", "二手临床数据 2 篇（4.3%）"]
    wedges, _ = ax2.pie(sizes, colors=colors, startangle=90, counterclock=False,
                        wedgeprops=dict(width=0.42, edgecolor="white", linewidth=1.5))
    pcts = ["83.0%", "12.8%", "4.3%"]
    for w, p in zip(wedges, pcts):
        ang = (w.theta2 + w.theta1) / 2
        x = 0.79 * matplotlib.pyplot.np.cos(matplotlib.pyplot.np.deg2rad(ang))
        y = 0.79 * matplotlib.pyplot.np.sin(matplotlib.pyplot.np.deg2rad(ang))
        ax2.text(x, y, p, ha="center", va="center", fontsize=10.5, fontweight="bold", color="#FFFFFF")
    ax2.text(0, 0.06, "医疗数据使用率", ha="center", va="center", fontsize=11.5, fontweight="bold")
    ax2.text(0, -0.1, "17.0%（8/47）", ha="center", va="center", fontsize=12.5, fontweight="bold", color=C_GREEN)
    ax2.set_title("（b）医疗数据使用情况（47 篇）", fontsize=12.5, pad=10)
    ax2.legend(labels, loc="lower center", bbox_to_anchor=(0.5, -0.14), fontsize=9.3, ncol=1, frameon=False)

    fig.suptitle("47 篇核心文献的研究方法证据强度与医疗数据使用", fontsize=14, y=1.0)
    footnote(fig, "数据来源：47 篇核心期刊文献六维编码结果｜另有 32 篇（68.1%）仅用通用方法（Kano/问卷/访谈/专家评分等），未涉医疗数据")
    fig.tight_layout(rect=[0, 0.05, 1, 0.97])
    fig.savefig(f"{OUT}/chart_06.png", dpi=DPI)
    plt.close(fig)


if __name__ == "__main__":
    chart_01()
    chart_02()
    chart_03()
    chart_04()
    chart_05()
    chart_06()
    for i in range(1, 7):
        p = f"{OUT}/chart_0{i}.png"
        print(p, os.path.getsize(p), "bytes")
    print("done")
