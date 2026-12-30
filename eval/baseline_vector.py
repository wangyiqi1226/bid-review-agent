from __future__ import annotations
import json, statistics
from pathlib import Path
from collections import defaultdict
from app.runtime import get_db
from app.ingest.indexer import ensure_index

ensure_index()

def main():
    rows = [json.loads(l) for l in Path("eval/golden.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    db = get_db()
    hit, rr, corr, details = [], [], [], []
    by = defaultdict(lambda: {"hit": [], "rr": []})
    na_total = wrong = 0

    for i, r in enumerate(rows, 1):
        t = r["type"]
        q = r["question"]                      # 基线：不 rewrite
        docs = [d for d, _ in db.similarity_search_with_score(q, k=5)]   # 纯向量 top5
        sources = [d.metadata.get("source", "") for d in docs]

        if t == "no_answer":
            na_total += 1
            wrong += 1                         # 纯向量永远返回 5 条 → 无拒答
            ok = None
        else:
            ok = any(s in r["gold_sources"] for s in sources)
            rank = next((j + 1 for j, s in enumerate(sources) if s in r["gold_sources"]), None)
            hit.append(1.0 if ok else 0.0)
            rr.append(1.0 / rank if rank else 0.0)
            by[t]["hit"].append(1.0 if ok else 0.0)
            by[t]["rr"].append(1.0 / rank if rank else 0.0)
            if t == "correction":
                corr.append(1.0 if ok else 0.0)

        details.append({"id": r["id"], "type": t, "ok": ok, "sources": sources})
        print(f"[{i}/{len(rows)}] {r['id']} {t}")

    report = {
        "name": "M1 纯向量基线（无改写 / 无 where / 无 BM25 / 无 rerank / 无拒答）",
        "n": len(rows),
        "hit@5": round(statistics.mean(hit), 4),
        "mrr": round(statistics.mean(rr), 4),
        "correction_hit@5": round(statistics.mean(corr), 4),
        "refuse_acc": 0.0,
        "wrong_answer_rate": 1.0,
        "by_type": {t: {"n": len(v["hit"]),
                        "hit@5": round(statistics.mean(v["hit"]), 4),
                        "mrr": round(statistics.mean(v["rr"]), 4)} for t, v in by.items()},
    }
    Path("eval/reports/baseline_vector_60.json").write_text(
        json.dumps({"report": report, "details": details}, ensure_ascii=False, indent=2),
        encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
