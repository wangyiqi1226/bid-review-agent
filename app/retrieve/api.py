from __future__ import annotations
from app.config import settings
from app.retrieve import hybrid_search
from app.retrieve.rerank import rerank_hits
from app.types import Hit


def retrieve(query:str,top_n:int |None=None,
             threshold:float |None=None,
             k_recall:int |None=None,
             where:dict |None=None)->list[Hit]:
    """向量 + BM25 混合召回（带 where 过滤）→ RRF → 交叉编码器重排 + 阈值拒答。"""
    hits=hybrid_search(query,k_recall=k_recall or settings.recall_k,where=where)
    return rerank_hits(query,hits,top_n=top_n,threshold=threshold)