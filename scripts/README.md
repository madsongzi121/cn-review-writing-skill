# scripts/ 说明（cn-review-writing-skill 通用脚本包）

本目录收纳"学术多智能体流水线"技能系列的**领域无关**可运行脚本。所有脚本均可独立运行、
不依赖密钥或私有环境；输出路径全部参数化或相对当前工作目录，无绝对路径写死。

## 文件清单与用途

| 文件 | 用途 | 关键参数 |
|---|---|---|
| `generic_stats.py` | 领域无关文献全景统计：年份/来源/类型/主题聚类/词频，输出 Markdown 报告 + 统计 JSON | `--input`（TSV/CSV/JSON/知网式清单）、`--domain`、`--report-out`、`--stats-out`、`--expected-count`、`--theme-terms`、`--keywords`、`--core-sources`、`--no-jieba` |
| `make_charts.py` | JSON 契约制图：bar/hbar/donut/hstack/pair 五类，多图批量输出 150 dpi PNG | `--config`、`--out-dir`（默认 charts/）、`--dpi`、`--font`、`--font-path` |
| `format_docx.py` | Markdown 综述 → 规范 Word（A4/三线表/[n] 上标/图 14.6cm/悬挂缩进/compatMode 15） | `综述.md 综述.docx [图目录…]`（图目录可选，默认 md 同目录 charts/、analysis_output/charts/） |
| `check_env.py` | 环境自检：python-docx/matplotlib/jieba/pypdf/PyMuPDF/中文字体/modlens | 无参数，退出码 0=关键依赖就绪 |
| `validate_skill.py` | 校验 SKILL.md frontmatter（name kebab-case、description 存在且 ≤500 字符） | `SKILL.md` 路径 |

## 依赖与版本

| 依赖 | 用途 | 参考版本 | 安装 |
|---|---|---|---|
| python-docx | format_docx.py | 1.2.0 | `pip install python-docx==1.2.0` |
| matplotlib | make_charts.py | 3.9.x | `pip install matplotlib` |
| jieba | generic_stats.py 词频小节（可选） | 0.42.1 | `pip install jieba==0.42.1` |
| pypdf / PyMuPDF | 前置文献采集与 PDF 转换管线 | 6.x / 1.26.x | `pip install pypdf PyMuPDF` |
| 中文字体 | 制图必备（黑体） | — | 本机无候选黑体时用 `--font-path` 指定字体文件 |
| modlens | 图表视觉核验与 docx 嵌入图 OCR（可选） | — | 配置后 `npx @liustack/modlens doctor` 检查 |

环境就绪检查：在 `scripts/` 目录下运行 `python3 check_env.py`（退出码 0 = 关键依赖就绪）。

## 运行方式（相对你的工作区，命令基准见总纲 §六）

```bash
# 1) 全景统计（输入 schema 见 docs/DATA_SCHEMA.md §1；领域词表三件套可选注入）
python3 cn-review-writing-skill/scripts/generic_stats.py \
  --input 文献清单.tsv --domain 智慧农业 \
  --theme-terms themes.json --keywords keywords.json --core-sources core.json \
  --expected-count 1000 \
  --report-out analysis_output/报告1_全景统计分析.md \
  --stats-out analysis_output/全景统计.json

# 2) 制图（契约见 docs/DATA_SCHEMA.md §4；示例配置在 examples/医学设计学综述案例/）
python3 cn-review-writing-skill/scripts/make_charts.py \
  --config charts_config.json --out-dir charts

# 3) 排版（图目录可作第三参数；默认兜底链：md 同目录 charts/ → analysis_output/charts/ → 当前目录 charts/）
python3 cn-review-writing-skill/scripts/format_docx.py 综述.md 综述.docx charts

# 4) 技能自检
python3 cn-review-writing-skill/scripts/validate_skill.py cn-review-writing-skill/SKILL.md
```

## 与原工作区的差异（透明度说明）

本脚本包由一次真实项目（医学×设计学综述）的脚本重构而来：

- `generic_stats.py`：**新撰写**（领域无关版）。原全景统计脚本为知网专用，已移入
  `examples/医学设计学综述案例/panorama_stats_cnki.py` 保留作示例域脚本；
- `make_charts.py`：**重写为 JSON 契约驱动**（bar/hbar/donut/hstack/pair 五类图元，
  字体/输出目录/Dpi 参数化）。原数据写死版移入 `examples/医学设计学综述案例/make_charts_cnki.py`；
- `format_docx.py`：在原脚本基础上仅做**路径可移植性**改造——删除系统临时目录硬编码，
  图目录兜底链改为 md 同目录 charts/ → analysis_output/charts/ → 当前目录 charts/，
  并支持命令行显式图目录参数；其余排版逻辑（三线表/上标/页码域/compatMode 15）逐行未动；
- `check_env.py` / `validate_skill.py`：与本系列同源，未改动；
- 图内脚注纪律：任何进入图内的文字只写数据口径，严禁文件名/角色名/任务编号（见技能 02/06）。

## 无内部痕迹约定

脚本是**方法工具**而非最终交付物；但任何会进入成品文本的字符串（图内脚注、报告标题、
数据来源行）必须保持中性——不含文件名、不含角色/任务编号、不含"（修订后，…）"字样。
生成后按技能 06 的残留模式清单自扫，或直接跑 `cn-review-writing-skill/tools/audit_series.py`（包内一键自审）。
