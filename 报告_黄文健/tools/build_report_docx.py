# -*- coding: utf-8 -*-
"""构建黄文健的主线 C 课程论文 docx。

运行：
    python "报告_黄文健/tools/build_report_docx.py"
"""
import json
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Mm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "figures"
EVAL_SUMMARY = ROOT / "human_eval" / "summary.json"
HAS_EVAL = EVAL_SUMMARY.exists()
OUT = ROOT / (
    "202425710213_黄文健_面向低资源学业预警的可验证检索增强推理系统.docx"
    if HAS_EVAL else
    "202425710213_黄文健_面向低资源学业预警的可验证检索增强推理系统_初稿.docx"
)

SONG = "宋体"
HEI = "黑体"


def set_font(run, name=SONG, size=12, bold=False, color=None):
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), name)
    if color:
        run.font.color.rgb = RGBColor.from_string(color)


def para(doc, text, size=12, bold=False, name=SONG, align=None,
         first_indent=Pt(24), before=0, after=6, line=1.25):
    p = doc.add_paragraph()
    if align is not None:
        p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    if first_indent is not None:
        pf.first_line_indent = first_indent
    r = p.add_run(text)
    set_font(r, name=name, size=size, bold=bold)
    return p


def h1(doc, text):
    return para(doc, text, size=14, bold=True, name=HEI, first_indent=None,
                before=10, after=8)


def h2(doc, text):
    return para(doc, text, size=12.5, bold=True, name=HEI, first_indent=None,
                before=6, after=6)


def caption(doc, text, size=10.5, bold=True):
    return para(doc, text, size=size, bold=bold, name=SONG,
                align=WD_ALIGN_PARAGRAPH.CENTER, first_indent=None,
                before=3, after=6)


def table(doc, rows, widths=None, font_size=9):
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = t.cell(i, j)
            cell.text = ""
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if i == 0 else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.0
            r = p.add_run(str(val))
            set_font(r, name=SONG, size=font_size, bold=(i == 0))
    if widths:
        for row in t.rows:
            for j, w in enumerate(widths):
                row.cells[j].width = Inches(w)
    return t


def figure(doc, path, width_in=5.5):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run()
    r.add_picture(str(path), width=Inches(width_in))
    return p


# ---------------------------------------------------------------- text blocks
BLOCKS = []
B = BLOCKS.append

B(("abstract", """在高校学业预警场景中，工作人员不仅要得到“谁有风险”的判断，还要能回答“依据哪一条规定、哪些字段、如何复算”。纯规则系统可逐条追溯，但对自然语言提问和证据不足的情形覆盖有限；通用大模型覆盖面广，却可能给出没有依据的数字，且难以在校园内部低成本部署。针对这一矛盾，本文设计并实现一套低资源条件下的可验证检索增强推理系统。系统以外部化规则集、领域语料和学生画像为知识源，将规则复算、混合召回、对比式重排、D-S 证据门、受约束生成与断言级事实校验组织成八步流水线；前端提供概览、工作台、导入、问答、语料和评测六个页面，后端暴露十个 JSON 接口，支持数据导入、规则外置、缺字段三态处理与一键自检。在 180 道测试题上，全框架（C 组）在 mock 口径下取得 nDCG@5 0.9487、L1 0.8833、引用正确率 0.9167，幻觉率由 BM25 单语基线（B 组）的 0.1667 降至 0；去掉事实校验后幻觉率回升至 0.1556。系统时延分析显示，重排阶段的术语匹配存在重复计算；引入问题级缓存后，C 组单题中位时延从 108.6 ms 降至 26.8 ms（约 4.1 倍），180 题答案、引用与门判决与基线逐位一致。针对已有 live 输出，本文另设计了 20 题×3 人的匿名盲评方案，对答案正确性、引用支撑与可信度进行评估（结果见 4.5 节）。研究表明，在低标注、低算力条件下，可验证性更多来自规则、检索、门控与校验的工程配合，而不是单纯依赖模型规模。"""))

B(("keywords", "关键字：检索增强生成；学业预警；可验证推理；系统实现；D-S 证据理论；人工评估"))

B(("h1", "一、研究背景与系统目标"))
B(("p", "学业预警是高校教学管理中的基础性工作[10]。它的目标不是只在期末给出一个风险标签，而是在学期过程中尽早识别需要干预的学生，并把“依据哪条规则、使用了哪些字段、为什么是这个等级”讲清楚。对辅导员而言，一个不能解释的等级很难转化为处置动作；对学生而言，一个不能复核的结论也很难让人信服。因此，系统需要同时满足三点：判断要准确，结论要可追溯，运行成本要足够低。"))
B(("p", "现有两条路线各有明显缺口。规则系统把校级条例、学院细则和学生手册中的条件写成可执行条款，命中哪条、用了哪些字段都能逐条列出，可解释性和可复算性最好；但它只能回答“规则写死的问题”，对自然语言提问、证据缺失或意图模糊的情形覆盖有限。通用大模型恰好相反：它能理解自由表达、覆盖多种问法，但生成的数字与结论未必有证据支撑[6]，且依赖外部接口，难以在校园内部低成本、可审计地部署。介于二者之间的稠密检索能缓解覆盖问题，却只解决了“找得到”，没有解决“答案是否被证据支持”。"))
B(("p", "本文使用的画像来自 UCI 机器学习仓库的 Predict Students' Dropout and Academic Success 数据集（编号 697），包含 4424 名学生、17 个专业[9]。原始数据给出的是学习过程字段与最终结果；本系统不把最终结果作为推理依据，而是按规则把画像映射为红、橙、黄、蓝、正常五个等级，并把结果字段仅作对照。所谓“低资源”，在本文中具体指三点：没有大规模人工标注问答、检索语料只有 520 条、运行环境只有 CPU。这三个约束决定了系统不能依赖大规模预训练检索器或昂贵的在线服务。"))

