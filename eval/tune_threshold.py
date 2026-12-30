from __future__ import annotations
import json
from pathlib import Path
from langchain_core.messages import HumanMessage
from app.retrieve.api import retrieve
from app.retrieve.rewrite import rewrite
from app.ingest.indexer import ensure_index
ensure_index()

rows=[json.loads(l) for l in Path("eval/golden.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]

def _query(r):
    hist=[HumanMessage(content=m["content"]) for m in r.get("history",[]) if m.get("role")=="user"]
    return rewrite(r["question"],hist) if hist else r["question"]

pos,neg=[],[]
for r in rows:
    q=_query(r)
    hits=retrieve(q,top_n=1,threshold=0.0)
    s=hits[0].rerank_score if hits else 0.0
    if r["type"]=="no_answer":
        neg.append((s,r["id"],q))
    elif r["type"]!="correction":
        pos.append((s,r["id"],q))

print(f"有答案 {len(pos)} 条 · 无答案 {len(neg)} 条")
print("pos 最低 5 条:", [(round(s,3),i) for s,i,_ in sorted(pos)[:5]])
print("neg 最高 5 条:", [(round(s,3),i) for s,i,_ in sorted(neg)[-5:]])

grid=[round(0.05*i,2) for i in range(1,20)]
for t in grid:
    keep=sum(s>=t for s,_,_ in pos)/max(len(pos),1)
    rej =sum(s<t for s,_,_ in neg)/max(len(neg),1)
    print(f"t={t:.2f}  保留率 {keep:.3f}  拒绝率 {rej:.3f}  合计 {keep+rej:.3f}")

ok=[t for t in grid if sum(s>=t for s,_,_ in pos)/len(pos)>=0.95]
print("保留率≥0.95 的候选阈值:", ok)
