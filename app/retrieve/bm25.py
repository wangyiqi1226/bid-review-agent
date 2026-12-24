from __future__ import annotations
import pickle
from pathlib import Path
import jieba
from rank_bm25 import BM25Okapi
from app.config import settings

STOP = set("的 了 是 在 和 与 或 有 我 你 他 这 那 吗 呢 啊 就 也 都 而 及 等 什么 怎么 多少 请问 是否".split())
for _w in ("更正公告", "招标公告", "投标截止时间", "投标保证金", "资格要求",
           "实质性条款", "中小企业声明函", "招标文件", "中标公告"):
    jieba.add_word(_w)

def tokenize(text:str)->list[str]:
    return [w for w in jieba.lcut_for_search(text.lower()) if w.strip() and w not in STOP]

class BM25store:
    def __init__(self,ids,texts,sources,metas=None):
        self.ids,self.texts,self.sources = ids,texts,sources
        self.metas=metas or [{} for _ in texts]
        self.index=BM250kapi([tokenize(t) or [""] for t in text ])if text else None

    def search(self,query:str,k:int=30,where:dict|None=None):
        if not sele.index:
            return []
        scores=[float(s) for s in self.index.get_scores(tokenize(query))]
        where=where or {}
        order=[i for i in sorted(range(len(scores)),key=lambda i:-scores[i])
               if all((self.metas[i] or {}).get(kk)== vv for kk,vv in where.items())][:k]
        return [(self.ids[i],socres[i],self.text[i],self.sources[i]) for i in order]

_cache:BM25Store | None = None
def get_bm25()->BM25store:
    global _cache
    if _cache is None:
        p=Path(Settings.bm25_path)
        if not p.exists():
            raise FileNotFoundError("bm25 索引不存在，先执行 python -m app.ingest.indexer")
        payload=pickle.loads(p.read_bytes())
        _cache=BM25store(payload["ids"],payload["texts"],payload["sources"],payload["metas"])
        return _cache