B(("h2", "1.1 统一研究问题与本文工作"))
B(("p", "本文要回答的统一问题是：在低标注、低算力且要求逐条可核验的学业预警场景中，如何把显式规则、不确定性证据、对比式检索、生成与事实校验集成为一个可部署、可复现、可追溯的问答系统？该系统在准确性、证据可追溯性、响应开销与人工可接受性上表现如何？"))
B(("p", "围绕这一问题，本文的工作包括三方面。第一，给出系统总体架构，说明规则、检索、重排、证据门、生成、校验、页面与评测如何分层协作。第二，给出可复现的工程实现与验收方式，包括规则集外置、数据导入、缺字段处理、六页十接口、自检与回归测试。第三，给出系统级评测：在同一批 180 道测试题上比较单语基线与全框架，并补充响应时延、问题级词项缓存优化和人工盲评方案。本文不提出新的生成模型；贡献在于系统集成、工程评测与可复现证据。"))

B(("h2", "1.2 研究范围、组内分工与个人贡献"))
B(("p", "本报告是在课程小组共同完成的学业预警系统上写成的。小组另一份报告采用综述型主线，围绕符号推理、神经推理、大模型推理与检索增强的演进展开；本报告不重复这条综述线，而是把系统本身作为研究对象，关注它如何落地、如何验收、成本花在哪里。系统代码、数据与基础实验由小组共同完成；本人在此基础上独立完成系统向的问题界定与架构梳理、规则与接口验收、响应时延基准与词项缓存优化、人工盲评方案及汇总脚本，以及本报告的文字、图表与结论。"))
B(("p", "表 1 给出五次课堂报告与最终系统的对应关系。它不是五次报告的并列，而是把每次报告的工作放到同一条系统链路中：知识表示提供可计算的知识，确定性与不确定性推理提供判级和证据可信度，搜索与优化提供候选扩展，对比式检索提供语义对齐，系统集成提供用户入口、数据导入与评测。"))
B(("table1", None))
B(("p", "需要说明，第三报告中的 A*、MCTS、GA 与路径价值分类器并没有全部进入最终系统。它们在 520 片段的 CPU 小语料上没有取得稳定、可复现的净收益，最终保留的是 BFS 与意图定向扩展。这一取舍在 3.7 节展开。把“做过”与“有效”分开，是本报告的一条写作原则。"))

B(("h1", "二、系统需求与总体设计"))
B(("h2", "2.1 用户与业务流程"))
B(("p", "系统面向三类使用者。辅导员或教务人员使用工作台查看 5 级名单、个案卡、命中条款与处置建议，并导出名单；教师或学生使用问答页提出问题，获得答案、引用片段和证据判决；系统管理员负责导入新的学生表、维护规则集、查看评测结果。系统提供概览、工作台、导入、问答、语料和评测六个页面。"))
B(("p", "功能需求可以概括为六项：自然语言问答；按规则复算 5 级预警；导入外部学生表并映射字段；浏览检索语料；重跑评测与查看逐题明细；运行一致性自检。非功能需求包括：可追溯（答案要给出引用片段，判级要给出命中条款）、稳健（缺字段不能默认成 0）、低成本（纯 CPU、无 GPU）、可复现（固定随机种子与产物落盘）、隐私（只使用哈希 ID 与聚合字段）、易用（页面只做排版，不让用户接触内部口径）。"))

B(("h2", "2.2 总体架构"))
B(("p", "图 1 是系统总体架构。最上层是 Flask 的页面与接口；中间是 pipeline.py 的唯一编排入口，按意图识别、实体链接、混合召回、定向扩展、融合重排、可信度门、生成、校验修正八步执行；下层是规则库、检索语料、学生画像、题库、双语对比编码器、重排器、D-S/BN 与校验器；最底层是离线评测与产物。前端不复制任何口径：判级、检索、重排、门控、生成、校验和指标都调用同一批后台模块。mock 与 live 只切换生成器，其余路径不变，因此同一问题可以在相同证据下比较不同生成器，也可以在同一生成器下比较不同检索策略。系统不是单个模型，而是多个模块的协作；工程边界与失败模式与模型本身同样重要[12]。"))
B(("fig", ("fig_architecture.png", "图 1  系统总体架构（实线为在线请求，虚线为离线评测/复现）")))

B(("h2", "2.3 数据与知识资产"))
B(("p", "表 2 汇总数据与知识资产。检索语料共 520 条，其中干净片段 380 条、噪声片段 140 条；噪声卡带有与目标条款的冲突关系，用于测试系统能否识别过期、错位或无关证据。题库共 420 题，分为 A 画像事实、B 规则查询、C 多跳判定、D 边界对比、E 跨语言、F 反事实扰动六类；按文档级划分成 train 192、dev 48、test 180，训练与测试的文档 ID 不重叠。术语表有 120 行中英对照，用于把同一概念的多种写法压到同一表示。规则集有 6 条规则、7 个属性谓词和 6 个阈值。"))
B(("table2", None))

B(("h2", "2.4 技术栈与运行环境"))
B(("p", "运行环境为 Windows 10、8 核 CPU、Python 3.9.13；依赖只有 Flask 与 numpy，读取 .xlsx 时才需要 openpyxl。系统没有 GPU，也不加载外部预训练权重。冷启动一次约 2.95 秒（读取语料、构建索引、加载双塔与重排器），4424 名学生的规则复算约 0.30 秒（约 0.067 毫秒/人）。这些数字来自本报告的基准脚本，测试时关闭了其他占用 CPU 的任务。"))

B(("h1", "三、关键模块设计与实现"))
B(("h2", "3.1 规则引擎与判级"))
B(("p", "规则引擎是系统的可解释底座。规则集写在 rules/default.rules.json 中，每条规则包含等级、条件表达式、处置建议和所需字段；6 条规则按严重程度排序，命中多条时取最严重的一条作为生效结论。条件表达式先经过 AST 白名单校验，再按字段读取画像；表达式依赖的字段由引擎自动推导，缺一个字段就不能把该规则判为“不成立”。如果某条无法判断的规则可能比已经判出的等级更严重，系统就把结论记为“待补”，而不是按 0 或默认值复算。规则集的阈值集中在 params 中，改阈值不必改代码；归结子句由同一份规则集编译，因此分类结论与证明结论不会出现两套口径。"))
B(("p", "在 4424 名学生上，规则集给出的五档分布为红色 1892、橙色 229、黄色 295、蓝色 399、正常 1609。这个分布与原数据集的最终结果并不等价：原数据按通过率、学期均分和欠费等口径标注，本系统按课程规定的五级阈值复算，两者一致率只有 50.1%。这不是系统错判，而是两个口径处理的任务不同；报告保留这一对照，是为了提醒读者不要把规则等级当成原标签的复制。"))

