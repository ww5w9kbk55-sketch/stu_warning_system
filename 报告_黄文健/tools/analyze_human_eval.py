# -*- coding: utf-8 -*-
"""汇总三份人工盲评表：均分、C−B 配对差、bootstrap CI、Fleiss κ、Spearman。"""
import json
import math
import random
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "human_eval"
if len(sys.argv) >= 3 and sys.argv[1] == "--dir":
    OUT = Path(sys.argv[2])
DIMS = ["正确性(1-5)", "引用支撑(1-5)", "可信度(1-5)"]
SHORT = {"正确性(1-5)": "正确性", "引用支撑(1-5)": "引用支撑", "可信度(1-5)": "可信度"}


def fleiss_kappa(binary):
    """binary: list of items, each item is list of 0/1 ratings from N raters."""
    items = [x for x in binary if len(x) >= 2]
    if not items:
        return None
    N = len(items[0])
    k = 2
    p = [0.0, 0.0]
    P = []
    for item in items:
        counts = [sum(1 for v in item if v == 0), sum(1 for v in item if v == 1)]
        p[0] += counts[0]
        p[1] += counts[1]
        P.append((sum(c * c for c in counts) - N) / float(N * (N - 1)))
    total = len(items) * N
    p = [x / total for x in p]
    P_bar = sum(P) / len(P)
    P_e = sum(x * x for x in p)
    return (P_bar - P_e) / (1 - P_e) if abs(1 - P_e) > 1e-12 else None


def bootstrap_diff(items, n_boot=5000, seed=7):
    rng = random.Random(seed)
    diffs = []
    m = len(items)
    if m == 0:
        return None
    for _ in range(n_boot):
        sample = [items[rng.randrange(m)] for _ in range(m)]
        diffs.append(sum(sample) / m)
    diffs.sort()
    return [round(diffs[int(0.025 * n_boot)], 3), round(diffs[int(0.975 * n_boot)], 3)]


