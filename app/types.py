from __future__ import annotations
from dataclasses import dataclass
from pydantic import BaseModel,Field

@dataclass
class Hit:
    """一次命中。分数在同一个对象上逐层叠加，不来回转换Document。"""
    chunk_id: str
    text: str
    source: str
    project_id: str=""
    notice_type: str=""
    vector_dist: float |None=None
    bm25_score: float=0.0
    rrf_score: float=0.0
    rerank_score: float |None=None


class Citation(BaseModel):
    n: int
    source: str
    score: float
    snippet: str

class StepRecord(BaseModel):
    node: str
    tool: str |None=None
    args: dict=Field(default_factory=dict)
    ms: int = 0
    ok: bool=True
    reason: str |None=None

class AnswerResult(BaseModel):
    answer: str=""
    refused: bool=False
    citations: list[Citation]=Field(default_factory=list)
    rewritten: str=""
    recall_n: int=0
    threshold: float=0.0
    steps: list[StepRecord]=Field(default_factory=list)
    steps_count: int=0
    usage: dict=Field(default_factory=dict)