from __future__ import annotations
from pathlib import Path
import json
from app.config import settings
from langchain_core.documents import Document

def _normalize(doc:Document)->Document:
    src=Path(doc.metadata.get("source","")).resolve()
    try:
        rel=src.relative_to(settings.data_dir.resolve()).as_posix()
    except ValueError:
        rel=src.as_posix()
    doc.metadata["source"]=rel
    return doc


def load_documents()->list[Document]:
    docs: list[Document]=[]
    for f in sorted((settings.data_dir / "notices").rglob("*.json")):
        raw=json.loads(f.read_text(encoding="utf-8"))
        meta={
            "source":str(f),
            "project_id":str(raw.get("project_id")),
            "notice_type":str(raw.get("notice_type")),
            "publish_date":str(raw.get("publish_date")),
            "region":str(raw.get("region")),
            "category":str(raw.get("category")),
            "url":str(raw.get("url",""))
        }
        text=f"{raw.get('title','')}\n\n{raw.get('text','')}".strip()
        docs.append(_normalize(Document(page_content=text,metadata=meta)))
    return docs