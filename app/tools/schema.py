from __future__ import annotations
from pydantic import BaseModel, Field


class SearchNoticesArgs(BaseModel):
    """在已收录的招标/更正公告原文中检索。适用于条款、评分办法、废标情形、原文依据等需要看原文的问题。"""
    query: str = Field(..., description="检索问句，用完整陈述句，不要堆关键词")
    project_id: str | None = Field(None, description="限定单个项目编号，如 2026-ZFCG-001；不确定就留空")
    notice_type: str | None = Field(None, description="限定公告类型：招标公告 / 更正公告 / 招标文件 / 中标公告")
    top_k: int = Field(5, ge=1, le=10, description="返回条数")

class GetTenderFieldsArgs(BaseModel):
    """读取某项目的结构化字段：预算、投标截止时间、保证金、是否面向中小企业、资质要求。问数字时优先用它，不要从公告原文里猜。"""
    project_id: str = Field(..., description="项目编号，如 2026-ZFCG-001")

class ListCorrectionsArgs(BaseModel):
    """列出某项目全部更正公告及每次改了哪个字段、原值→新值。回答涉及时间、预算、资格前应先确认有没有更正。"""
    project_id: str = Field(..., description="项目编号")

class CheckQualificationsArgs(BaseModel):
    """把某项目的资格要求与企业资质库逐项核对，返回符合项与缺项。适用于"能不能投/够不够资格"。"""
    project_id: str = Field(..., description="项目编号")

class CalcDeadlineArgs(BaseModel):
    """以最新更正公告为准计算有效投标截止时间，返回剩余小时数与是否已截止。"""
    project_id: str = Field(..., description="项目编号")