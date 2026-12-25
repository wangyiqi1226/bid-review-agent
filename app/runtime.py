from __future__ import annotations
from functools import lru_cache
from app.config import settings
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.cross_encoders import HuggingFaceCrossEncoder


@lru_cache
def get_embeddings()->HuggingFaceEmbeddings:
    return HuggingFaceEmbeddings(
        model=settings.embed_model,
        model_kwargs={"device":"cpu"},
        encode_kwargs={"normalize_embeddings":True}
    )


@lru_cache
def get_db()->Chroma:
    return Chroma(
        collection_name=settings.collection,
        persist_directory=str(settings.db_dir),
        embedding_function=get_embeddings(),
        collection_metadata={"hnsw:space":"cosine"}
    )

@lru_cache
def get_reranker()->HuggingFaceCrossEncoder:
    return HuggingFaceCrossEncoder(
        model_name=settings.rerank_model
    )