# -*- coding: utf-8 -*-
"""更易读的总体架构图（替换原 14x9.2 版本）。"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False
ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "figures"


def box(ax, xy, w, h, text, fc="#eef4ff", ec="#3b6ea8", fs=9.5, bold=False):
    x, y = xy
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.06",
                                linewidth=1.1, edgecolor=ec, facecolor=fc))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fs, fontweight="bold" if bold else "normal")


def arrow(ax, p1, p2, ls="-", color="#44556b", lw=1.0):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle="-|>", mutation_scale=10,
                                 linewidth=lw, linestyle=ls, color=color))


def main():
    fig, ax = plt.subplots(figsize=(8.8, 6.0))
    ax.set_xlim(0, 8.8)
    ax.set_ylim(0, 6.0)
    ax.axis("off")
    ax.text(4.4, 5.72, "学业预警可验证检索增强推理系统：总体架构", ha="center",
            va="center", fontsize=14, fontweight="bold", color="#1f2d3d")
    ax.text(4.4, 5.42, "在线请求沿实线向下；离线评测用虚线；mock / live 只切换生成器",
            ha="center", va="center", fontsize=9.2, color="#5a6b7d")

    ax.text(0.25, 4.98, "接入层", fontsize=11, fontweight="bold", color="#1f2d3d")
    box(ax, (0.25, 4.35), 2.75, 0.42, "Flask 页面（6）\n概览/工作台/导入/问答/语料/评测",
        fc="#e8f1fb", fs=9.0)
    box(ax, (3.0, 4.35), 2.15, 0.42, "JSON 接口（10）", fc="#e8f1fb", fs=10)
    box(ax, (5.45, 4.35), 3.15, 0.42, "用户：辅导员 / 教务 / 学生 / 教师",
        fc="#fff4e6", ec="#c98b35", fs=9.5)

    ax.text(0.25, 4.05, "编排层 pipeline.py（唯一入口；七组实验只切开关）",
            fontsize=11, fontweight="bold", color="#1f2d3d")
    stages = ["① 意图/实体", "② 召回/扩展", "③ 重排/证据门", "④ 生成/校验"]
    for i, s in enumerate(stages):
        x = 0.25 + i * 2.12
        box(ax, (x, 3.35), 1.85, 0.42, s, fc="#eaf5ea", ec="#4f7f4f", fs=9.6)
        if i < 3:
            arrow(ax, (x + 1.85, 3.56), (x + 2.12, 3.56))
    ax.text(0.25, 3.08, "知识与模型层", fontsize=11, fontweight="bold", color="#1f2d3d")
    kboxes = [
        ("规则库\n6 规则/7 谓词/6 阈值\n缺字段三态", "#fff2cc", "#b08a2e"),
        ("检索语料/画像/题库\n520 片段/4424 人/420 题", "#fff2cc", "#b08a2e"),
        ("双塔/重排\n8192 桶→128 维/12 维", "#e8f1fb", "#3b6ea8"),
        ("D-S/BN/校验\n四源证据/复检/三值判定", "#e8f1fb", "#3b6ea8"),
    ]
    for i, (txt, fc, ec) in enumerate(kboxes):
        x = 0.25 + i * 2.12
        box(ax, (x, 2.35), 1.85, 0.5, txt, fc=fc, ec=ec, fs=8.4)
    arrow(ax, (4.1, 3.35), (4.1, 2.85))
    arrow(ax, (3.85, 2.85), (3.85, 3.35))

    ax.text(0.25, 2.05, "离线评测与复现（只读产物，不改变线上路径）",
            fontsize=11, fontweight="bold", color="#1f2d3d")
    oboxes = ["experiments\n七组 mock/live", "selfcheck / pytest\n4 自检/12 回归",
              "review / metrics\nS/N 谱系/并表", "产物\nmetrics/runs/matrix"]
    for i, txt in enumerate(oboxes):
        x = 0.25 + i * 2.12
        box(ax, (x, 1.38), 1.85, 0.46, txt, fc="#ededed", ec="#777777", fs=8.8)
    arrow(ax, (8.3, 2.35), (8.3, 1.84), ls="--", color="#7b7b7b")

    ax.text(0.25, 0.92,
            "规则复算：判得对、判得清；双塔/重排：找得到、排得准；D-S/BN：先判证据可不可信；",
            fontsize=8.8, color="#334155")
    ax.text(0.25, 0.60,
            "断言级校验：输出有没有依据。前端只排版，不复制任何口径；后台模块共用同一批实现。",
            fontsize=8.8, color="#334155")

    fig.savefig(FIG / "fig_architecture.png", dpi=220, bbox_inches="tight")
    plt.close(fig)
    print("written", FIG / "fig_architecture.png")


if __name__ == "__main__":
    main()
