# CN综述写作skill · CN Review Writing Skill

> **中文简介**：领域无关的中文文献综述多智能体 Skill。给它一份文献清单，自动完成「选题定调 → 文献全景统计 → 六维编码 → 高清配图 → 多角色分章写综述 → 对抗式审校 → Word 成品排版」，每个阶段都有独立审核门把关。
>
> **English Summary**: A domain-agnostic multi-agent AI Skill for Chinese literature reviews. Turns a literature list into panorama statistics, six-dimension coding, publication-ready charts, a multi-section review manuscript, adversarial review, and formatted Word output.

![Platform](https://img.shields.io/badge/Platform-macOS%20%7C%20Windows-0D9488)
![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB)
![Node](https://img.shields.io/badge/Node.js-22%2B%20(CNKI%20Optional)-339933)
![License](https://img.shields.io/badge/License-MIT-green)

![CN综述写作skill 流程图](assets/workflow-overview.png)

---

## 一、用大白话说，这玩意儿是干嘛的？

写一篇高质量的文献综述（尤其是要发核心期刊或进硕士/博士论文开题的综述），最难的不是「凑字数」，而是：
- 几百篇文献怎么快速算出**每年发了多少篇、哪些期刊最集中、高频词是什么**？
- 算出来的数字怎么变成**干净、不重叠、能直接放进论文的高清统计图**？
- 写到 1 万字时，怎么保证**正文里的每一个数字都和表格、图表严丝合缝，没有前后打架**？

**这套 Skill 就是一支装在你电脑里的「AI 综述生产流水线」**：
1. **先问清题目再干活**：通过 6 个选题问题生成「调研主题卡」，你点头确认后才开工；
2. **数据算得明明白白**：直接丢入知网导出的清单、Excel/CSV（兼容 Windows Excel 的 GBK / UTF-8 BOM）或 JSON，脚本一键输出全景统计报告；
3. **图表一键生成**：写好 JSON 配置，`make_charts.py` 自动画柱状图、水平条形图、环形图、堆叠条形图和双面板组合图；
4. **每步都有「质检员」把关**：数据分析完要复算，图画完要视觉核验，稿写完要对抗式挑刺，Word 排完要查残留痕迹——**不通过就按编号清单返修，直到过关**。

### 自动出图效果预览（`scripts/make_charts.py` 实测生成）

![make_charts.py 出图示例](assets/sample-chart-preview.png)

---

## 二、它适合谁？

| 适合用 👍 | 不适合 / 需注意 ⚠️ |
|---|---|
| 要写系统文献综述、研究现状章节、文献计量分析的研究生与科研人员 | 只想写一篇普通实验/设计论文或单篇改稿（推荐用 [CN核心期刊写作skill](https://github.com/madsongzi121/cn-core-journal-writing-skill)） |
| 手头已有几十到上千篇文献题录（知网 / WoS / CSV / Excel / JSON），想快速出数据、出图、出综述初稿 | 需要对导师已签字 Word 文档做局部保护性批注（推荐用 [毕设开题研究skill](https://github.com/madsongzi121/thesis-proposal-research-skill)） |
| 任何学科（医学、工科、设计、商科、教育、农林…）——**完全领域无关** | — |

---

## 三、流水线架构与 4 道审核门

```mermaid
flowchart TD
    S0["0. 选题引导（6问→主题卡，用户确认后开工）"] --> S1["1. 全景统计 + 六维精读编码"]
    S1 --> G1{"审核门① 数据独立复算"}
    G1 -- 不通过 --> S1
    G1 -- 通过 --> S2["2. JSON 契约批量制图"]
    S2 --> G2{"审核门② 图表视觉核验"}
    G2 -- 不通过 --> S2
    G2 -- 通过 --> S3["3. 多角色分章写作 + 整合"]
    S3 --> G3{"审核门③ 对抗式内容评审"}
    G3 -- 不通过 --> S3
    G3 -- 通过 --> S4["4. format_docx.py 排版输出 Word"]
    S4 --> G4{"审核门④ 格式与无内部痕迹终审"}
    G4 -- 不通过 --> S4
    G4 -- 通过 --> DONE["✅ 交付规范 Word 成品"]
```

---

## 四、3 分钟快速上手（Mac / Windows 通用）

### 第 1 步：检查环境并安装依赖

```bash
# macOS / Linux
python3 scripts/check_env.py
pip3 install python-docx matplotlib
# 可选：需要中文题名自动分词词频时安装 jieba
pip3 install jieba

# Windows (PowerShell / CMD)
python scripts/check_env.py
python -m pip install python-docx matplotlib
python -m pip install jieba
```

### 第 2 步：四条核心脚本命令（按需单跑或全跑）

```bash
# 1. 全景统计（支持 .tsv / .csv / .json / 知网式 .md 表格，兼容 Windows Excel 编码）
python3 scripts/generic_stats.py \
  --input 文献清单.csv --domain "你的研究领域" \
  --report-out analysis_output/全景统计报告.md

# 2. 按 JSON 契约批量生成高清 PNG 统计图
python3 scripts/make_charts.py --config charts_config.json --out-dir charts

# 3. Markdown 综述一键排成规范 Word（自动插图 + 三线表 + [n] 上标 + 页码）
python3 scripts/format_docx.py 综述.md 综述成品.docx charts

# 4. 全系列技能一键自审（检查格式与无个人路径泄漏）
python3 tools/audit_series.py
```
> Windows 用户把上面的 `python3` 换成 `python` 即可。

### 第 3 步：（可选）缺文献时直接用内置知网配件查题录

```bash
node cnki.cjs doctor
node cnki.cjs search --topic "你的主题" --out "work/search"
node scripts/cnki-handoff.cjs --catalog "work/search/catalog.json" --out "work/handoff"
# 导出的 work/handoff/literature.json 可直接喂给 generic_stats.py
```

---

## 五、直接对 AI 这样说（复制即用）

- **全流程做综述**：「用 `cn-review-writing-skill`，先通过选题 6 问和我确认调研主题卡，再开始分析我这份 `文献清单.csv`。」
- **只做统计和画图**：「只跑 `01-文献全景统计` 和 `02-统计图表生成`，帮我算清楚年份分布、期刊分布并出 3 张高清图。」
- **只做评审和排版**：「用 `04-对抗式内容评审` 审这篇综述初稿，改完后用 `scripts/format_docx.py` 排成 Word。」

---

## 六、目录结构

```text
cn-review-writing-skill/
├── SKILL.md                   # AI 技能总纲
├── README.md                  # 本说明文档
├── cnki.cjs                   # 知网本地检索快捷入口
├── skills/                    # 01~06 六大子技能（统计/制图/写作/评审/排版/终审）
├── scripts/
│   ├── check_env.py           # 环境自检（自动区分必需/可选依赖）
│   ├── generic_stats.py       # 领域无关文献全景统计（支持 BOM/GBK CSV）
│   ├── make_charts.py         # JSON 契约批量制图（bar/hbar/donut/hstack/pair）
│   ├── format_docx.py         # Markdown → 毕业论文级 Word 排版器
│   └── validate_skill.py      # SKILL.md 格式校验
├── tools/audit_series.py      # 包内一键自审工具
├── docs/                      # 选题引导 / 双队编排 / 数据契约 / 5分钟上手 / FAQ
├── examples/医学设计学综述案例/  # 完整参考案例（配置与示例脚本）
├── shared/cnki-workflow.md    # 知网检索与交接规范
└── .agents/skills/cnki-download-local/  # 内置共享知网配件
```

---

## 七、系列仓库

- **[CN核心期刊写作skill](https://github.com/madsongzi121/cn-core-journal-writing-skill)**：单篇核心期刊 / 学位论文写作、审查、降重、Word 排版
- **CN综述写作skill**（本仓库）：大批量文献全景统计、自动制图、多智能体长篇综述与审核闭环
- **[毕设开题研究skill](https://github.com/madsongzi121/thesis-proposal-research-skill)**：12 模块毕设开题、文献计量防伪、学术史谱系与 Word 保护性批注修订

## License

MIT
