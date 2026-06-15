from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ResumeAnalyzeRequest(BaseModel):
    job_description: str | None = Field(default=None, max_length=10000)


class ResumeAnalysisResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    filename: str | None = None
    ats_score: int = Field(ge=0, le=100)
    suggestions: list[str]
    missing_keywords: list[str]
    matched_keywords: list[str] = []
    summary: str | None = None
    job_description: str | None = None
    is_demo: bool = False
    created_at: datetime


class ResumeAnalysisSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    filename: str | None = None
    ats_score: int
    summary: str | None = None
    created_at: datetime
