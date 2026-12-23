# -*- coding: utf-8 -*-
"""生成主线 C 报告用的架构图与时延图。"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "figures"
FIG.mkdir(exist_ok=True)


def box(ax, xy, w, h, text, fc="#eef4ff", ec="#3b6ea8", fs=10, bold=False):
    x, y = xy
    p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                       linewidth=1.2, edgecolor=ec, facecolor=fc)
    ax.add_patch(p)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fs, fontweight="bold" if bold else "normal", wrap=True)


def arrow(ax, p1, p2, style="-|>", ls="-", color="#44556b", lw=1.2, rad=0.0):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle=style, mutation_scale=12,
                                 linewidth=lw, linestyle=ls, color=color,
                                 connectionstyle="arc3,rad=%s" % rad))


def architecture():
    fig, ax = plt.subplots(figsize=(14, 9.2))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 9.2)
    ax.axis("off")

    ax.text(7, 8.9, "学业预警可验证检索增强推理系统：总体架构", ha="center",
            va="center", fontsize=16, fontweight="bold", color="#1f2d3d")
    ax.text(7, 8.55, "在线请求沿实线向下；离线构建与评测用虚线表示；mock/live 只切换生成器",
            ha="center", va="center", fontsize=10.5, color="#5a6b7d")

    # Layer 1 front end
    ax.text(0.35, 7.95, "接入层", fontsize=12, fontweight="bold", color="#1f2d3d")
    box(ax, (0.35, 6.9), 13.3, 0.85, "", fc="#f7fbff", ec="#9db7d5")
    box(ax, (0.55, 7.02), 5.2, 0.6,
        "Flask 页面（6）：概览 · 工作台 · 导入 · 问答 · 语料 · 评测", fc="#e8f1fb", fs=9.6)
    box(ax, (6.0, 7.02), 3.0, 0.6,
        "JSON 接口（10）", fc="#e8f1fb", fs=10.5)
    box(ax, (9.25, 7.02), 4.0, 0.6,
        "用户：辅导员 / 教务 / 学生 / 教师", fc="#fff4e6", ec="#c98b35", fs=9.8)

    # Layer 2 pipeline
    ax.text(0.35, 6.55, "编排层：pipeline.py（唯一入口，七组实验只切开关）",
            fontsize=12, fontweight="bold", color="#1f2d3d")
    steps = [
        "① 意图识别", "② 实体链接", "③ 混合召回", "④ 定向扩展",
        "⑤ 融合重排", "⑥ 可信度门", "⑦ 生成", "⑧ 校验修正",
    ]
    x0, y0, bw, bh, gap = 0.45, 5.35, 1.52, 0.62, 0.12
    for i, s in enumerate(steps):
        x = x0 + i * (bw + gap)
        box(ax, (x, y0), bw, bh, s, fc="#eaf5ea", ec="#4f7f4f", fs=9.5)
        if i < len(steps) - 1:
            arrow(ax, (x + bw, y0 + bh / 2), (x + bw + gap, y0 + bh / 2))

    # arrows from front-end to pipeline
    arrow(ax, (4.0, 6.9), (4.0, 6.0))
    arrow(ax, (6.9, 6.9), (6.9, 6.0))
    arrow(ax, (10.5, 6.9), (10.5, 6.0))

    # Layer 3 knowledge and models
    ax.text(0.35, 4.95, "知识与模型层", fontsize=12, fontweight="bold", color="#1f2d3d")
    box(ax, (0.35, 3.45), 13.3, 1.35, "", fc="#fffdf7", ec="#c8b98a")
    box(ax, (0.55, 3.62), 2.35, 0.95,
        "规则库\n6 条规则 / 7 谓词 / 6 阈值\n缺字段三态", fc="#fff2cc", ec="#b08a2e", fs=9.2)
    box(ax, (3.05, 3.62), 2.35, 0.95,
        "检索语料\n520 片段\n干净 380 + 噪声 140", fc="#fff2cc", ec="#b08a2e", fs=9.2)
    box(ax, (5.55, 3.62), 2.35, 0.95,
        "学生画像 / 题库\n4424 学生 / 420 题\nA–F 六型", fc="#fff2cc", ec="#b08a2e", fs=9.2)
    box(ax, (8.05, 3.62), 2.35, 0.95,
        "双塔编码器 / 重排器\n8192 桶→128 维\n12 维成对 logistic", fc="#e8f1fb", ec="#3b6ea8", fs=9.2)
    box(ax, (10.55, 3.62), 2.9, 0.95,
        "D-S 门 / BN / 校验器\n四源证据 / 幻觉复检\n断言级三值判定", fc="#e8f1fb", ec="#3b6ea8", fs=9.2)

    arrow(ax, (7, 5.35), (7, 4.8), ls="-")
    arrow(ax, (6.7, 4.8), (6.7, 5.35), ls="-")

    # Layer 4 offline
    ax.text(0.35, 2.95, "离线评测与复现（只读产物，不改变线上路径）",
            fontsize=12, fontweight="bold", color="#1f2d3d")
    box(ax, (0.35, 1.65), 13.3, 1.05, "", fc="#f7f7f7", ec="#8a8a8a")
    box(ax, (0.55, 1.83), 3.05, 0.7,
        "experiments.py\n七组 mock / live 跑批", fc="#ededed", ec="#666666", fs=9.5)
    box(ax, (3.75, 1.83), 3.05, 0.7,
        "selfcheck / pytest\n4 项自检 / 12 条回归", fc="#ededed", ec="#666666", fs=9.5)
    box(ax, (6.95, 1.83), 3.05, 0.7,
        "review / metrics\nS/N 谱系、并表、指标", fc="#ededed", ec="#666666", fs=9.5)
    box(ax, (10.15, 1.83), 3.25, 0.7,
        "落盘产物\nmetrics.csv / runs/*.json / matrix.csv", fc="#ededed", ec="#666666", fs=9.2)
    arrow(ax, (7, 3.45), (7, 2.7), ls="--", color="#7b7b7b")
    arrow(ax, (11.8, 1.83), (11.8, 1.2), ls="--", color="#7b7b7b")
    ax.text(12.0, 1.48, "图表 / 论文", fontsize=8.5, color="#5a6b7d")

    # notes
    ax.text(0.45, 0.75,
            "说明：规则复算负责“判得对、判得清”；双塔/重排负责“找得到、排得准”；D-S/BN 负责“先判证据可不可信”；"
            "断言级校验负责“输出有没有依据”。",
            fontsize=9.5, color="#334155")
    ax.text(0.45, 0.35,
            "前端只排版，不复制任何口径；判级、检索、门、校验与指标均调用同一批后台模块。",
            fontsize=9.5, color="#334155")

    fig.savefig(FIG / "fig_architecture.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


def latency_chart():
    data = json.loads((ROOT / "system_benchmark.json").read_text(encoding="utf-8"))
    names = ["B 单语基线", "C 未优化", "C 问题级缓存"]
    keys = ["B", "C_before", "C_after"]
    med = [data[k]["median_ms"] for k in keys]
    p95 = [data[k]["p95_ms"] for k in keys]
    qps = [data[k]["throughput_qps"] for k in keys]

    fig, (ax, ax2) = plt.subplots(2, 1, figsize=(9.6, 7.4),
                                  gridspec_kw={"height_ratios": [2.2, 1]})
    x = range(len(names))
    width = 0.34
    b1 = ax.bar([i - width / 2 for i in x], med, width, label="中位时延 (ms)", color="#5b8def")
    b2 = ax.bar([i + width / 2 for i in x], p95, width, label="P95 时延 (ms)", color="#f2a65a")

    ax.set_xticks(list(x))
    ax.set_xticklabels(names)
    ax.set_ylabel("单题时延 (ms)")
    ax.set_title("同一轮次、同一 test 180 题的时延与吞吐（mock）", fontsize=13)
    ax.legend(loc="upper left")
    ax.grid(axis="y", linestyle="--", alpha=0.3)
    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, h + 2, "%.1f" % h,
                    ha="center", va="bottom", fontsize=9)

    ax2.bar(list(x), qps, width=0.5, color="#2f7d4f", alpha=0.85)
    ax2.set_xticks(list(x))
    ax2.set_xticklabels(names)
    ax2.set_ylabel("吞吐 (题/秒)")
    ax2.set_ylim(0, max(qps) * 1.25)
    ax2.grid(axis="y", linestyle="--", alpha=0.3)
    for i, q in enumerate(qps):
        ax2.text(i, q + max(qps) * 0.04, "%.1f" % q, ha="center", va="bottom", fontsize=9)

    fig.tight_layout()
    fig.savefig(FIG / "fig_latency.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    latency_chart()
    print("latency figure written to", FIG)
