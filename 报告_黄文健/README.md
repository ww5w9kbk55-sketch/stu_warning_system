# 黄文健 · 主线 C 期末论文工作区

本目录是**独立于组员 B 线综述报告**的新论文工作区。**人工评估已完成**：3 位评审 × 20 题 × B/C 两份回答，共 120 条评分；最终版已生成，不再使用“初稿/待填”占位。

## 文件清单

| 文件 | 说明 |
| --- | --- |
| `202425710213_黄文健_面向低资源学业预警的可验证检索增强推理系统.docx/.pdf` | **最终版**：18 页，6 表 5 图，7885 个汉字；含表 6 与图 5 人工盲评结果 |
| `human_eval/` | 3 份已填盲评表、答案键、抽样清单、`summary.json`、`summary.md`、`fig_human_eval.png` |
| `figures/fig_architecture.png` | 图 1 系统总体架构 |
| `figures/ui_ask.png` / `ui_runs.png` | 图 2、图 3 系统界面截图 |
| `figures/fig_latency.png` | 图 4 时延与吞吐 |
| `system_benchmark.json` | B / C 未优化 / C 优化后的同轮次时延 |
| `latency_benchmark.json` | 冷启动、B/C 时延、4424 人判级耗时 |
| `optimization_benchmark.json` | 词项缓存前后输出逐位一致 + 加速比 |
| `patches/term_cache.patch` | 词项缓存优化补丁，可 `git apply` 到 `retrieve/rerank.py` |
| `tools/` | 基准、制图、人工评估生成/汇总、论文构建脚本 |

## 人工评估结果（已完成）

三份盲评表已收齐：120 条评分、20 题、3 位评审。结果由 `tools/analyze_human_eval.py` 汇总，最终版已写入表 6 和图 5。

| 维度 | B 单语 | C 全框架 | C−B（95% CI） |
| --- | --- | --- | --- |
| 正确性（1–5） | 3.70 | 4.15 | +0.45（−0.18, 1.15） |
| 引用支撑（1–5） | 3.93 | 4.22 | +0.28（−0.27, 0.87） |
| 可信度（1–5） | 3.83 | 4.13 | +0.30（−0.32, 0.95） |
| 正确率（≥4） | 0.60 | 0.75 | +0.15 |
| Fleiss κ（二值正确性） | 1.00 | 1.00 | — |

分题型平均分：C 在 F 类反事实题上明显更高（5.00 vs 2.00），B 在 C 类（4.25 vs 3.61）和 D 类（2.15 vs 1.30）上更高；A/B/E 均为 5.00。总体上 C 三维均分略高，但 20 题样本的置信区间跨 0，差异不显著。

复现：

```powershell
cd "D:\Genshin Impact\人工智能期末论文\报告_黄文健"
python tools\analyze_human_eval.py
python tools\build_report_docx.py
```

`analyze_human_eval.py` 需要 pandas / numpy / openpyxl / matplotlib；`build_report_docx.py` 需要 python-docx。若缺包，先 `pip install`。

## 复现论文中的新实验

```powershell
cd "D:\Genshin Impact\人工智能期末论文\student_warning_system"

# 冷启动 + B/C 单题时延 + 4424 人判级
python "..\报告_黄文健\tools\benchmark_latency.py"

# B / C 未优化 / C 优化后（同轮次）
python "..\报告_黄文健\tools\benchmark_system.py"

# 输出逐位一致 + 加速比
python "..\报告_黄文健\tools\benchmark_optimization.py"

# 图 1、图 4
cd "..\报告_黄文健"
python tools\make_architecture_v2.py
python tools\make_figures.py

# 重新生成论文 docx
python tools\build_report_docx.py
```

> 说明：`make_architecture_v2.py` 只生成图 1 架构图；`make_figures.py` 只生成图 4 时延图。

## 与组员报告的区别

- 组员：主线 B，四代范式综述 + 实证并表，21 页，8479 汉字。
- 本报告：主线 C，系统需求—架构—模块—系统评测—人工盲评，18 页，7885 汉字（最终含人工评估版）。
- 本文没有复用组员的 framework.svg、15 行并表或结论；主图换成系统架构与界面，主表换成功能验收/时延/人工评估。
- 文本重合检查：正文 20 字 shingles 的 Jaccard 约 0.47%（30 字约 0.17%）；把参考文献一起算约 2.25%，最长重合来自共同参考文献条目，不是正文论证。

## GitHub 与提交

- 个人 GitHub（fork 小组仓库）：<https://github.com/ww5w9kbk55-sketch/stu_warning_system>
- 论文封面和参考文献 [14] 已指向上面的个人仓库链接。
- 本报告的个人优化补丁：`patches/term_cache.patch`。
- 最终提交文件名：`202425710213_黄文健_面向低资源学业预警的可验证检索增强推理系统.pdf`（同时保留 docx）。

## 60 秒 DEMO 视频（C 线版）

要求：真跑系统，不是 PPT 讲解；≤60 秒；用 mock 模式，不露 API Key。

| 时间 | 画面 | 口播 |
| --- | --- | --- |
| 0–4s | 系统标题 | “这是学业预警可验证检索增强推理系统，主线 C：系统实现与评测。” |
| 4–12s | 终端 `python -m selfcheck` 4/4、`python -m pytest -q` 12 passed | “规则、语料、题库、分类框架和 12 条回归全部通过。” |
| 12–20s | `/` 概览页：520 片段、420 题、4424 学生、八步流水线 | “系统基于 520 片段、420 题、4424 名学生的真实画像。” |
| 20–34s | `/ask` 选 C 全框架，提一个规则/画像问题，展示答案、引用、D-S 与校验分 | “答案带引用和证据判决，不是黑盒生成。” |
| 34–44s | `/runs` 七组指标表与 S/N 谱系基线 | “同一批题、同一指标，C 组 nDCG@5 0.949，B 组 0.716。” |
| 44–52s | `/desk` 工作台：五级分布、名单、个案卡 | “工作台按同一规则复算 4424 人，个案卡给出命中条款和处置建议。” |
| 52–60s | GitHub 仓库首页 / README | “代码、数据、论文和优化补丁都在这个仓库/提交包里。” |

> 报告的第 3.8 节和 4.4 节是 C 线新增的时延优化证据；如果视频时间够，可在 `/ask` 或终端补一句“问题级词项缓存使 C 组中位时延从 108.6ms 降到 26.8ms”。
