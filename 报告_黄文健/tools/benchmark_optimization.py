# -*- coding: utf-8 -*-
"""验证「问题级词项缓存」优化：输出逐位一致，时延下降。

做法：不改仓库文件，运行期 monkeypatch retrieve.rerank._term_hit；
用同一批 test 180 题、同一 seed 比较优化前后的答案/引用/门/分数。
"""
import hashlib
import json
import os
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent / "student_warning_system"
sys.path.insert(0, str(REPO))

import pipeline  # noqa: E402
from retrieve import rerank  # noqa: E402


def load_questions():
    qa = json.load(open(REPO / "data" / "qa_rag.json", encoding="utf-8"))
    return [x["question"] for x in qa["items"] if x.get("split") == "test"]


def run_all(questions, mode="C", warmup=0):
    ctx = pipeline.Context(seed=7, inject_rate=0.15, live=False)
    for q in questions[:warmup]:
        pipeline.answer(q, mode, ctx)
    lat = []
    rows = []
    for q in questions:
        s = time.perf_counter()
        r = pipeline.answer(q, mode, ctx)
        lat.append(time.perf_counter() - s)
        rows.append({
            "answer": r["answer"],
            "cited": r["cited"],
            "refused": r["refused"],
            "revised": r["revised"],
            "retrieved": r["retrieved"],
            "ranked": [(x["doc_id"], round(x["score"], 6),
                        [round(v, 6) if isinstance(v, float) else v for v in x["features"]])
                       for x in r["ranked"]],
            "gate": r["gate"].get("decision") if r.get("gate") else None,
            "gate_K": round(r["gate"].get("K", 0.0), 6) if r.get("gate") else None,
            "bn_prob": r["bn_prob"],
            "halluc_score": r["halluc_score"],
        })
    return rows, lat


def digest(rows):
    blob = json.dumps(rows, ensure_ascii=False, sort_keys=True).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()


def p95(values):
    s = sorted(values)
    return s[min(len(s) - 1, int(round(0.95 * (len(s) - 1))))]


def main():
    qs = load_questions()
    assert len(qs) == 180

    base_rows, base_lat = run_all(qs, "C", warmup=5)
    base_digest = digest(base_rows)

    # 优化：按问题缓存「哪些术语在问题中出现」，避免对每篇候选重复做正则。
    cache = {}
    orig_terms = rerank._terms
    orig_mention = rerank._mention
    orig_term_hit = rerank._term_hit

    def mentioned_terms(question):
        if question in cache:
            return cache[question]
        out = []
        for zh, en, abbr in orig_terms():
            surfaces = [s for s in (zh, en, abbr) if s]
            if any(orig_mention(s, question) for s in surfaces):
                out.append((zh, en, abbr, surfaces))
        cache[question] = out
        return out

    def term_hit(doc, question):
        mentioned = mentioned_terms(question)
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
        opt_rows, opt_lat = run_all(qs, "C", warmup=5)
        opt_digest = digest(opt_rows)
    finally:
        rerank._term_hit = orig_term_hit

    def stats(lat):
        return {
            "mean_ms": round(statistics.mean(lat) * 1000, 3),
            "median_ms": round(statistics.median(lat) * 1000, 3),
            "p95_ms": round(p95(lat) * 1000, 3),
            "total_s": round(sum(lat), 3),
            "throughput_qps": round(len(lat) / sum(lat), 2),
        }

    out = {
        "n": len(qs),
        "identical_outputs": base_digest == opt_digest,
        "baseline_digest": base_digest,
        "optimized_digest": opt_digest,
        "baseline": stats(base_lat),
        "optimized": stats(opt_lat),
        "speedup_median": round(statistics.median(base_lat) / statistics.median(opt_lat), 2),
        "speedup_mean": round(statistics.mean(base_lat) / statistics.mean(opt_lat), 2),
        "terms": len(orig_terms()),
        "note": "同一 Context 配置（seed=7, inject_rate=0.15, mock），只替换 _term_hit 的实现。",
    }
    (ROOT / "optimization_benchmark.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
