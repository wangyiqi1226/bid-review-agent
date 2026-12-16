from __future__ import annotations
from functools import lru_cache
from langchain_openai import ChatOpenAI
from app.config import settings
from app.config import settings


def get_llm(model:str |None=None,temperature:float = 0.0,streaming: bool=False)->ChatOpenAI:
    return ChatOpenAI(
        model=model or settings.llm_model,
        base_url=settings.base_url,
        api_key=settings.api_key,
        temperature=temperature,
        streaming=streaming,
        timeout=90,
        max_retries=3
    )


@lru_cache
def get_rewriter()->ChatOpenAI:
    return get_llm(settings.rewrite_model,0.0)

@lru_cache
def get_planner()->ChatOpenAI:
    return get_llm(settings.plan_model,0.0)

@lru_cache
def get_answerer()->ChatOpenAI:
    return get_llm(settings.llm_model,0.0,streaming=True)