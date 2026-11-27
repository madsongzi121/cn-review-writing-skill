# CN综述写作skill / CN Review Writing Skill (`cn-review-writing-skill`)

一套**领域无关**的学术生产技能系列：任何领域（医学/工科/商科/教育/农林…）的研究生，
把本目录拷入工作区，即可用**两个 agent 团队**把文献清单变成综述 Word 成品——每个阶段都有审核门，
审核不通过自动进入"按编号意见修订 → 复审"闭环。

本系列提炼自一次真实学术演练（完整案例与数据见 `examples/医学设计学综述案例/`）。
曾用名：`cnki-academic-pipeline`（现改用领域无关 ID `academic-multiagent-pipeline`）。

## 两支 agent 队（一眼懂）

**A 数据分析队（8 角色）**：统计员·全景统计 / 编码员·维度编码 / 方法员·方法深挖 /
产出员·产出成熟度 / 制图员 / 数据审核员 / 数据修订员 / 图表审核员。
任务 DAG 共 9 个任务、2 处审核门：全景统计 → 维度编码 → 方法深挖 → 产出成熟度 →
**数据审核(门①)** → 数据修订 → 制图 → **图表核验(门②)** → 图表修订。

**B 论文撰写队（8 角色）**：写手×4·分章写作 / 内容整合员·整合+修订 / 内容评审员·对抗式评审 /
排版员 / 格式审核员。任务 DAG 共 13 个任务、2 处审核门：4 写手并行分章 → 内容整合 →
**内容评审(门③)** → 内容修订 → 排版 → **格式审核(门④)** → 修复链 → 格式复审 → 交付。

- 审核门语义：审核是 work 型任务，判定写在输出文本；**不通过不阻塞**——下一阶段按编号意见
  逐条修订，复审通过才交付；
- 模型分工：写作/分析/修订/排版用强推理模型（推理 max），审核用快模型（推理 max），
  可按预算替换（审核与被审方必须不同模型）；
- 完整模板：角色 execution prompt、DAG 依赖表、审核门设置、运维要点 →
  `docs/ORCHESTRATION.md`。

## 目录

```
cn-review-writing-skill/
├── SKILL.md                        ← 总纲（AI 入口）：流程/审核门/双队/模型分工/快速开始
├── README.md                       ← 本文件（人类入口）
├── LICENSE                         ← MIT
├── docs/
│   ├── ONBOARDING.md               ← 选题引导：6 问 → 调研主题卡 → 用户确认 → 分工决策矩阵
│   ├── ORCHESTRATION.md            ← 两队编排：角色/execution prompt/DAG/审核门/运维
│   ├── QUICKSTART.md               ← 5 分钟上手
│   ├── FAQ.md                      ← 换领域/换文献库/只要部分产出/字体等
│   └── DATA_SCHEMA.md              ← 文献清单/适配文件/统计 JSON/图表配置的数据契约
├── skills/
│   ├── 01-文献全景统计与维度编码/    ← 全景统计 + 通用六维编码模板 + 信度校准
│   ├── 02-统计图表生成与视觉核验/    ← JSON 契约制图 + modlens 视觉核验三板斧
│   ├── 03-多智能体学术综述写作/      ← 分章写作 + 整合（[n]/参考文献/摘要关键词）
│   ├── 04-对抗式内容评审/            ← 六项评审清单 + 编号化意见 + 审核门语义
│   ├── 05-学术综述排版Word/          ← format_docx.py 排版规范与用法
│   └── 06-格式与成品审核/            ← 格式六项核验 + 无内部痕迹 + 复审
├── scripts/
│   ├── generic_stats.py            ← 领域无关文献全景统计（TSV/CSV/JSON/知网式清单）
│   ├── make_charts.py              ← JSON 契约制图（bar/hbar/donut/hstack/pair）
│   ├── format_docx.py              ← Markdown → 规范 Word（三线表/[n] 上标/compatMode 15）
│   ├── check_env.py                ← 依赖/字体/modlens 环境自检
│   ├── validate_skill.py           ← SKILL.md frontmatter 自检
│   └── README.md                   ← 依赖/版本/运行方式/来源与改动说明
├── tools/
│   └── audit_series.py             ← 包内一键自审（frontmatter/结构/引用/痕迹/py_compile）
└── examples/医学设计学综述案例/     ← worked example：口径答案/图表配置/示例域脚本
```

## 使用方法

### 给 AI

1. 把整个 `cn-review-writing-skill/` 拷入工作区（脚本随系列携带；命令统一用
   `cn-review-writing-skill/scripts/…` 前缀，见总纲 §六）；只拷贝单个子技能时**必须连同系列根
   scripts/ 一起拷贝**，否则命令断链；
2. AI 按任务自动匹配子技能（各 SKILL.md 的 description 含触发词），或按总纲 §四决策表选择；
3. 按 SKILL.md 的"步骤"执行，每步过"核验点"，最终过"质量门与验收"。

### 给人类

```bash
cd 你的工作区
python3 cn-review-writing-skill/scripts/check_env.py
python3 cn-review-writing-skill/scripts/generic_stats.py --input 文献清单.tsv \
  --domain 你的领域 --report-out analysis_output/报告1_全景统计分析.md
python3 cn-review-writing-skill/scripts/make_charts.py --config charts_config.json --out-dir charts
python3 cn-review-writing-skill/scripts/format_docx.py 综述.md 综述.docx charts
```
依赖：python-docx 1.2.0、matplotlib、中文字体（黑体）；jieba/pypdf/PyMuPDF/modlens 可选。
详见 `scripts/README.md` 与 `docs/QUICKSTART.md`。

## 质量承诺（这套方法为什么可信）

- 每个阶段都有**独立审核门**，审核用快模型、与被审方不同源；
- 审核意见**编号化**（位置/问题/改法/严重度/预期数字），修订方逐条闭环、附可复算复核证据；
- 数据复核手段：独立复算、NFKC 折叠、原文断言抽查、结构化数据全量机械比对、交叉口径核对；
- 成品承诺**无内部痕迹**：文本区正则扫描 + 图内文字逐张 OCR 双重把关；
- 全系列自审一键跑：`python3 cn-review-writing-skill/tools/audit_series.py`（期望 ERROR=0；
  不传参数默认自审本包根，自审指南见 `docs/AUDIT.md`）。

## 注意事项

- 本系列是**方法模板**：examples/ 中的 1041 篇、47 篇等数字是案例数据，换领域必须重算；
- 制图默认候选黑体（Hiragino/Noto CJK/SimHei…），本机都没有时 `--font-path` 指定字体文件；
- 未包含任何密钥、令牌或个人账户信息；MIT 许可（LICENSE）。
