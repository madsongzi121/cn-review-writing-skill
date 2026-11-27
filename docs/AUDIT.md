# 系列技能 · 自审指南（AUDIT）

本指南说明如何**不依赖编写/审核者**，独立复核本技能包（总纲 + 6 子技能 + scripts/ +
docs/ + examples/）是否"方法固定到位、其他 AI 能直接加载复用、无内部痕迹"。
所有检查用包内工具即可完成，无需外部依赖。

> 配套一键脚本：`cn-review-writing-skill/tools/audit_series.py`（纯标准库）。

## 1. 一键客观自检（2 分钟）

在终端执行（`<repo-root>` 替换为你的实际目录）：

```bash
cd <repo-root>

# A. 全套客观检查（frontmatter/六段结构/脚本引用存在性/内部痕迹/py_compile）
#    不传参数默认自审本包根；也可显式传技能根目录
python3 cn-review-writing-skill/tools/audit_series.py
python3 cn-review-writing-skill/tools/audit_series.py cn-review-writing-skill

# B. 逐个 SKILL.md 的规范校验（validate_skill.py 仅接受单文件参数，用循环逐文件执行）
find cn-review-writing-skill -name SKILL.md | while read f; do \
  python3 cn-review-writing-skill/scripts/validate_skill.py "$f" || echo "FAIL $f"; \
done

# C. 内部痕迹手工兜底（应 0 命中；模式写成不匹配自身的形式）
grep -rnE '/Users[/]|github_pat_[A-Za-z0-9_]+|analyst-[0-9]|glm[-]audit|ds[-]audit|修订后[，,][[:space:]]*t[0-9]' cn-review-writing-skill || echo "干净"
```

判定口径：A 退出码 0（无 ERROR）；B 逐文件 Exit 0；C 无输出。WARN 仅提示。

## 2. 人工抽检点（建议 10 分钟）

1. **总纲** `cn-review-writing-skill/SKILL.md`：流程图是否完整（选题引导→数据分析→图表→写作→
   评审→排版→格式审核→修订复审闭环）；"每阶段审核门、不通过→按编号意见修订→复审"机制；
   双队角色与模型分工建议；
2. **子技能 ×6**（skills/01~06）：frontmatter `name` kebab-case、`description` 含触发词；
   正文六段齐全（目标/何时用/前置条件/步骤/质量门/踩坑）；步骤"照做即可"——
   命令用 `cn-review-writing-skill/scripts/…` 前缀，按总纲 §六路径基准能跑通；
3. **脚本一致性**：`scripts/README.md` 与 scripts/ 实际文件一致；generic_stats/make_charts/
   format_docx 均有可运行入口；`python3 cn-review-writing-skill/scripts/check_env.py` 结果与
   scripts/README 依赖表一致；
4. **契约一致性**：`docs/DATA_SCHEMA.md` 的参数与脚本 `--help` 输出一致；示例配置
   `examples/*/charts_config.json` 能被 make_charts.py 直接消费；
5. **数字与口径**：示例数字只应出现在 examples/；若 examples/ 的数字被改，
   对应更新 examples/ 内 README 与图表配置，不改内核文档。

## 3. 冷启动试跑（最强验证：证明"其他 AI 可加载复用"）

用一个**没有本会话上下文的 AI**（新开会话 / 子代理）做小任务：

| 试跑技能 | 冷启动小任务 | 通过标准 |
|---|---|---|
| 05 排版 Word | 把技能 05 的 SKILL.md 全文作为指令，提供一份含三线表/图占位的样例 md，要求输出 docx | 产出 docx 含真实 w:tbl、页码、无占位符残留 |
| 02 图表核验 | 按 02 SKILL.md 对一张 PNG 执行视觉核验流程（可用 modlens） | 输出结构化核验结论，命中"中文/遮挡/口径"检查点 |
| 01 数据编码 | 给 5 篇语料做维度编码小样 | 输出编码表结构符合该技能模板 |
| 04 对抗式评审 | 给一段"综述片段"按清单评审 | 输出位置/问题/改法/严重度意见清单 |

冷启动能照做 = 可加载性实证通过。

## 4. 发布前最后三项

1. 再跑一次第 1 节 A/B/C，确认 ERROR=0（WARN 建议同时为 0）；
2. 发布范围 = 本包整体（cn-review-writing-skill/ 全部内容），不包含工作区的分析产物/语料等内部文件；
3. 若曾在对话中暴露任何 token，发布前先重新生成；许可证见根目录 LICENSE（MIT）。
