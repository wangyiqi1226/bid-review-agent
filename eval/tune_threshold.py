from __future__ import annotations
import json
from pathlib import Path
from app.retrieve.hybrid import hybrid_search
from app.retrieve.rerank import rerank_hits

rows=[json.loads(l) for l in Path("eval/golden.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]

pos,neg=[],[]
for r in rows:
    ranked=rerank_hits(r["question"],hybrid_search(r["question"]),top_n=1,threshold=-999)
    if not ranked:
        continue
    if r["type"]=="no_answer":
        neg.append(ranked[0].rerank_score)
    elif r["type"]!="correction":
        pos.append(ranked[0].rerank_score)

print(f"有答案 {len(pos)} 条 · 无答案 {len(neg)} 条")
best=(-99,-9)
for t in [-8,-7,-6,-5,-4,-3,-2,-1,0,1,2,3]:
    keep=sum(s>=t for s in pos) / max(len(pos),1)
    rej=sum(n<t for n in neg) / max(len(neg),1)
    print(f"t={t:>3}  保留率 {keep:.3f}  拒绝率 {rej:.3f}  合计 {keep + rej:.3f}")
    if keep+rej>best[1]:
        best=(t,keep+rej)

print(f"\n建议写回 .env：RERANK_THRESHOLD={best[0]}")