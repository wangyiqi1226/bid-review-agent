from __future__ import annotations
from pathlib import Path
from pydantic_settings import BaseSettings,SettingsConfigDict

ROOT = Path(__file__).resolve().parent.parent

class Settings(BaseSettings):
    model_config=SettingsConfigDict(
        env_file=str(ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore"
    )

    deepseek_api_key:str
    llm_model: str="deepseek-flash"
    rewrite_model: str="deepseek-flash"
    plan_model: str="deepseek-flash"
    base_url: str="https://api.deepseek.com"

    data_dir: Path=ROOT / "data"
    db_dir: Path=ROOT / "chroma_db"
    bm25_path: Path=ROOT / "chroma_db" / "bm25.pkl"
    memory_db: Path=ROOT / "chat.db"
    company_profile: Path=ROOT / "data" / "company_profile.json"
    log_dir: Path=ROOT / "logs"
    report_dir: Path=ROOT / "eval" / "reports"

    embed_model: str="C:/Users/24005/.cache/modelscope/models/BAAI--bge-m3/snapshots/master"
    rerank_model: str="C:/Users/24005/.cache/modelscope/models/models/BAAI--bge-reranker-v2-m3/snapshots/master"

    collection: str="notices"
    chunk_size: int=400
    chunk_overlap: int=80
    recall_k: int=30
    rerank_top_n: int=5
    rerank_threshold: float=-2.0  #由eval/tune_threshold.py在golden.jsonl上扫出

    max_steps: int=6
    window: int=8
    summarize_every: int=10

settings = Settings()
for _p in (settings.db_dir,settings.log_dir,settings.report_dir):
    _p.mkdir(parents=True,exist_ok=True)