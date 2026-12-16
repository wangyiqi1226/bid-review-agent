from __future__ import annotations
from app.config import settings
from app.runtime import get_db
from app.types import Hit


def retrieve(query:str,top_n:int |None=None,
             threshold:float |None=None,
             k_recall:int |None=None,
             where:dict |None=None)->list[Hit]:
    top_n=top_n or settings.rerank_top_n
    docs=get_db().similarity_search_with_score(query,k=top_n,filter=where or None)
    return [
        Hit(chunk_id=d.metadata.get("chunk_id",""),
            text=d.page_content,
            source=d.metadata.get("source",""),
            project_id=d.metadata.get("project_id",""),
            notice_type=d.metadata.get("notice_type",""),
            vector_dist=float(s))
        for d,s in docs
            ]