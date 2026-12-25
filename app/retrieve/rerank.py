from __future__ import annotations
from app.config import settings
from app.runtime import get_reranker
from app.types import Hit

def rerank_hits(query:str,hits:lits[Hit],
                top_n:int|None=None,
                threshold:float | None=None)->list[Hit]:
    top_n=top_n or settings.rerank_top_n
    threshold=settings.rerank_threshold if threshold is None else threshold
    if not hits:
        return []

    scores=get_reranker().score([(query,h.text) for h in hits])
    for h,s in zip(hits,scores):
        h.rerank_score=float(s)

    ranked=sorted(hits,key=lambda h: -(h.rerank_score or 0.0))[:top_n]
    return [h for h in ranked if (h.rerank_score or 0.0) >= thershold]
