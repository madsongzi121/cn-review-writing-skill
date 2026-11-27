# CN Review Writing Skill (CN综述写作skill)

一套领域无关的中文文献综述**多智能体流水线 AI Agent Skill 套件**（支持 macOS 与 Windows，适用于医学、工科、设计、商科、教育、社科等任意学科）。

它完整沉淀了**从选题引导（主题卡确认）→ 文献全景统计与六维精读编码 → JSON 契约批量制图与视觉核验 → 多角色分章综述写作 → 对抗式内容评审 → Word 规范排版与无内部痕迹终审**的全流程方法论。每个关键阶段均设有**独立审核门**，审核不通过时按编号意见清单闭环返修并复审，确保统计口径、图表数字与正文论述严丝合缝。

---

## 工作流与审核门机制（AI 如何按路径编排执行）

```mermaid
flowchart TD
    Start["用户输入选题 / 提供文献清单"] --> S00["00 选题引导（ONBOARDING 6 问）<br/>生成调研主题卡，用户确认后开工"]
    S00 -->|Path A: 缺文献先补题录| CNKI["内置知网配件 cnki-download-local<br/>检索题录并导出 literature.json"]
    CNKI --> S01
    S00 -->|Path B: 已有文献清单（CSV/TSV/JSON/MD）| S01["01 文献全景统计与六维编码<br/>generic_stats.py + 编码口径校准"]
    S01 --> G1["审核门① 数据独立复算<br/>不通过则按编号清单返修"]
    G1 -.完整闭环.-> S02["02 统计图表生成与视觉核验<br/>make_charts.py（5 类图元高清 PNG）"]
    S02 --> G2["审核门② 图表视觉核验<br/>检查重叠/截断/口径一致"]
    G2 -.完整闭环.-> S03["03 多智能体学术综述写作<br/>分章并行起草 + 统一整合编号"]
    Router["单阶段快捷切入"] -->|Path C: 仅评审已有综述| S04["04 对抗式内容评审<br/>六项清单逐条挑刺与修订闭环"]
    S03 -.完整闭环.-> S04
    Router -->|Path D: 仅MD转Word与终审| S05["05 学术综述 Word 排版<br/>format_docx.py（插图/三线表/上标）"]
    S04 -.完整闭环.-> S05
    S05 --> S06["06 格式与成品终审<br/>校验表格/页码/零内部痕迹交付"]
```

---

## 套件目录一览（6 个子技能 + 通用脚本包）

| 序号 | 子技能名称 | 核心职责 | 适用场景 |
| :--- | :--- | :--- | :--- |
| **01** | [`01-文献全景统计与维度编码`](skills/01-文献全景统计与维度编码/SKILL.md) | **全景统计与六维精读编码** | 自动统计年份、期刊来源、文献类型、主题聚类与词频（内置 `generic_stats.py`），建立可复算的六维编码表 |
| **02** | [`02-统计图表生成与视觉核验`](skills/02-统计图表生成与视觉核验/SKILL.md) | **JSON 契约批量制图与核验** | 通过 `make_charts.py` 批量输出柱状图、水平条形图、环形图、堆叠条形图与双面板组合图，并核验可读性 |
| **03** | [`03-多智能体学术综述写作`](skills/03-多智能体学术综述写作/SKILL.md) | **分章并行写作与统一整合** | 将各章节任务拆分并行撰写，统一整合文内 `[n]` 顺序编码、GB/T 7714 参考文献与摘要 |
| **04** | [`04-对抗式内容评审`](skills/04-对抗式内容评审/SKILL.md) | **独立视角对抗式审稿** | 以独立审核角色执行六项内容审查，输出带严重度与预期数字的编号修订清单 |
| **05** | [`05-学术综述排版Word`](skills/05-学术综述排版Word/SKILL.md) | **毕业论文级 Word 自动排版** | 运行 `format_docx.py` 自动排版 A4、三线表、图注表注、`[1-3]` 上标、页码域与 Word 导航大纲 |
| **06** | [`06-格式与成品审核`](skills/06-格式与成品审核/SKILL.md) | **成品格式核验与脱敏终审** | 核验表格/图片完整性，清扫正文与图内可能残留的草稿编号、文件名或内部角色痕迹 |

---

## 快速安装与使用

### 1. 加载到 AI 工具（Claude Code / Codex / Antigravity / Cursor / DeepSeek Harness）
将本仓库目录放入工作区或对应工具的 skills 目录，在对话开头提示 Agent：
> 「请先阅读 `SKILL.md`，按照 `docs/ONBOARDING.md` 的 6 个选题问题与我确认调研主题卡，再开始分析我的文献清单。」

### 2. 本地脚本运行（macOS 与 Windows 通用）

```bash
# 1) 环境依赖自检（macOS/Linux 用 python3，Windows 用 python）
python3 scripts/check_env.py
pip3 install python-docx matplotlib       # Windows: python -m pip install python-docx matplotlib

# 2) 全景统计（自动兼容 UTF-8 / Windows Excel GBK / UTF-8 BOM 的 CSV、TSV、JSON 与知网表格）
python3 scripts/generic_stats.py \
  --input 文献清单.csv --domain "你的研究领域" \
  --report-out analysis_output/报告1_全景统计分析.md

# 3) 按 JSON 配置批量生成高清统计图
python3 scripts/make_charts.py --config charts_config.json --out-dir charts

# 4) Markdown 综述一键排版为规范 Word 文档
python3 scripts/format_docx.py 综述.md 综述成品.docx charts

# 5) 包内一键自审（检查全部 SKILL.md 规范与无个人路径泄漏）
python3 tools/audit_series.py
```

> 缺中文文献时，可按 [shared/cnki-workflow.md](shared/cnki-workflow.md) 运行 `node cnki.cjs search` 检索题录，并用 `node scripts/cnki-handoff.cjs` 导出 `literature.json` 直接输入 `generic_stats.py`。

---

## 仓库结构

```text
cn-review-writing-skill/
├── README.md
├── SKILL.md
├── LICENSE
├── cnki.cjs
├── docs/                      # ONBOARDING · ORCHESTRATION · QUICKSTART · DATA_SCHEMA · FAQ
├── skills/
│   ├── 01-文献全景统计与维度编码/SKILL.md
│   ├── 02-统计图表生成与视觉核验/SKILL.md
│   ├── 03-多智能体学术综述写作/SKILL.md
│   ├── 04-对抗式内容评审/SKILL.md
│   ├── 05-学术综述排版Word/SKILL.md
│   └── 06-格式与成品审核/SKILL.md
├── scripts/
│   ├── check_env.py
│   ├── generic_stats.py
│   ├── make_charts.py
│   ├── format_docx.py
│   ├── validate_skill.py
│   ├── cnki.cjs
│   └── cnki-handoff.cjs
├── tools/audit_series.py
├── examples/医学设计学综述案例/
├── shared/cnki-workflow.md
└── .agents/skills/cnki-download-local/
```

---

## 核心学术与工程原则

- **领域无关与配置注入**：流程与脚本不写死任何具体学科词表或案例数据，领域主题词与核心期刊口径全部通过 JSON 参数注入。
- **审核独立与闭环修订**：数据复算、图表核验、内容评审与格式终审均坚持独立复核，不复用被审方中间结果，修改项逐条留存可复算证据。
- **成品零内部痕迹**：任何进入正文、表格与图注的文本均保持学术中性，严禁出现文件名、任务编号或修订过程标记。
