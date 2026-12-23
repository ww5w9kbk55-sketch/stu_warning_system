# -*- coding: utf-8 -*-
"""同一轮次测量 B / C（未优化）/ C（问题级词项缓存）的时延。"""
import json
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent / "student_warning_system"
sys.path.insert(0, str(REPO))

import pipeline  # noqa: E402
from retrieve import rerank  # noqa: E402


def questions():
    qa = json.load(open(REPO / "data" / "qa_rag.json", encoding="utf-8"))
    return [x["question"] for x in qa["items"] if x.get("split") == "test"]


def measure(qs, mode, warmup=5):
    ctx = pipeline.Context(seed=7, inject_rate=0.15, live=False)
    for q in qs[:warmup]:
        pipeline.answer(q, mode, ctx)
    lat = []
    for q in qs:
        t = time.perf_counter()
        pipeline.answer(q, mode, ctx)
        lat.append(time.perf_counter() - t)
    return {
        "mean_ms": round(statistics.mean(lat) * 1000, 2),
        "median_ms": round(statistics.median(lat) * 1000, 2),
        "p95_ms": round(sorted(lat)[int(round(0.95 * (len(lat) - 1)))] * 1000, 2),
        "throughput_qps": round(len(lat) / sum(lat), 2),
    }


def main():
    qs = questions()
    out = {"n": len(qs), "prompt": "test 180, mock, k=3, seed=7, inject_rate=0.15"}
    out["B"] = measure(qs, "B")
    out["C_before"] = measure(qs, "C")

    orig_terms = rerank._terms
    orig_mention = rerank._mention
    orig_term_hit = rerank._term_hit
    cache = {}

    def mentioned_terms(q):
        if q in cache:
            return cache[q]
        got = []
        for zh, en, abbr in orig_terms():
            surfaces = [s for s in (zh, en, abbr) if s]
            if any(orig_mention(s, q) for s in surfaces):
                got.append((zh, en, abbr, surfaces))
        cache[q] = got
        return got

    def term_hit(doc, q):
        mentioned = mentioned_terms(q)
        if not mentioned:
            return 0.0
        text = rerank._norm(doc.get("text"))
        names = set(str(a) for a in (doc.get("aliases") or []) if str(a).strip())
        hit = 0
        for zh, en, abbr, surfaces in mentioned:
            if any(s in names or s in text for s in surfaces) or orig_mention(zh, text):
                hit += 1
        return hit / float(len(mentioned))

    rerank._term_hit = term_hit
    try:
        out["C_after"] = measure(qs, "C")
    finally:
        rerank._term_hit = orig_term_hit

    (ROOT / "system_benchmark.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
