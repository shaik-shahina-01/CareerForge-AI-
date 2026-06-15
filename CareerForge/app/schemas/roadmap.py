from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class CareerDomain(str, Enum):
    AI_ML = "ai_ml"
    WEB_DEV = "web_dev"
    APP_DEV = "app_dev"
    CLOUD = "cloud"
    DATA_SCIENCE = "data_science"
    DEVOPS = "devops"
    CYBERSECURITY = "cybersecurity"


class ExperienceLevel(str, Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


class RoadmapGenerateRequest(BaseModel):
    domain: CareerDomain
    experience_level: ExperienceLevel = ExperienceLevel.BEGINNER
    goals: str | None = Field(default=None, max_length=1000)


class RoadmapStep(BaseModel):
    order: int
    title: str
    description: str
    duration_weeks: int | None = None
    skills_gained: list[str] = []
    resources: list[str] = []
    milestones: list[str] = []


class RoadmapContent(BaseModel):
    title: str
    summary: str | None = None
    estimated_duration_weeks: int | None = None
    steps: list[RoadmapStep]


class RoadmapResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    domain: str
    experience_level: str
    title: str
    summary: str | None = None
    estimated_duration_weeks: int | None = None
    steps: list[RoadmapStep]
    goals: str | None = None
    is_demo: bool = False
    created_at: datetime


class RoadmapSummaryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    domain: str
    experience_level: str
    title: str
    summary: str | None = None
    estimated_duration_weeks: int | None = None
    step_count: int
    created_at: datetime
