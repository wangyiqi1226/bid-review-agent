from __future__ import annotations
from app.config import settings
from app.retrieve.bm25 import get_bm25
from app.runtime import get_db
from app.types import Hit

def rrf(rankings:list[list[str]],k:int=60,weights:list[float] |None=None):
    weights=weights or [1.0] * len(rankings)
    acc:dict[str,float]={}
    for w,ranking in zip(weights,rankings):
        for rank,doc_id in enumerate(ranking,start=1):
            acc[doc_id] = acc.get(doc_id,0.0) +w/(k+rank)
    return sorted(acc.items(),key=lambda x: -x[1])

def hybrid_search(query:str,k_recall:int | None=None,
                  k_final:int | None=None,
                  w_vec:float=1.0,w_bm25:float=1.0,
                  where:dict | None=None)->list[Hit]:
    k_recall=k_recall or settings.recall_k
    k_final=k_final or settings.rerank_top_n
    where=where or None
    pool:dict[str,Hit]={}
    vec_rank=[]
    for doc,dist in get_db().similarity_search_with_score(query,k=k_recall,filter=where):
        cid=doc.metadata.get("chunk_id") or f"v{len(pool)}"
        pool.setdefault(cid,Hit(chunk_id=cid,text=doc.page_content,
                                source=doc.metadata.get("source",""),
                                project_id=doc.metadata.get("project_id",""),
                                notice_type=doc.metadata.get("notice_type",""),
                                vector_dist=float(dist)))
        vec_rank.append(cid)

    bm_rank=[]
    for cid,score,text,source in get_bm25().search(query,k=k_recall,where=where):
        pool.setdefault(cid,Hit(chunk_id=cid,text=text,source=source))
        pool[cid].bm25_score=score
        bm_rank.append(cid)

    hits=[]
    for cid,score in rrf([vec_rank,bm_rank],k=60,weights=[w_vec,w_bm25])[:k_final]:
        pool[cid].rrf_score=score
        hits.append(pool[cid])
    return hits