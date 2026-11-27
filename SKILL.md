---
name: cn-review-writing-skill
description: CN综述写作skill / CN Review Writing Skill（领域无关的学术多智能体综述流水线总纲）：A 数据分析队（全景统计/维度编码/方法深挖/产出成熟度/制图/数据审核/图表核验）+ B 论文撰写队（4 写手分章/内容整合/内容评审/Word 排版/格式审核）双队 DAG 与审核门闭环。触发词：CN综述写作、文献综述、文献计量、多智能体写作、维度编码、综述排版、CN review writing skill、literature review pipeline。
---

## 知网共享配件接入（2026-11-27）

主题卡之后、数据分析之前按需调用共享知网配件。已有清单可直接分析；取回 literature.json 后再统计与编码，不把题录当成全文证据。

先读 [统一调用与证据交接说明](shared/cnki-workflow.md)，按用户实际请求决定检索、全文或直接分析已有文献。



# CN综述写作skill / CN Review Writing Skill（学术多智能体综述流水线总纲）

## 一、目标

把"文献清单 → 数据结论 → 图表 → 综述 → Word 成品"的学术生产流程，固化为
**领域无关**、每阶段有**审核门**、审核不通过能**闭环修订**的多智能体流水线。
任何领域（医学/工科/商科/教育/农林…）的研究生把本目录拷入工作区即可使用：
1 个总纲 + 6 个子技能 + docs/（编排/上手/选题引导/FAQ/数据契约）+ scripts/（通用脚本包）
+ examples/（医学×设计学完整案例，仅作参考）+ LICENSE（MIT）。

## 二、何时用（触发词）

- 全流程：文献综述/研究现状类长文，从文献清单到 Word 成稿（触发词：文献综述、文献计量、多智能体写作）；
- 分段使用：全景统计 / 维度编码 / 制图 / 写作 / 评审 / 排版 / 格式审核（各子技能有专属触发词，见决策表）；
- 组队编排：多智能体任务 DAG、审核门、模型分工（docs/ORCHESTRATION.md）。

## 三、前置条件

- 目录布局：把整个 `cn-review-writing-skill/` 拷入工作区根（命令路径基准见 §六）；
- 数据：一份文献清单（TSV/CSV/JSON 或知网式六列 Markdown，schema 见 docs/DATA_SCHEMA.md）；
- 主题卡：先完成选题引导（docs/ONBOARDING.md，6 个问题），**用户确认后再组队开工**；
- 环境：`python3 cn-review-writing-skill/scripts/check_env.py` 自检（python-docx 1.2.0、matplotlib、
  中文字体；jieba/pypdf/PyMuPDF 可选）。

## 四、步骤（全流程六阶段 + 子技能决策表）

```
[0 选题引导] ONBOARDING 6 问 → 调研主题卡 → 用户确认（不确认不开工）
      │
[1 数据分析] A 数据分析队（8 角色，DAG 见 docs/ORCHESTRATION.md）
      │   全景统计 → 维度编码(六维模板) → 方法深挖 → 产出成熟度
      │   → 数据审核(门①) → 数据修订 → 制图 → 图表核验(门②) → 图表修订
      ▼
[2 图表]    选图理由先行 → JSON 契约制图 → modlens 视觉核验三板斧
      ▼
[3 写作]    B 论文撰写队（8 角色）分章并行 → 内容整合 → 内容评审(门③) → 内容修订
      ▼
[4 排版]    MD → format_docx.py → 规范 Word（A4/三线表/[n] 上标/图注/页码）
      ▼
[5 格式审核] 格式审核(门④) → 修复链（图重绘/措辞/重排）→ 格式复审 → 交付
```

### 子技能决策表

| 你的需求 | 用 |
|---|---|
| 文献清单 → 年份/来源/类型/词频/主题聚类统计 | `skills/01-文献全景统计与维度编码`（A 部分） |
| 精读样本多维标注（六维模板 + 信度校准） | 01（B 部分） |
| 统计结论 → 论文配图 + 视觉核验 | `skills/02-统计图表生成与视觉核验` |
| 综述分章写作 + 整合（[n] 编号/参考文献/摘要） | `skills/03-多智能体学术综述写作` |
| 排版前内容评审（六项清单） | `skills/04-对抗式内容评审` |
| MD → 规范 Word 排版 | `skills/05-学术综述排版Word` |
| DOCX 格式核验 + 无内部痕迹 + 复审 | `skills/06-格式与成品审核` |
| 只做部分（仅数据报告/已有文献库切入/仅排版） | docs/ONBOARDING.md 分工决策矩阵 |

## 五、质量门与验收（每阶段审核门机制，贯穿全系列）

1. **审核是 work 型任务，判定写在输出文本**：审核员输出
   `总体判定：通过 / 不通过（需修订）` + 编号化意见清单；不把审核任务标失败，
   也**不因不通过阻塞流水线**——下一阶段修订任务按意见逐条落实。
2. **编号化意见是闭环骨架**：每条含【编号/位置/问题/修改建议/严重度】，数据类意见必须给
   **预期数字**，清单末尾给**修订顺序建议**。
