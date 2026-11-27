---
name: word-academic-layout
description: 领域无关的 Markdown 综述转规范毕业论文风格 Word（format_docx.py）：A4 21.0×29.7cm 与页边距 2.54/3.17cm、页脚居中 PAGE 域、黑体宋体字号分级（题名三号/章四号/正文小四）、文内 [n] 引用转上标（参考文献区不转）、Markdown 表转真实三线表 w:tbl（1.5pt/0.75pt、tblHeader、cantSplit）、【插图 chart_0X】替换为 14.6cm 等比 PNG、图与图注 keepNext 防割裂、参考文献悬挂缩进 2 字符、compatibilityMode 15 修复；图目录相对化（md 同目录 charts/ 兜底链，无 /tmp 硬编码）。含输入 Markdown 语法约定、运行命令与核验点。触发词：综述排版、Word 排版、docx 生成、三线表、参考文献格式、论文排版、format docx、python-docx layout。
---

# 05 学术综述排版 Word

## 目标

把符合约定语法的综述 Markdown 一键转成**规范毕业论文风格** Word：
页面/字号分级/三线表/[n] 上标/图注/参考文献全部符合规范，Word 打开无"兼容性模式"提示。

## 何时用

- 综述 MD 定稿（内容评审通过）后，需要交付 DOCX；
- 需要"三线表 + 上标引用 + 悬挂缩进参考文献"的规范化论文/报告排版；
- 需要可重复、可审计的排版（重跑脚本即重新生成）。

## 前置条件

- 输入 MD 符合语法约定（见下）；图表 PNG 已就绪（150 dpi，来自技能 02）；
- 环境：python3 + python-docx（1.2.0）；`python3 cn-review-writing-skill/scripts/check_env.py`；
- 命令路径约定：以"把整个 `cn-review-writing-skill/` 目录拷入工作区根"为前提，脚本一律用
  `cn-review-writing-skill/scripts/` 前缀；若你把 `scripts/` 单独放到项目根，则去掉该前缀；
- 脚本：`cn-review-writing-skill/scripts/format_docx.py`（模板可直接用）。

## 输入 Markdown 语法约定（写稿时就遵守）

| MD 写法 | 排版结果 |
|---|---|
| 首行 `# 题名` | 黑体三号 16pt 加粗居中 |
| `## ——副标题` | 宋体小四 12pt 居中 |
| `## 章标题` / `### 节标题` / `#### 小节标题` | 黑体四号 14pt 加粗居中 / 黑体小四 12pt 加粗 / 宋体小四 12pt 加粗 |
| `**摘要**：…` / `**关键词**：…` | 标签加粗段 |
| `**图N 题名**说明文字` 行（图注在图下方）/ `**表N 题名**` 行（表题在表上方） | 题名加粗+说明常规，居中 |
| `【插图 chart_0X】` 单独成段 | 替换为对应 PNG，宽 14.6cm 等比缩放 |
| Markdown 表格（表头首格可命中预设列宽） | 真实三线表 w:tbl |
| `注：…` 行 | 表注宋体小五 9pt |
| 正文内 `[n]`、`[n,m]` | 转上标（vertAlign superscript） |
| `[1] 著录…` 开头的参考文献区 | 不转上标；悬挂缩进 2 字符、宋体五号 10.5pt、1.25 倍行距 |

## 步骤

1. **运行排版**（图目录兜底链：md 同目录 charts/ → analysis_output/charts/ → 当前目录 charts/，
   也可作第三个参数显式指定）：

   ```bash
   python3 cn-review-writing-skill/scripts/format_docx.py 综述_xxx.md 综述_xxx.docx [图目录…]
   ```

2. **核验点（逐项对照脚本行为）**：
   - 页面：A4 21.0×29.7cm、上下 2.54cm 左右 3.17cm、页脚居中 PAGE 域页码；
   - 字体：正文宋体小四 12pt、两端对齐、1.5 倍行距、首行缩进 2 字符（firstLineChars=200）；
     西文/数字 Times New Roman（rFonts ascii/hAnsi/eastAsia 三分设——**中文字体必须设 eastAsia**）；
   - 三线表：顶/底线 1.5pt、表头下栏目线 0.75pt、无竖线；表头 tblHeader 跨页重复、
     全部行 cantSplit 禁跨页拆分；表题 keepNext；
   - 图：每张占位对应 1 张 w:drawing 宽 14.60cm、等比缩放不变形；图段与图注
     keep_with_next + keep_together；缺图时打印 `[缺图：chart_X.png]` 提示（不得静默跳过）；
   - 参考文献：悬挂缩进（left_indent 0.74cm + first_line_indent -0.74cm）；
   - settings.xml：`compatibilityMode = 15`（显式写入——python-docx 默认模板是 14，
     Word 打开会显示"兼容性模式"）。
3. **冒烟**：重新解析产物（题名/摘要/关键词/章节/参考文献条数正确），
   再用 `unzip -p 综述.docx word/document.xml` 抽检上标/表格/页码域是否存在。
4. **修复与重排**：任何内容改动（图重绘、措辞修改）→ 改 MD/图后**重跑脚本重新生成**，
   禁止手改 DOCX；重跑后嵌入图 md5 必须与新 PNG 一致。

## 质量门与验收

- 交给格式审核（技能 06）：页面/字体字号行距/三线表/图结构/上标/残留扫描六项全过；
- 若需更换内容口径：重生成图 → 重跑排版 → 复验嵌入图 md5 → 重跑格式核验脚本。

## 踩坑与注意事项

1. **python-docx 默认模板 compatMode=14**，必须显式写 settings.xml 为 15；
2. **中文字体必须设 eastAsia**，只设 font.name 会让中文回落西文字体；
3. **图目录用相对兜底链**（md 同目录 charts/ → analysis_output/charts/ → 当前目录 charts/），
   防临时目录清理后缺图，也保证换机器可复现；
4. **[n] 上标只转正文**，参考文献区条目开头的 [n] 不得转上标（用"参考文献区"状态区分）；
5. 表格列宽按表头首格预设匹配（合计 ≤14.6cm 版心宽），否则等分；
6. 图宽固定 14.6cm（版心宽），高按原图等比——确保源图 DPI/尺寸稳定，版式才可复现。
