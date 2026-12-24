# 学业预警系统（黄文健个人仓库）

本仓库 fork 自小组共同项目 [`MKP1122/stu_warning_system`](https://github.com/MKP1122/stu_warning_system)。代码、数据与基础实验由小组共同完成；`report/` 中是**黄文健**的《人工智能》期末课程论文（主线 C：系统/应用型），`报告_黄文健/` 中另存了个人优化补丁、人工评估材料与基准脚本。

## 交付物

- 期末论文（Word）：`report/202425710213_黄文健_面向低资源学业预警的可验证检索增强推理系统.docx`
- 期末论文（PDF）：`report/202425710213_黄文健_面向低资源学业预警的可验证检索增强推理系统.pdf`
- 个人报告工作区：`报告_黄文健/`（含 `human_eval/` 人工盲评材料、`patches/term_cache.patch`、时延基准与脚本）
- 系统演示视频：`报告_黄文健/202425710213_黄文健_系统DEMO.mp4`（59.42 秒）
- 完整小组说明：`readme_group.md`

## 复现

```bash
python -m selfcheck        # 规则/语料/题库/分类框架四项自检，4/4
python -m pytest -q        # 12 条回归测试
python experiments.py --groups all   # 七组消融（mock）
python app.py              # http://127.0.0.1:8080
```

依赖：Python 3.7+、Flask、numpy；读取 `.xlsx` 另需 openpyxl。无 GPU、无需外部 API Key（默认 mock 生成器）。

## 本报告的个人改动

- `retrieve/rerank.py`：应用问题级词项缓存补丁。C 组单题中位时延从 108.56 ms 降到 26.80 ms（约 4.1 倍），180 题输出摘要与基线逐位一致。
- 报告第 4.5 节：20 题 × 3 位评审的匿名人工盲评（live B/C 输出）。
- 补丁原件：`报告_黄文健/patches/term_cache.patch`。

## 说明

- 论文标题：**面向低资源学业预警的可验证检索增强推理系统——设计、实现与评测**
- 作者：黄文健（学号 202425710213，数据科学与大数据技术）
- 本仓库为个人 fork；如老师需要个人 GitHub 链接，使用本仓库地址。
