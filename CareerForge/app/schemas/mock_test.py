from datetime import datetime
from enum import Enum
from pydantic import BaseModel, ConfigDict, Field


class DifficultyLevel(str, Enum):
    BASIC = "basic"
    ADVANCED = "advanced"


class MockTestGenerateRequest(BaseModel):
    level: DifficultyLevel = DifficultyLevel.BASIC


class MockTestQuestionResponse(BaseModel):
    id: str
    question_text: str
    options: list[str] = Field(min_length=4, max_length=4)


class MockTestResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    level: str
    sections: dict[str, list[MockTestQuestionResponse]]
    is_demo: bool = False
    created_at: datetime


class MockTestSubmitRequest(BaseModel):
    answers: dict[str, str]  # Map of question ID to chosen option (e.g. "apt_1": "A")


class MockTestSubmitResponse(BaseModel):
    attempt_id: int
    mock_test_id: int | None
    level: str
    section_scores: dict[str, float]
    overall_score: float
    created_at: datetime


class TestAttemptHistoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    mock_test_id: int | None
    level: str
    section_scores: dict[str, float]
    overall_score: float
    created_at: datetime