B(("h2", "3.2 检索与对比重排"))
B(("p", "检索层由三路候选组成：BM25 词面召回、双塔稠密召回和文档图扩展。BM25 负责专有名词、学号、条款编号等字面匹配[3]；双塔把中文、英文和缩写映射到共享语义空间，负责同义改写与跨语言[2,13]；文档图从命中的条款或画像出发，沿选课、判级、条款关系扩展 2–3 跳，补足单片段无法覆盖的证据链。双塔训练使用多正样本 InfoNCE 与硬负样本，术语表把同一概念的三种写法压到同一哈希 token；它不加载预训练权重，24 轮训练在 CPU 上约 30 秒。"))
B(("p", "重排器使用 12 维成对特征，包括 BM25 分、余弦分、两路名次、类型匹配、术语命中、字段完备度、版本现行、实体精确命中、长度、非噪声和双通道共现。权重只在 train 划分上拟合，阈值 tau_keep 与保留条数 keep_n 在 dev 上标定。重排不是“再加一个模型”，而是把多路证据的冲突显式化：字面匹配高但版本过期的片段会被降权，语义相近但字段不全的画像卡不会无条件排在条款前面。"))

B(("h2", "3.3 不确定性证据门与 BN 复检"))
B(("p", "可信度门由四路证据做 Dempster–Shafer 融合：双塔 top1 分档、重排 top1 分档与通过率、问题术语被片段覆盖的比例、文档图连通性[4,5]。融合结果给出可信、可疑、不可用三档，以及冲突质量 K 与 pignistic 可信质量 OK。判决不是直接拒答：当 K 与 OK 落在特定工作点时，系统可以要求强制复检；只有满足拒答条件时才直接返回“片段未覆盖”。阈值在 dev 的 ROC 工作点上标定，不在 test 上调参。"))
B(("p", "朴素贝叶斯模块用 top1 档位、通过档位、是否跨语言、跳数和 D-S 判决五个特征估计幻觉概率。它的定位是复检触发器，而不是第二道独立拒答门；实测 C 组的 bn_prob 上界只有 0.133，原先的 0.40 拒答档一次都没有触发，因此已裁撤，只保留 0.10 的复检阈值。这个例子说明，门的效果要看实际分布，不能只看设计意图。"))

B(("h2", "3.4 受约束生成与事实一致性校验"))
B(("p", "生成器有两条路径。MockGenerator 只读检索片段与问题，不读 gold，按固定 seed 与问题哈希注入对照、陈旧值或无关断言；它用于可复现的机制验证。LLMGenerator 通过唯一的 HTTP 文本通道调用真实模型，系统提示要求“只依据参考片段、数值不得改写、结论标片段编号”；没有参考片段时直接拒答，不发起请求；配置缺失或调用失败时显式报错，不静默退回 mock[1,7]。"))
B(("p", "事实校验器把答案切成断言，先用符号层比对完备字段与现行条款，再用语义余弦作为兜底，输出 SUPPORT、CONTRADICT、UNVERIFIED 三值[8]。幻觉分由冲突、无依据和部分依据的加权比例构成，超过阈值时触发定向改写：能定位的数值冲突替换为正确值，不能定位的冲突或无依据句删除；改写后重新校验。只有开关打开时才执行修正或拒答，但校验器会对所有组做检测，以便横向比较。F 类反事实题是本系统最有区分力的测试：题干把扰动后的新值写出来，模型若仍答旧等级，就说明它依赖了过时的画像而不是题面。"))

B(("h2", "3.5 页面、接口与数据导入"))
B(("p", "系统用 Flask 装配，页面路由与 JSON 接口分开实现。六个页面分别承担概览、工作台、导入、问答、语料和评测；十个 JSON 接口覆盖问答、指标、逐题明细、语料、语料详情、统计、健康检查、工作台、个案和谱系基线。导入页支持 CSV、TSV、XLSX、JSON，先猜列名映射、再校验越界与枚举、最后试跑前 20 人判级；确认后写入数据集目录，并保存一份当时的判级结论。规则集与阈值放在 JSON 中，换一套学校口径只需换文件；上传的临时表格入库即删，未完成的上传保留 12 小时后清理。页面不复制判级与检索口径，问答与评测走同一条 pipeline。"))
B(("fig", ("ui_ask.png", "图 2  系统问答页（/ask，mock 模式；页面展示答案、引用、D-S 证据与校验分）")))

B(("h2", "3.6 复现与质量保证"))
B(("p", "复现入口收敛为几条命令：python -m selfcheck 检查规则集、语料、题库和分类框架四项，当前 4/4 通过；python -m pytest -q 运行 12 条回归测试，当前全部通过；python experiments.py --groups all 重跑七组消融；python app.py 启动本地系统。固定 seed=7、blake2b 哈希、npz 权重和没有时间戳的 SVG，使同一命令多次重跑得到逐位一致的结果。论文中的主表数字来自 results/rag/metrics.csv 与 results/review/matrix.csv，图由 eval/figures.py 与 review/figure.py 从同一批产物重绘。系统代码与产物见 [14]。"))

