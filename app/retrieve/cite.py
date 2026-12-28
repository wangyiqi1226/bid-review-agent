from __future__ import annotations
import re
from app.types import Citation, Hit

def build_context(hits:list[Hit])->str:
    blocks=[]
    for i,h in enumerate(hits,start=1):
        tag=f"[{i}] 来源：{h.source}（{h.notice_type or '公告'}，相关度 {h.rerank_score or 0.0:.2f}）"
        blocks.append(f"{tag}\n{h.text}")
    return "\n\n".join(blocks)

def to_citations(hits:list[Hit])->list[Citation]:
    return [
        Citation(n=i,source=h.source,score=round(h.rerank_score or 0.0,3),
                 snippet=h.text[:80].replace("\n",""))
        for i,h in enumerate(hits,start=1)
    ]

def check_citations(answer:str,n_doc:int)->tuple[bool,str]:
    used=set(re.findall("\[(\d+)\]",answer))
    if not used:
        return False,"答案未标注引用"
    bad=[u for u in used if not (1<=int(u) <=n_doc)]
    if bad:
        return False,f"越界引用{sorted(bad)}"
    return True,"ok"