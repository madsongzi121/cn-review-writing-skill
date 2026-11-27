# 数据契约（DATA_SCHEMA）

本系列脚本之间、脚本与数据之间的接口约定。全部面向 UTF-8 文本文件，无二进制私有格式。

## 1. 文献清单（generic_stats.py 的输入）

三种等价格式任选其一：

### 1.1 TSV / CSV（推荐，最通用）

- 首行为表头，必需列（中文名或英文名均可）：`题名|title`、`期刊来源|source`、
  `发表时间|date`、`类型|type`；可选列：`是否核心|core`。
- `date` 取前 4 位作为年份；`core` 非空即视为核心标记。

报告首行"数据来源"默认输出中性口径句（`{domain}文献目录统计`）；需要写明检索库/检索词/
时间窗时用 `--source-note` 传入（脚本不会把输入文件名写进报告正文）。

```tsv
题名	期刊来源	发表时间	类型	是否核心
智能灌溉系统设计	农业工程学报	2023-05	期刊	是
基于机器视觉的除草机器人	农业机械学报	2025-11	期刊	是
```

### 1.2 JSON 数组

```json
[{"title": "…", "source": "…", "date": "2023-05", "type": "期刊", "core": true}]
```
也接受 `{"entries": […]}` 包装形式。

### 1.3 知网式六列 Markdown 表（示例域格式）

```
| # | 题名 | 期刊/来源 | 发表时间 | 类型 | 是否核心 |
| 1 | 智能灌溉系统设计 | 农业工程学报 | 2023-05 | 期刊 | 是 |
```

## 2. 领域适配文件（可选注入，全部 JSON）

| 参数 | 文件内容 | 作用 |
|---|---|---|
| `--theme-terms` | `{"主题A": ["词1","词2"], "主题B": […]}` | 题名主题聚类（按题名去重、一篇可命中多主题） |
| `--keywords` | `["词1","词2",…]` | 题名关键词 Top30 计数（按条去重） |
| `--core-sources` | `{"期刊A": "北大核心", "期刊B": "CSSCI"}` | 核心来源统计与筛选参考 |
| `--stopwords` | 一行一词的文本文件 | jieba 词频的停用词 |

不提供则自动跳过对应小节；jieba 未安装或 `--no-jieba` 时自动跳过词频小节。

## 3. 统计输出 JSON（generic_stats.py 的产出 → 制图/写作的取数源）

```json
{
  "total": 4,
  "yearDistribution": {"2023": 2, "2024": 1, "2025": 1},
  "typeDistribution": {"期刊": 3, "硕士": 1},
  "sourceTop20": [["农业工程学报", 1]],
  "sourceCount": 4,
  "themeClusters": {"智慧农业": 2},
  "keywordTop30": [["机器人", 2]],
  "coreSources": [["农业工程学报", 1]]
}
```
可选小节（themeClusters/keywordTop30/coreSources）仅在注入对应适配文件时出现。

## 4. 图表配置（make_charts.py 的输入）

```json
{
  "global": {"dpi": 150, "footnote_fontsize": 8.3},
  "charts": [
    {"file": "chart_01.png", "kind": "bar", "figsize": [12.4, 6.4],
     "title": "…", "xlabel": "年份", "ylabel": "篇数",
     "categories": ["2023","2024"], "values": [2, 2],
     "colors": ["#7FA9C9", "#C44E52"] 或 "#4C72B0",
     "value_labels": true, "value_label_texts": ["2（50%）", "2（50%）"],
     "ylim": [0, 5], "grid": "y",
     "annotations": [{"text": "…", "xy": [0.5, 2], "xytext": [0.3, 1.5],
                     "color": "#C44E52", "weight": "bold", "arrow": true,
                     "box": false, "fontsize": 10}],
     "footnote": "数据来源：……"}
  ]
}
```

图类（kind）：

| kind | 说明 | 关键字段 |
|---|---|---|
| `bar` | 柱状图 | categories/values/colors/value_labels/ylim/annotations |
| `hbar` | 水平条形图（列表第一项显示在最上方） | categories/values/colors/xlim/legend（[{label,color}]）/annotations |
| `donut` | 环形图 | slices（[{label,value,pct,color}]）/center/center_sub/legend（字符串数组） |
| `hstack` | 水平堆叠条形图 | categories/series（[{label,color,label_color,values}]）/total_labels/xlim/legend/annotations |
| `pair` | 左右双面板组合 | left/right（上述任一 kind 的 spec）/width_ratio/suptitle |

通用字段：`file`（输出文件名）、`figsize`、`title`/`suptitle`、`footnote`、`dpi`（global）。
运行参数：`--config`、`--out-dir`（默认 charts/）、`--dpi`、`--font`、`--font-path`。

**图内脚注纪律**：footnote 只写数据口径（如"数据来源：某领域文献全景统计（N 条）"），
严禁文件名、角色名、任务编号、"（修订后，…）"字样——图内文字是残留扫描的盲区（见技能 06）。

## 5. 示例配置

完整可跑的 6 图配置见 `examples/医学设计学综述案例/charts_config.json`；
同一案例的领域适配文件（主题词典/关键词表/核心来源表）写法见该案例 README。