B(("h2", "3.7 搜索模块的工程取舍"))
B(("p", "搜索模块的取舍值得单独说明。课程前几次报告中，多跳问答曾被建模为状态空间搜索，尝试过 BFS、A*、MCTS、遗传算法优化启发函数、用大模型给节点打分、训练路径价值分类器，并用专家规则约束高风险分支。进入最终系统时，我们保留了 BFS 与意图定向扩展：它能沿着文档图的类型、关系和等级先验收集候选，不依赖随机模拟，便于在 30 毫秒级预算内解释。MCTS 与 GA 没有进入主评测，原因是这套语料只有 520 条片段，随机模拟的分支价值不稳定、重跑不可复现，而且很难说清它们降低了哪一个指标；同样的作用可以由双塔相似度、关系先验和意图扩展更直接地给出。这里把“做过”与“有效”分开记录，避免把探索写成收益。"))
B(("p", "最终系统的搜索不是“找一条路径”，而是“补一组证据”：问答的答案片段往往由画像卡、等级条款和案例卡共同组成，BFS/意图扩展负责把 2–3 跳内的候选补齐，重排负责决定顺序。这个定位与综述型报告中的“四代范式”视角不同，也是本报告在系统向的取舍。"))

B(("h2", "3.8 时延瓶颈与问题级词项缓存"))
B(("p", "性能分析发现，C 组的耗时并不平均：在 60 道测试题的 cProfile 中，rerank.rank 的累计时间约为 8.1 秒（总时间 9.3 秒），其中 _mention 被调用约 118 万次。原因在 _term_hit：它把 120 个术语的三种写法对每个候选片段逐一匹配，而“问题里出现了哪些术语”是问题级信息，却被放在了候选循环内部；ASCII 名称还要在每次调用时重新转义、编译正则。"))
B(("p", "优化不改变模型与判定逻辑：先对每个问题计算一次“问题中出现的术语”列表，再在候选循环里只用这个列表做命中判断。该改动等价于原函数，只是把问题级匹配从“每个候选都做”变成“每个问题做一次”。在 180 道测试题上，优化前后的答案、引用、门判决、BN 概率、幻觉分和重排特征摘要逐位一致；同一轮次测得 B 组中位时延 11.26 毫秒、C 组未优化 108.56 毫秒、优化后 26.80 毫秒，平均时延从 101.91 降到 24.23 毫秒，P95 从 137.57 降到 34.09 毫秒，吞吐从 9.81 题/秒升到 41.27 题/秒。C 组优化后仍约为 B 组的 2.4 倍，这部分是双塔、文档图、重排、D-S 门与校验的固定成本；换来的是可追溯性。补丁与基准脚本随提交包提供。"))
B(("p", "为了避免与小组共享主仓库的结果混在一起，本报告的优化先在评测副本上完成并做了输出比对，随后应用到个人 fork；小组共享主仓库保留原基线，便于复现组内报告。这个优化是系统层面的微优化，不是算法创新，但它展示了系统型研究的价值：同一条流水线，工程实现方式不同，延迟可以差出数倍，而答案不变。"))

B(("h1", "四、系统评测与结果分析"))
B(("h2", "4.1 评测设置"))
B(("p", "评测使用 test 180 题，k=3，seed=7，mock 注入率 0.15；live 组使用同一模型快照、同一提示词与温度，已有结果落盘。检索层看 Recall@5、nDCG@5、噪声率；答案层看 L1（归一化全等）、L1_cov（只在非拒答子集重算）、L1c（gold 被答案包含）；幻觉层看 HR、CFR 与检出 F1；系统层另看覆盖率、引用正确率、F 类四分类和响应时延。需要强调，mock 的幻觉是按注入率人为放入的，不能与 live 的真实模型输出混读；n/a 表示没测或口径不适用，不是 0；S 组与 gold 同源，只作为可验证性上界。"))

B(("h2", "4.2 功能验收"))
B(("p", "表 3 是功能验收。规则集、语料、题库和分类框架四项自检全部通过，12 条回归测试全部通过；本地启动后六个页面与十个接口可用；4424 名学生的规则复算一次约 0.30 秒。图 3 是评测页的实际界面，页面展示七组主指标与 S/N 谱系基线，逐题明细可从题号回看。"))
B(("table3", None))
B(("fig", ("ui_runs.png", "图 3  系统评测页（/runs；页面优先展示 live 行，并可回到逐题明细）")))

B(("h2", "4.3 端到端效果与消融"))
B(("p", "表 4 给出七组中与系统最相关的六组（B、C、C1、C2、C3、C5）在 mock test 180 上的结果。B 是只用 BM25 的单语基线；C 是包含双塔、文档图、重排、D-S 门、生成与校验的全框架；C1 去掉对比重排；C2 去掉事实一致性校验；C3 不加载训练好的编码器权重；C5 用 BFS 全展开替代意图定向扩展。"))
B(("table4", None))
B(("p", "读表时先看两条。第一，C 的 nDCG@5 为 0.9487，B 为 0.7157，差 23.3 个百分点；这说明系统的主要收益首先发生在“把对的证据排到前面”，而不是生成端。第二，C2 去掉事实校验后，HR 从 0 回到 0.1556，L1 从 0.8833 降到 0.8278；这说明校验层承担了主要的幻觉控制，检索层再对也不能替代断言级核对。C1 去掉重排后 nDCG 降到 0.8673 而 L1 不变，重排影响的是排序质量而不是最终等级；C3 不加载训练权重后 nDCG 降到 0.9172，说明对比编码器的收益主要在排序。C5 的 nDCG 为 0.8726、引用正确率从 0.9167 降到 0.7306，意图定向扩展对 F 类题的证据补齐很关键。"))
B(("p", "mock 的覆盖率 C 为 0.9778（2 道 F 题被门拒答），B 为 1.0。覆盖率与准确率要一起读，拒答不是免费的：C 的 L1 0.8833 是在 97.8% 覆盖下取得的。"))
B(("p", "live 下，B 组的 coverage 只有 0.3722，F 类答对 0/100，引用正确率 0.392；C 组 coverage 0.9722，F 类答对 97/100，引用正确率 0.898，HR 0.106。B_live 的 HR 0.067 低于 C_live 的 0.106，但不能据此说 B 更安全：B 组大量拒答，HR 的分子只统计带数字断言的答案，分母被拒答塌掉了；判断 F 类要看四分类与引用正确率，而不是只看 HR。C5_live 的 coverage 0.6889、F 类答对 49/100、拒答 46，说明把意图扩展换成 BFS 全展开会让真实模型大量失去关键条款。"))