def main():
    key = pd.read_excel(OUT / "答案键.xlsx", sheet_name="答案键")
    key["题号"] = key["题号"].astype(str)
    amap = {str(r["题号"]): {"A": r["A"], "B": r["B"]} for _, r in key.iterrows()}

    records = []
    missing = []
    for rater in (1, 2, 3):
        path = OUT / ("盲评表_评审%d.xlsx" % rater)
        if not path.exists():
            missing.append(str(path))
            continue
        df = pd.read_excel(path, sheet_name="评分表", header=3)
        df = df.dropna(subset=["题号"])
        for _, r in df.iterrows():
            qid = str(r["题号"]).strip()
            label = str(r["匿名答案"]).strip()
            sysname = amap.get(qid, {}).get(label)
            if sysname not in ("B", "C"):
                continue
            rec = {"rater": rater, "qid": qid, "system": sysname,
                   "type": r.get("题型")}
            for d in DIMS:
                v = r.get(d)
                if pd.isna(v):
                    v = None
                else:
                    v = float(v)
                rec[d] = v
            records.append(rec)

    if missing:
        print("MISSING:", missing)
    if not records:
        print("没有读到任何评分。")
        return

    df = pd.DataFrame(records)
    result = {"n_records": len(df), "n_questions": df["qid"].nunique(),
              "n_raters": df["rater"].nunique(), "dimensions": {},
              "pairwise": {}, "agreement": {}, "by_type": {}}

    # 维度均分
    for d in DIMS:
        sub = df.dropna(subset=[d])
        result["dimensions"][SHORT[d]] = {}
        for s in ("B", "C"):
            vals = sub[sub["system"] == s][d].to_numpy()
            result["dimensions"][SHORT[d]][s] = {
                "mean": round(float(vals.mean()), 3) if len(vals) else None,
                "std": round(float(vals.std(ddof=1)), 3) if len(vals) > 1 else 0.0,
                "n": int(len(vals)),
            }
        # per question, average across raters
        piv = sub.pivot_table(index="qid", columns="system", values=d, aggfunc="mean")
        if "B" in piv and "C" in piv:
            diff = (piv["C"] - piv["B"]).dropna()
            items = [float(x) for x in diff.tolist()]
            result["pairwise"][SHORT[d]] = {
                "mean_diff": round(float(np.mean(items)), 3) if items else None,
                "ci95": bootstrap_diff(items),
                "n_items": len(items),
            }

    # 二值正确率（>=4）
    d = "正确性(1-5)"
    sub = df.dropna(subset=[d])
    for s in ("B", "C"):
        vals = sub[sub["system"] == s][d].to_numpy()
        result["dimensions"].setdefault("正确率(>=4)", {})[s] = (
            round(float((vals >= 4).mean()), 3) if len(vals) else None)

    # 一致性：二值正确性的 Fleiss κ / 完全一致率；5 分制平均成对 Spearman
    for s in ("B", "C"):
        items = []
        for qid, g in sub[sub["system"] == s].groupby("qid"):
            arr = [1 if v >= 4 else 0 for v in g[d].tolist() if not pd.isna(v)]
            if len(arr) >= 2:
                items.append(arr)
        result["agreement"][s] = {
            "fleiss_kappa_binary_correct": None if not items else round(fleiss_kappa(items), 3),
            "unanimous_rate_binary_correct": None if not items else round(
                sum(1 for x in items if len(set(x)) == 1) / len(items), 3),
            "n_items": len(items),
        }

    # 成对 Spearman（每个维度、每对评审，20 题的均值）
    for s in ("B", "C"):
        cors = []
        for d in DIMS:
            sub = df[(df["system"] == s)].dropna(subset=[d])
            if sub.empty:
                continue
            piv = sub.pivot_table(index="qid", columns="rater", values=d, aggfunc="mean")
            for i in range(1, 4):
                for j in range(i + 1, 4):
                    if i in piv and j in piv:
                        x = piv[[i, j]].dropna()
                        if len(x) >= 3:
                            rho = x[i].corr(x[j], method="spearman")
                            if rho is not None and not math.isnan(rho):
                                cors.append(rho)
        result["agreement"].setdefault(s, {})["mean_pairwise_spearman"] = (
            round(float(np.mean(cors)), 3) if cors else None)

    # 分题型均分（总均分：三维平均）
    df["overall"] = df[DIMS].mean(axis=1)
    for t, g in df.dropna(subset=["overall"]).groupby("type"):
        result["by_type"][t] = {}
        for s in ("B", "C"):
            vals = g[g["system"] == s]["overall"].to_numpy()
            result["by_type"][t][s] = round(float(vals.mean()), 2) if len(vals) else None

    # 输出
    (OUT / "summary.json").write_text(json.dumps(result, ensure_ascii=False, indent=2),
                                      encoding="utf-8")
    lines = ["# 人工盲评汇总", "",
             "- 评分记录数：%d；题目数：%d；评审数：%d" % (
                 result["n_records"], result["n_questions"], result["n_raters"]),
             ""]
    for d_short, v in result["dimensions"].items():
        if d_short == "正确率(>=4)":
            continue
        lines.append("- %s：B=%.3f±%.3f，C=%.3f±%.3f；C−B=%s，95%% CI=%s" % (
            d_short, v["B"]["mean"], v["B"]["std"], v["C"]["mean"], v["C"]["std"],
            result["pairwise"].get(d_short, {}).get("mean_diff"),
            result["pairwise"].get(d_short, {}).get("ci95")))
    lines.append("- 正确率(>=4)：B=%s，C=%s" % (
        result["dimensions"].get("正确率(>=4)", {}).get("B"),
        result["dimensions"].get("正确率(>=4)", {}).get("C")))
    lines.append("- 一致性：B κ=%s，C κ=%s" % (
        result["agreement"]["B"].get("fleiss_kappa_binary_correct"),
        result["agreement"]["C"].get("fleiss_kappa_binary_correct")))
    lines.append("- 成对 Spearman：B=%s，C=%s" % (
        result["agreement"]["B"].get("mean_pairwise_spearman"),
        result["agreement"]["C"].get("mean_pairwise_spearman")))
    lines.append("")
    lines.append("## 分题型均分（三维平均）")
    for t in sorted(result.get("by_type", {})):
        d = result["by_type"][t]
        lines.append("- %s：B=%s，C=%s" % (t, d.get("B"), d.get("C")))
    (OUT / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # 图
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]
        plt.rcParams["axes.unicode_minus"] = False
        labels = [SHORT[d] for d in DIMS]
        bvals = [result["dimensions"][k]["B"]["mean"] for k in labels]
        cvals = [result["dimensions"][k]["C"]["mean"] for k in labels]
        x = np.arange(len(labels))
        w = 0.35
        fig, ax = plt.subplots(figsize=(8.2, 5.2))
        ax.bar(x - w / 2, bvals, w, label="B 单语 BM25", color="#f2a65a")
        ax.bar(x + w / 2, cvals, w, label="C 全框架", color="#5b8def")
        ax.set_xticks(x)
        ax.set_xticklabels(labels)
        ax.set_ylim(0, 5)
        ax.set_ylabel("平均分（1–5）")
        ax.set_title("人工盲评：20 题 × 3 评审（live 输出）")
        ax.legend()
        ax.grid(axis="y", linestyle="--", alpha=0.3)
        for i, (b, c) in enumerate(zip(bvals, cvals)):
            ax.text(i - w / 2, b + 0.05, "%.2f" % b, ha="center", fontsize=9)
            ax.text(i + w / 2, c + 0.05, "%.2f" % c, ha="center", fontsize=9)
        fig.tight_layout()
        fig.savefig(OUT / "fig_human_eval.png", dpi=200, bbox_inches="tight")
        plt.close(fig)
    except Exception as exc:
        print("figure skipped:", exc)

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
