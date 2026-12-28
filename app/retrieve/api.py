from __future__ import annotations
import csv, re
from app.config import settings
from app.retrieve.hybrid import hybrid_search
from app.retrieve.rerank import rerank_hits
from app.types import Hit

_ID_RE = re.compile(r"\d{4}-[a-z]{2,}-\d{2,}", re.I)

def _known_projects() -> set[str]:
    with open(settings.data_dir / "tenders.csv", encoding="utf-8-sig", newline="") as f:
        return {r["project_id"].strip() for r in csv.DictReader(f)}

def retrieve(query: str, top_n: int | None = None,
             threshold: float | None = None,
             k_recall: int | None = None,
             where: dict | None = None) -> list[Hit]:
    ids = list(dict.fromkeys(i.upper() for i in _ID_RE.findall(query)))
    if ids:
        known = _known_projects()
        unknown = [i for i in ids if i not in known]
        if len(unknown) == len(ids):
            return []
        if len(ids) == 1:
            where = {**(where or {}), "project_id": ids[0]}
    hits = hybrid_search(query, k_recall=k_recall or settings.recall_k, where=where)
    return rerank_hits(query, hits, top_n=top_n, threshold=threshold)