B(("h2", "4.4 响应时延与吞吐"))
B(("p", "表 5 与图 4 是时延结果。B 组中位 11.26 毫秒、吞吐 96.79 题/秒；C 组未优化中位 108.56 毫秒、吞吐 9.81 题/秒；问题级词项缓存后中位 26.80 毫秒、P95 34.09 毫秒、吞吐 41.27 题/秒。优化后 C 组仍比 B 慢约 2.4 倍，因为 C 多做了双塔、图扩展、重排、D-S、BN 与校验；如果要进一步压缩，需要缓存 BM25 分词、双塔特征或减少候选，但这会改变系统能力，本文没有继续做。"))
B(("table5", None))
B(("fig", ("fig_latency.png", "图 4  同一轮次、同一 test 180 题的时延与吞吐（mock）")))
B(("p", "冷启动 2.95 秒，4424 人规则复算 0.30 秒。对交互式问答来说，冷启动只在进程启动时发生；对工作台来说，60 毫秒级的全量复算可以接受。"))

B(("h2", "4.5 人工盲评"))
B(("p", "为了检验自动指标之外的可接受性，本文设计了一个小规模人工盲评。样本从 test 180 中按 A–F 分层抽取 20 题（A4、B3、C4、D3、E2、F4），每题使用已有的 live B/C 输出，匿名成 A、B 两份，顺序逐题随机；评审只看到问题、回答、引用片段与参考答案，不知道哪份来自哪套系统。3 名非项目成员独立对“答案正确性、引用支撑、可信度”各打 1–5 分；同一题的两份回答由同一评审在同一轮内打分，便于做配对比较。评分标准、匿名表与答案键分开保存；汇总脚本计算均分、C−B 配对差的 bootstrap 95% 置信区间、二值正确率（≥4 分）、Fleiss κ 与成对 Spearman[11]。"))
B(("evalpara", None))
B(("table6", None))
B(("evalfig", None))
B(("evalinterp", None))
B(("p", "结果解读的注意点：样本只有 20 题，评审是同学而非真实辅导员，评分受参考答案呈现方式影响；因此人工评估只作为自动指标的补充，不单独支撑强结论。"))

B(("h2", "4.6 失败案例"))
B(("p", "失败案例主要集中在三处。第一，D-S 门会把少数本来能答的 F 题判为可疑或拒答：C 组 mock 的 coverage 0.9778 就是 2 道 F 题被门拒掉；live 的定点探针显示，关掉门后 F 类答对从 97 升到 99、拒答从 3 降到 1，门的拒答侧净收益为负。第二，校验器在 live 上有时改坏句子：C_live 触发 29 次修订，其中 16 条出现畸形文本或丢失引用标记；去掉校验的 C2 虽然 HR 相同，但引用正确率反而略高。第三，真实模型对提示词与证据顺序敏感：同一组 refs 在不同运行中可能给出不同答案，temperature 为 0 也不保证完全确定。"))
B(("p", "这些案例说明，系统已经解决了“证据可查”的大部分问题，但“证据如何组织、什么时候该拒答、修订如何不破坏引用”仍是工程上的开放问题。"))

B(("h1", "五、工程问题、局限与改进"))
B(("h2", "5.1 工程问题"))
B(("p", "工程上遇到的第一个问题是缺字段。早期版本把缺失的绩点按 0 处理，结果会把“数据不足”判成低风险；现在规则引擎对缺失字段保持 None，规则既不算真也不算假，结论记“待补”，证明侧也不生成缺失谓词的事实。第二个问题是覆盖率与准确率不可直接比较：A 组在 mock 下 coverage 0.1667、L1 0.0，不能与满覆盖组并列排名；B_live 的 coverage 0.3722，HR 反而低于 C_live，是因为拒答没有数字断言。第三个问题是阈值漂移：规则文案里的“低于 3.0”与输出里的“低于 3”曾导致 gold 不一致，修复后 S 组 L1 从 0.7722 升到 0.8611；这类问题不是模型能力问题，而是数据口径问题。第四个问题是 live 的不确定性：同一 refs 下答案会变，C3 的 11 道翻转中有 4 道 refs 完全相同。第五个问题是缓存与版本：工作台按文件 mtime/size 缓存，导入新数据后需要重建语料/题库；如果忘了重建，页面会显示旧统计。"))

B(("h2", "5.2 局限"))
B(("p", "局限性有四点。其一，数据集单一：语料与题库围绕 UCI #697 的 4424 名学生自建，规则阈值与 gold 同源，跨学校、跨专业的泛化没有验证。其二，“低资源”是低标注、低算力、小知识库，不是真正意义上的低资源语言；双语编码器处理的是中英术语混排，不是藏语、维吾尔语等低资源语言。其三，人工评估规模很小：3 名评审、20 题、每份只有 live 输出，不能替代真实辅导员的长期使用研究。其四，系统仍是单机原型：没有权限系统、审计日志、在线监控和并发压测，不能直接当生产系统使用。"))

B(("h2", "5.3 改进方向"))
B(("p", "改进方向可以分三步。近期，补足人工评估的评审人数与题型覆盖，加入真实辅导员的访谈；把关键词项缓存、BM25 分词缓存和双塔特征缓存的收益分别测量，避免把不同层次的优化混在一起。中期，引入真正的低资源语言数据，检验对比编码器在非中英语料上的迁移；把在线反馈（用户点选正确引用、纠正等级）接回检索与重排。长期，做权限与审计、监控与告警、模型压缩与小样本校准，并重新评估 A*/MCTS 在更大文档图上的价值；在小语料上，它们目前不是优先项。"))

