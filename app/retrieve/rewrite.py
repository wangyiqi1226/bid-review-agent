from __future__ import annotations
from langchain_core.messages import BaseMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate,MessagePromptTemplate
from app.llm import get_rewriter

_PROMPT = ChatPromptTemplate.from_messages([
    ("system",
     "你是招投标检索问句改写器。结合对话历史，把用户最新问题改写成一条可以独立检索的完整问句。"
     "保留原问题里的项目编号、日期、金额、资质名称、字段名（如 2026-ZFCG-001、投标截止时间），"
     "不要改变原意。只输出改写后的问句，不要解释，不要回答问题。"
     "如果原问题已经完整，原样输出。"),
    MessagesPlaceholder("history"),
    ("human", "{question}"),
])

_chain=_PROMPT | get_rewriter() | StrOutputParser()

def rewrite(question:str,history:list[BaseMessage] | None=None)->str:
    try:
        out=_chain.invoke({"question":question,"history":history or []}).strip()
        return (out or question)[:200]
    except Exception:
        return question