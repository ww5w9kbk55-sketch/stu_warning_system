# -*- coding: utf-8 -*-
"""系统单题推理时延基准（主线 C 报告专用）。

用法：
    cd student_warning_system
    python "..\\报告_黄文健\\tools\\benchmark_latency.py"

说明：
- 使用 test 180 题、mock 生成器、同一 Context；B/C 两组分别测。
- 记录冷启动（构建语料/索引/双塔/重排器）、单题 wall time、分位数与吞吐。
- 不调用真实模型 API，不烧 token。
"""
import json
import os
import platform
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent / "student_warning_system"
sys.path.insert(0, str(REPO))

import pipeline  # noqa: E402


def pct(values, p):
    values = sorted(values)
    if not values:
        return 0.0
    k = max(0, min(len(values) - 1, int(round((p / 100.0) * (len(values) - 1)))))
    return values[k]


def run_mode(ctx, questions, mode, warmup=5):
    for q in questions[:warmup]:
        pipeline.answer(q, mode, ctx)
    lat = []
    t0 = time.perf_counter()
    for q in questions:
        s = time.perf_counter()
        pipeline.answer(q, mode, ctx)
        lat.append(time.perf_counter() - s)
    total = time.perf_counter() - t0
    return {
        "mode": mode,
        "n": len(questions),
        "total_s": round(total, 4),
        "throughput_qps": round(len(questions) / total, 2) if total else None,
        "mean_ms": round(statistics.mean(lat) * 1000, 3),
        "median_ms": round(statistics.median(lat) * 1000, 3),
        "p95_ms": round(pct(lat, 95) * 1000, 3),
        "min_ms": round(min(lat) * 1000, 3),
        "max_ms": round(max(lat) * 1000, 3),
    }


def main():
    qa = json.load(open(REPO / "data" / "qa_rag.json", encoding="utf-8"))
    test = [x for x in qa["items"] if x.get("split") == "test"]
    questions = [x["question"] for x in test]
    assert len(questions) == 180, len(questions)

    t0 = time.perf_counter()
    ctx = pipeline.Context(seed=7, inject_rate=0.15, live=False)
    cold_build = time.perf_counter() - t0

    out = {
        "env": {
            "python": platform.python_version(),
            "platform": platform.platform(),
            "processor": platform.processor(),
            "cpu_count": os.cpu_count(),
            "test_n": len(questions),
            "source": "mock",
            "k": 3,
            "seed": 7,
            "inject_rate": 0.15,
        },
        "cold_build_s": round(cold_build, 4),
        "modes": [],
    }
    for mode in ("B", "C"):
        out["modes"].append(run_mode(ctx, questions, mode))

    # 工作台 4424 学生离线判级（同一规则引擎，不经过 pipeline）
    try:
        from resolution_engine import classify_profile
        data = json.load(open(REPO / "data" / "students_real.json", encoding="utf-8"))
        students = data.get("students", data)
        vals = list(students.values()) if isinstance(students, dict) else students
        t0 = time.perf_counter()
        levels = [classify_profile(s) for s in vals]
        desk_s = time.perf_counter() - t0
        out["desk_4424"] = {
            "n": len(vals),
            "total_s": round(desk_s, 4),
            "per_student_ms": round(desk_s / max(len(vals), 1) * 1000, 5),
            "levels": {str(k): levels.count(k) for k in set(levels)},
        }
    except Exception as exc:  # 基准失败不影响主结果落盘
        out["desk_4424"] = {"error": repr(exc)}

    dest = ROOT / "latency_benchmark.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=2))
    print("written", dest)


if __name__ == "__main__":
    main()