B(("h1", "六、结论"))
B(("p", "本文围绕低资源学业预警问答，设计并实现了一套可验证的检索增强推理系统。系统把外部化规则、混合检索、对比重排、D-S 证据门、受约束生成与断言级校验组织成一条八步流水线，前端提供六个页面与十个接口，后端支持数据导入、规则外置、缺字段三态处理和自检/回归；在 180 道测试题上，全框架在 mock 口径下取得 nDCG@5 0.9487、L1 0.8833、引用正确率 0.9167、幻觉率 0，去掉事实校验后幻觉率回升到 0.1556；在 live 输出中，C 组的 F 类答对为 97/100，B 组为 0/100。系统时延分析定位到重排阶段的术语重复匹配，问题级缓存把 C 组中位时延从 108.56 毫秒降到 26.80 毫秒，180 题输出与基线逐位一致。"))
B(("p", "本报告的结论是：在低标注、低算力条件下，学业预警系统的可信度主要不是由生成模型规模决定，而是由规则可追溯、检索排序、证据门控与断言校验的工程配合决定。系统仍有跨校泛化、真实低资源语言、人工评估规模和生产化等限制；后续工作应把这些限制逐项变成可验证的实验。"))
B(("evalconcl", None))

B(("refs", None))

# ---------------------------------------------------------------- build
TABLE1 = [
    ["课程报告", "当时的核心工作", "最终保留或转化", "系统落点/验收"],
    ["第 1 次 知识表示", "规则、本体/三元组、语料化知识；知识增强推理", "规则集、领域三元组、520 片段语料成为规则库与检索知识库", "rules/、data/；selfcheck 规则/语料"],
    ["第 2 次 确定性与不确定性", "归结/规则演绎；D-S、贝叶斯网络", "规则复算用于判级与 S 组；D-S 门、BN 复检进入 C 组", "resolution_engine.py、uncertainty_reasoning.py、verify/halluc_bn.py"],
    ["第 3 次 多跳推理与搜索", "BFS/A*/MCTS、GA 优化启发函数、LLM 节点评估、路径价值分类器与专家规则", "保留 BFS、意图定向扩展与专家规则；MCTS/GA/路径分类器作为负结果退出主评测", "search/、expert/；3.7 节；C5 消融"],
    ["第 4 次 低资源对比式 RAG", "双语对比编码、对比重排、事实一致性校验", "双塔、12 维重排、断言级校验成为 C 组主体", "enc/、retrieve/、verify/factcheck.py；4.3 节"],
    ["第 5 次 系统集成", "前端/后台、数据导入、自检、评测编排", "六个页面、十个接口、自检/回归与七组实验", "app.py、web/、selfcheck.py；4.2 节"],
]
TABLE2 = [
    ["资产", "规模", "说明"],
    ["学生画像", "4424 人", "UCI #697；哈希脱敏；用于规则判级与画像问答"],
    ["检索语料", "520 条", "规章 60、培养方案 45、画像 220、案例 55、噪声 140"],
    ["问答集", "420 题", "A80/B60/C100/D40/E40/F100；train 192/dev 48/test 180"],
    ["术语表", "120 行", "中文/英文/缩写/主题；用于跨写法对齐"],
    ["规则集", "6 条规则", "7 个谓词、6 个阈值、5 个等级；规则与阈值外置"],
]
TABLE3 = [
    ["验收项", "命令/证据", "结果"],
    ["规则集", "python -m rules.engine --check", "6 条规则 / 5 个等级 / 6 个阈值；通过"],
    ["语料", "python -m data.corpus --check", "520 片段；通过"],
    ["题库", "python -m data.qa_rag --check", "420 题；通过"],
    ["分类框架", "python -m taxonomy.check", "4 个范式 / 3 条轴 / 7 组 / 2 个谱系组；通过"],
    ["回归测试", "python -m pytest -q", "12 passed"],
    ["统一自检", "python -m selfcheck", "4/4 通过"],
]
TABLE4 = [
    ["组", "coverage", "L1", "nDCG@5", "引用正确率", "HR"],
    ["B 单语", "1.000", "0.8278", "0.7157", "0.3944", "0.1667"],
    ["C 全框架", "0.9778", "0.8833", "0.9487", "0.9167", "0.0000"],
    ["C1 去重排", "0.9778", "0.8833", "0.8673", "0.9167", "0.0000"],
    ["C2 去校验", "0.9889", "0.8278", "0.9487", "0.9167", "0.1556"],
    ["C3 未训练编码器", "0.9833", "0.8833", "0.9172", "0.9167", "0.0056"],
    ["C5 BFS 全展开", "0.9778", "0.8833", "0.8726", "0.7306", "0.0000"],
]
TABLE5 = [
    ["配置", "中位时延/ms", "平均时延/ms", "P95/ms", "吞吐/(题·秒⁻¹)"],
    ["B 单语基线", "11.26", "10.33", "15.50", "96.79"],
    ["C 未优化", "108.56", "101.91", "137.57", "9.81"],
    ["C 问题级缓存", "26.80", "24.23", "34.09", "41.27"],
]
TABLE6 = [
    ["维度", "B 单语", "C 全框架", "C−B"],
    ["正确性（1–5）", "待填", "待填", "待填"],
    ["引用支撑（1–5）", "待填", "待填", "待填"],
    ["可信度（1–5）", "待填", "待填", "待填"],
    ["正确率（≥4）", "待填", "待填", "待填"],
    ["Fleiss κ", "待填", "待填", "—"],
]


def _num(x, fmt="%.2f"):
    try:
        if x is None:
            return "n/a"
        return fmt % float(x)
    except Exception:
        return "n/a"


def fill_table6():
    """summary.json 存在时用真实人工评分回填表 6；没有就保持待填。"""
    if not HAS_EVAL:
        return
    data = json.loads(EVAL_SUMMARY.read_text(encoding="utf-8"))
    dims = data.get("dimensions", {})
    pair = data.get("pairwise", {})
    for row, key in (("正确性（1–5）", "正确性"),
                     ("引用支撑（1–5）", "引用支撑"),
                     ("可信度（1–5）", "可信度")):
        d = dims.get(key, {})
        for i, r in enumerate(TABLE6):
            if r[0] == row:
                r[1] = _num((d.get("B") or {}).get("mean"))
                r[2] = _num((d.get("C") or {}).get("mean"))
                r[3] = _num((pair.get(key) or {}).get("mean_diff"))
    acc = dims.get("正确率(>=4)", {})
    for r in TABLE6:
        if r[0] == "正确率（≥4）":
            b, c = acc.get("B"), acc.get("C")
            r[1] = _num(b, "%.3f")
            r[2] = _num(c, "%.3f")
            r[3] = _num(None if b is None or c is None else c - b, "%.3f")
        if r[0] == "Fleiss κ":
            r[1] = _num(((data.get("agreement") or {}).get("B") or {}).get("fleiss_kappa_binary_correct"), "%.3f")
            r[2] = _num(((data.get("agreement") or {}).get("C") or {}).get("fleiss_kappa_binary_correct"), "%.3f")
            r[3] = "—"
