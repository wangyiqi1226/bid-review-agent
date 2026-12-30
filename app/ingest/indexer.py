from __future__ import annotations
from app.config import settings
from app.ingest.splitter import split_documents
from app.ingest.loader import load_documents
from app.runtime import get_db
import hashlib
import pickle
from pathlib import Path
import json

def stable_id(doc)->str:
    h=hashlib.sha1()
    for part in (doc.metadata.get("source",""),str(doc.metadata.get("chunk_seq","")),doc.page_content):
        h.update(part.encode("utf-8"))
        h.update(b"\x00")
    return h.hexdigest()

def sync(rebuild:bool=False,batch:int=64)->dict:
    db=get_db()
    chunks=split_documents(load_documents())
    for d in chunks:
        d.metadata["chunk_id"]=stable_id(d)

    if rebuild:
        ids=db.get(include=[])["ids"]
        if ids:
            db.delete(ids=ids)

    new={d.metadata["chunk_id"]: d for d in chunks}
    old=set(db.get(include=[])["ids"])
    to_delete=[i for i in old if i not in new]
    to_add=[i for i in new if i not in old]

    if to_delete:
        db.delete(ids=to_delete)
    for i in range(0,len(to_add),batch):
        part=to_add[i:i+batch]
        db.add_documents([new[x] for x in part],ids=part)
    rebuild_bm25(db)
    return {"added":len(to_add),"deleted":len(to_delete),"kept":len(old)-len(to_delete),"total":len(new)}


def rebuild_bm25(db=None)->int:
    db=db or get_db()
    data=db.get(include=["documents","metadatas"])
    payload={
        "ids":data["ids"],
        "texts":data["documents"],
        "sources":[(m or {}).get("source","") for m in data["metadatas"]],
        "metas":data["metadatas"]
    }
    Path(settings.bm25_path).parent.mkdir(parents=True,exist_ok=True)
    with open(settings.bm25_path,"wb") as f:
        pickle.dump(payload,f)
    return len(data["ids"])

def _manifest_path() -> Path:
    return Path(settings.bm25_path).parent / "index_manifest.json"

def corpus_fingerprint() -> str:
    h = hashlib.sha1()
    for p in sorted((settings.data_dir / "notices").glob("*.json")):
        h.update(p.name.encode("utf-8"))
        h.update(b"\x00")
        h.update(p.read_bytes())
        h.update(b"\x00")
    h.update(f"{settings.chunk_size}:{settings.chunk_overlap}:{settings.embed_model}:{settings.collection}".encode("utf-8"))
    return h.hexdigest()

def ensure_index() -> dict | None:
    fp = corpus_fingerprint()
    mp = _manifest_path()
    if mp.exists():
        try:
            if json.loads(mp.read_text(encoding="utf-8")).get("fingerprint") == fp:
                return None
        except Exception:
            pass
    res = sync(rebuild=False)
    mp.write_text(json.dumps({"fingerprint": fp, **res}, ensure_ascii=False), encoding="utf-8")
    print("[index] 检测到语料变化，已增量更新:", res)
    return res

if __name__=="__main__":
    print(sync(rebuild="--rebuild" in __import__("sys").argv))