# 5 分钟上手（QUICKSTART）

> 前提：已把整个 `cn-review-writing-skill/` 目录拷入你的工作区根（路径基准约定见总纲 §六）。
> 想先弄清楚"我要做什么、用什么数据、出什么成果"，先看 `docs/ONBOARDING.md` 的选题引导（3 分钟），
> 得到一张"调研主题卡"再回来跑下面的命令。

## 第 0 步：环境自检（30 秒）

```bash
python3 cn-review-writing-skill/scripts/check_env.py
```
缺什么装什么（python-docx 1.2.0、matplotlib、pypdf、PyMuPDF；jieba 可选）。
本机没有 SimHei/Noto CJK 等黑体时，制图加 `--font-path` 指定字体文件。

## 第 1 步：文献清单 → 全景统计（1 分钟）

把文献清单整理成 TSV（表头：题名/期刊来源/发表时间/类型/是否核心，见 docs/DATA_SCHEMA.md）：

```bash
python3 cn-review-writing-skill/scripts/generic_stats.py \
  --input 文献清单.tsv --domain 智慧农业 \
  --report-out analysis_output/报告1_全景统计分析.md \
  --stats-out analysis_output/全景统计.json
```
可选：`--theme-terms themes.json --keywords keywords.json --core-sources core.json` 注入领域词表；
`--expected-count 200` 校验条目数。

## 第 2 步：统计图（1 分钟）

按 docs/DATA_SCHEMA.md §4 写一份 charts_config.json（示例：
`examples/医学设计学综述案例/charts_config.json`）：

```bash
python3 cn-review-writing-skill/scripts/make_charts.py \
  --config charts_config.json --out-dir charts
```
每张图照技能 02 做视觉核验（全图/裁切放大/像素级 bBox，modlens 可用时逐张读图）。

## 第 3 步：综述写作与排版（2 分钟）

按技能 03 写综述 MD（引用 `【#NN】`、插图 `【插图 chart_0X】` 占位、`**摘要**/**关键词**`），
然后一键排版：

```bash
python3 cn-review-writing-skill/scripts/format_docx.py 综述.md 综述.docx charts
```
（第三个参数为图目录；不传则自动找 综述.md 同目录 charts/、analysis_output/charts/。）

## 第 4 步：质量门（30 秒）

- 内容：技能 04 六项清单（客观性/数据复算+NFKC/引用完整性/结构图位/重复检测/字数）；
- 格式：技能 06 六项核验（页面/字体/三线表/嵌入图 md5/上标/残留扫描 + 图内 OCR）；
- 全系列自审：`python3 cn-review-writing-skill/tools/audit_series.py`（期望 ERROR=0；指南见 docs/AUDIT.md）。

## 下一步

- 要组多智能体团队分工：`docs/ORCHESTRATION.md`（两队角色 + 任务 DAG + 审核门模板）；
- 换了领域/换了文献库/只要部分产出：`docs/FAQ.md`；
- 医学×设计学的完整成品案例（数据口径、编码答案、图表配置、成品结构）：`examples/医学设计学综述案例/`。