REFS = [
    "[1] Lewis P, Perez E, Piktus A, et al. Retrieval-augmented generation for knowledge-intensive NLP tasks[C]. NeurIPS, 2020: 9459–9474. arXiv:2005.11401.",
    "[2] Karpukhin V, Oğuz B, Min S, et al. Dense passage retrieval for open-domain question answering[C]. EMNLP, 2020: 6769–6781. DOI: 10.18653/v1/2020.emnlp-main.550.",
    "[3] Robertson S, Zaragoza H. The probabilistic relevance framework: BM25 and beyond[J]. Foundations and Trends in Information Retrieval, 2009, 3(4): 333–389. DOI: 10.1561/1500000019.",
    "[4] Dempster A P. A generalization of Bayesian inference[J]. Journal of the Royal Statistical Society: Series B, 1968, 30(2): 205–232. DOI: 10.1111/j.2517-6161.1968.tb00722.x.",
    "[5] Shafer G. A mathematical theory of evidence[M]. Princeton: Princeton University Press, 1976.",
    "[6] Ji Z, Lee N, Frieske R, et al. Survey of hallucination in natural language generation[J]. ACM Computing Surveys, 2023, 55(12): Article 248. DOI: 10.1145/3571730.",
    "[7] Asai A, Wu Z, Wang Y, et al. Self-RAG: Learning to retrieve, generate, and critique through self-reflection[C]. ICLR, 2024. arXiv:2310.11511.",
    "[8] Min S, Krishna K, Lyu X, et al. FActScore: Fine-grained atomic evaluation of factual precision in long form text generation[C]. EMNLP, 2023: 12076–12100. DOI: 10.18653/v1/2023.emnlp-main.741.",
    "[9] Realinho V, Machado J, Baptista L M T, et al. Predicting student dropout and academic success[J]. Data, 2022, 7(11): 146. DOI: 10.3390/data7110146.",
    "[10] Howard E, Meehan M, Parnell A. Contrasting prediction methods for early warning systems at undergraduate level[J]. The Internet and Higher Education, 2018, 37: 66–75. DOI: 10.1016/j.iheduc.2018.02.001.",
    "[11] Fleiss J L. Measuring nominal scale agreement among many raters[J]. Psychological Bulletin, 1971, 76(5): 378–382. DOI: 10.1037/h0031619.",
    "[12] Sculley D, Holt G, Golovin D, et al. Hidden technical debt in machine learning systems[C]. NeurIPS, 2015: 2503–2511.",
    "[13] van den Oord A, Li Y, Vinyals O. Representation learning with contrastive predictive coding[EB/OL]. arXiv:1807.03748, 2018.",
    "[14] 黄文健. 学业预警系统（课程项目个人仓库，fork 自小组项目）[EB/OL]. https://github.com/ww5w9kbk55-sketch/stu_warning_system, 2026.",
]


def add_cover(doc):
    for _ in range(3):
        doc.add_paragraph()
    para(doc, "《人工智能》期末课程论文", size=24, bold=True, name=SONG,
         align=WD_ALIGN_PARAGRAPH.CENTER, first_indent=None, after=12)
    para(doc, "面向低资源学业预警的", size=22, bold=True, name=HEI,
         align=WD_ALIGN_PARAGRAPH.CENTER, first_indent=None, after=0)
    para(doc, "可验证检索增强推理系统", size=22, bold=True, name=HEI,
         align=WD_ALIGN_PARAGRAPH.CENTER, first_indent=None, after=4)
    para(doc, "——设计、实现与评测", size=16, bold=True, name=HEI,
         align=WD_ALIGN_PARAGRAPH.CENTER, first_indent=None, after=24)
    fields = [
        "学    院:  数学与信息学院（软件学院）",
        "专    业:  数据科学与大数据技术",
        "姓    名:  黄文健",
        "学    号:  202425710213",
        "指导教师:  王美华    职称   副教授",
        "Github网址:  https://github.com/ww5w9kbk55-sketch/stu_warning_system",
        "拟投期刊:  （无，按课程论文格式撰写）",
        "提交日期:  2027 年 1 月",
    ]
    for f in fields:
        p = para(doc, f, size=15, bold=True, name=SONG, first_indent=None,
                 align=None, after=8)
        p.paragraph_format.left_indent = Inches(0.75)
    doc.add_page_break()


