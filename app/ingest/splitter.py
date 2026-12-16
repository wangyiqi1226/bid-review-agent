from __future__ import annotations
from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.config import settings
_splitter=RecursiveCharacterTextSplitter(
    chunk_size=settings.chunk_size,
    chunk_overlap=settings.chunk_overlap,
    separators=["\n\n", "\n", "。", "！", "？", "；", "，", " ", ""]
)


def split_documents(docs)->list:
    out,seq=[],{}
    for d in docs:
        src=d.metadata.get("source","")
        for part in _splitter.split_documents([d]) or [d]:
            part.metadata["chunk_seq"] = seq.get(src,0)
            seq[src]=seq.get(src,0)+1
            out.append(part)
    return out