3. **修订方逐条闭环四列**：每条意见 → 是否落实 → 具体改动 → 复核证据（可复算：
   grep 次数、脚本比对 0 不一致、复算数字相符）。
4. **轻量复审代替全面重审**：小改动抽查关键点放行；大改动只查修复点 + 抽检。
5. **联动修订**：一处口径变更同步所有派生处（主表/分表/结构化数据/交叉统计/图表/正文派生数字），
   并列出"不受影响项"。
6. **审核独立性三原则**：独立复算（不复用被审方中间产物）、换模型审核（防同源盲点）、
   证据与判定分离。
7. **复核工具纪律**：中文数字核验先 NFKC 折叠；图表用 modlens 全图/裁切放大/像素 bBox；
   成品无内部痕迹（文本区正则 + 图内文字逐张 OCR，清单见技能 06）。

## 六、快速开始（命令路径基准）

**路径基准（全系列唯一约定）**：整个 `cn-review-writing-skill/` 目录拷入工作区根，脚本一律
`cn-review-writing-skill/scripts/…` 前缀；`scripts/` 单独放项目根则去前缀；只拷贝单个子技能
必须**连同系列根 scripts/ 一起拷贝**。

```bash
python3 cn-review-writing-skill/scripts/check_env.py                                  # 0 环境
python3 cn-review-writing-skill/scripts/generic_stats.py --input 文献清单.tsv \
  --domain 你的领域 --report-out analysis_output/报告1_全景统计分析.md          # 1 统计
python3 cn-review-writing-skill/scripts/make_charts.py \
  --config charts_config.json --out-dir charts                                 # 2 制图
python3 cn-review-writing-skill/scripts/format_docx.py 综述.md 综述.docx charts       # 4 排版
python3 cn-review-writing-skill/tools/audit_series.py                                   # 5 全系列自审（包内一键）
```
5 分钟完整上手见 docs/QUICKSTART.md；两队编排模板见 docs/ORCHESTRATION.md。

## 七、双队结构与模型分工（一眼懂）

**A 数据分析队（8 角色）**：统计员·全景统计 / 编码员·维度编码 / 方法员·方法深挖 /
产出员·产出成熟度 / 制图员 / 数据审核员 / 数据修订员 / 图表审核员——
把文献变成可审计的数据结论（任务 DAG：9 任务，2 处审核门）。

**B 论文撰写队（8 角色）**：写手×4·分章写作 / 内容整合员·整合+修订 / 内容评审员·对抗式评审 /
排版员 / 格式审核员——把数据结论变成综述成品（任务 DAG：13 任务，2 处审核门）。

| 任务类型 | 推荐模型 | 可替换 |
|---|---|---|
| 写作/编码/修订/排版/制图 | 强推理模型 + 推理 max（如 DeepSeek pro） | 任一长文能力强模型 |
| 审核/复核 | 快模型 + 推理 max（如 DeepSeek flash） | 任一便宜快模型 |
| 视觉核验 | modlens 桥梁（无视觉模型时） | 有视觉能力的模型直接读图 |

审核与被审方**必须不同模型**（独立视角防自我背书）；预算紧时审核可降档，但"独立复算"不可省。
角色 execution prompt 模板、DAG 依赖表、审核门设置、运维要点：docs/ORCHESTRATION.md。

## 八、踩坑与注意事项

1. **领域耦合是最大隐患**：流程正文严禁写死病种/产品/数据库；领域词表、核心刊口径、
   维度取值全部通过配置注入（docs/DATA_SCHEMA.md）；示例数字只允许出现在 examples/；
2. **中间产物易丢**：临时目录会被系统清理，可复算脚本 + 源清单必须留在工作区；
3. **判据写一套、执行做一套是最高危错误**：编码判据成文 + 预期数字先行 + 约 10 篇预编码校准；
4. **图内文字是残留扫描盲区**：图内脚注只写数据口径，严禁文件名/角色名/任务编号；
5. **模板 ≠ 答案**：examples/ 的 1041 篇、47 篇等数字是案例数据，换领域必须重算，不得照抄；
6. 交付前必过：audit_series.py ERROR=0、validate_skill 全过、无个人路径/无密钥/无内部痕迹。

## 九、目录结构

```
cn-review-writing-skill/
├── SKILL.md / README.md / LICENSE
├── docs/      ONBOARDING(选题引导) · ORCHESTRATION(两队编排) · QUICKSTART(5分钟) ·
│              FAQ · DATA_SCHEMA(数据契约)
├── skills/    01 文献全景统计与维度编码 · 02 统计图表生成与视觉核验 ·
│              03 多智能体学术综述写作 · 04 对抗式内容评审 ·
│              05 学术综述排版Word · 06 格式与成品审核
├── scripts/   generic_stats.py · make_charts.py · format_docx.py ·
│              check_env.py · validate_skill.py · README
├── tools/     audit_series.py（包内一键自审，ERROR=0 为发布门槛）
└── examples/  医学设计学综述案例（worked example：口径答案/图表配置/示例域脚本）
```