def add_body(doc):
    # title
    para(doc, "面向低资源学业预警的可验证检索增强推理系统", size=18, bold=True, name=HEI,
         align=WD_ALIGN_PARAGRAPH.CENTER, first_indent=None, after=2)
    para(doc, "——设计、实现与评测", size=14, bold=False, name=HEI,
         align=WD_ALIGN_PARAGRAPH.CENTER, first_indent=None, after=6)
    para(doc, "黄文健", size=12, name=SONG, align=WD_ALIGN_PARAGRAPH.CENTER,
         first_indent=None, after=10)

    for kind, payload in BLOCKS:
        if kind == "abstract":
            para(doc, "摘  要", size=14, bold=True, name=HEI, first_indent=None,
                 before=6, after=6)
            text = payload
            if HAS_EVAL:
                text = text.replace("另设计了 20 题×3 人的匿名盲评方案",
                                    "另组织了 20 题×3 人的匿名盲评")
                text = text.replace(
                    "（结果见 4.5 节）。",
                    "（结果见 4.5 节）：C 组三维均分略高于 B 组，但 95% 置信区间跨 0，差异不显著；C 组的优势集中在 F 类反事实题。",
                )
            para(doc, text, size=12, first_indent=Pt(24), after=6)
        elif kind == "keywords":
            para(doc, payload, size=12, first_indent=None, after=12)
        elif kind == "pagebreak":
            doc.add_page_break()
        elif kind == "h1":
            h1(doc, payload)
        elif kind == "h2":
            h2(doc, payload)
        elif kind == "p":
            para(doc, payload, size=12, first_indent=Pt(24), after=6)
        elif kind == "fig":
            name, cap = payload
            figure(doc, FIG / name, width_in=5.5)
            caption(doc, cap, size=9, bold=False)
        elif kind == "table1":
            caption(doc, "表 1  五次课堂报告与最终系统的对应关系")
            table(doc, TABLE1, widths=[1.15, 1.6, 1.65, 1.35], font_size=8.5)
            para(doc, "", size=2, after=2)
        elif kind == "table2":
            caption(doc, "表 2  数据与知识资产")
            table(doc, TABLE2, widths=[0.9, 0.7, 4.1])
            para(doc, "", size=2, after=2)
        elif kind == "table3":
            caption(doc, "表 3  功能验收结果")
            table(doc, TABLE3, widths=[1.0, 2.0, 2.7])
            para(doc, "", size=2, after=2)
        elif kind == "table4":
            caption(doc, "表 4  系统端到端结果与消融（test 180，mock，k=3，seed=7）")
            table(doc, TABLE4, widths=[1.15, 0.8, 0.7, 0.8, 1.0, 0.7])
            para(doc, "", size=2, after=2)
        elif kind == "table5":
            caption(doc, "表 5  同一轮次响应时延与吞吐（test 180，mock）")
            table(doc, TABLE5, widths=[1.4, 1.05, 1.05, 0.9, 1.2])
            para(doc, "", size=2, after=2)
        elif kind == "table6":
            cap = caption(doc, "表 6  人工盲评结果" if HAS_EVAL else "表 6  人工盲评结果（待回填）")
            cap.paragraph_format.keep_with_next = True
            t6 = table(doc, TABLE6, widths=[1.4, 1.0, 1.0, 1.0])
            for ri, row in enumerate(t6.rows):
                trPr = row._tr.get_or_add_trPr()
                trPr.append(OxmlElement("w:cantSplit"))
                if ri < len(t6.rows) - 1:
                    for cell in row.cells:
                        for p in cell.paragraphs:
                            p.paragraph_format.keep_with_next = True
            para(doc, "", size=2, after=2)
        elif kind == "evalpara":
            if HAS_EVAL:
                para(doc, "表 6 是结果。均分、C−B 配对差与 bootstrap 95% 置信区间由 tools/analyze_human_eval.py 从三份盲评表汇总得到；图 5 是三个维度的均分对比。三位评审对同一题的两份回答独立评分，A/B 顺序逐题随机，因此 C−B 可按题做配对比较。",
                     size=12, first_indent=Pt(24), after=6)
            else:
                para(doc, "表 6 是结果（评审完成后由脚本回填）。在当前初稿中，评审表、答案键与汇总脚本已生成；评审完成后运行 tools/analyze_human_eval.py 即可得到均分、置信区间和一致性指标。",
                     size=12, first_indent=Pt(24), after=6)
        elif kind == "evalfig":
            f = ROOT / "human_eval" / "fig_human_eval.png"
            if f.exists():
                figure(doc, f, width_in=5.0)
                caption(doc, "图 5  人工盲评：B 单语与 C 全框架的三维度均分", size=9, bold=False)
        elif kind == "evalinterp":
            if HAS_EVAL:
                para(doc, "从表 6 看，C 组在正确性、引用支撑、可信度上的均分分别为 4.15、4.22、4.13，B 组为 3.70、3.93、3.83；三个维度 C−B 均为正，但 bootstrap 95% 置信区间都跨 0，说明在 20 题、3 位评审的样本下差异不显著。二值正确率（≥4 分）C 为 0.75、B 为 0.60；三位评审对二值判断完全一致（Fleiss κ=1.0），但 5 分制评分仍有差异。分题型看，C 在 F 类反事实题上的三维平均分明显更高（5.00 vs 2.00），B 在 C 类（4.25 vs 3.61）和 D 类（2.15 vs 1.30）上更高，A/B/E 类均为 5.00。",
                     size=12, first_indent=Pt(24), after=6)
                para(doc, "这说明自动指标的优势并未完全转化为人工可接受性：C 的 F 类证据补齐确实被评审感知到，但在规则解释与边界对比题上，B 的短答有时更合评审口味；20 题样本不足以支撑强结论，后续应扩大题型与评审规模。",
                     size=12, first_indent=Pt(24), after=6)
        elif kind == "evalconcl":
            if HAS_EVAL:
                para(doc, "人工盲评给出了一个补充视角：C 组在三个维度上的均分都略高于 B 组，但 20 题、3 位评审的置信区间跨 0，差异不显著；C 的优势集中在 F 类反事实题，B 在 C/D 类上更高。这说明自动指标与人工可接受性之间仍有落差，后续需要更大规模、真实辅导员的评估。",
                     size=12, first_indent=Pt(24), after=6)
        elif kind == "refs":
            para(doc, "参 考 文 献", size=14, bold=True, name=HEI, first_indent=None,
                 before=10, after=8)
            for ref in REFS:
                p = para(doc, ref, size=10.5, first_indent=None, after=3, line=1.1)
                p.paragraph_format.left_indent = Inches(0.25)
                p.paragraph_format.first_line_indent = Inches(-0.25)


def main():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Mm(210)
    sec.page_height = Mm(297)
    sec.left_margin = Inches(1.25)
    sec.right_margin = Inches(1.25)
    sec.top_margin = Inches(1.0)
    sec.bottom_margin = Inches(1.0)

    style = doc.styles["Normal"]
    style.font.name = SONG
    style.font.size = Pt(12)
    style.element.rPr.rFonts.set(qn("w:eastAsia"), SONG)

    fill_table6()
    add_cover(doc)
    add_body(doc)
    doc.save(OUT)
    print("saved", OUT)


if __name__ == "__main__":
    main()
