from fastapi import APIRouter, Depends, status, BackgroundTasks
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.mock_test import (
    MockTestGenerateRequest,
    MockTestQuestionResponse,
    MockTestResponse,
    MockTestSubmitRequest,
    MockTestSubmitResponse,
    TestAttemptHistoryResponse,
)
from app.services.mock_test_service import MockTestService
from app.utils.email import send_email

router = APIRouter(prefix="/mock-tests", tags=["Mock Tests & AI Interview"])


def _to_question_response(q) -> MockTestQuestionResponse:
    return MockTestQuestionResponse(
        id=q["id"],
        question_text=q["question_text"],
        options=q["options"]
    )


def _to_test_response(test) -> MockTestResponse:
    mapped_sections = {}
    for sec_name, questions in test.questions.items():
        mapped_sections[sec_name] = [_to_question_response(q) for q in questions]

    return MockTestResponse(
        id=test.id,
        level=test.level,
        sections=mapped_sections,
        is_demo=getattr(test, "is_demo", False),
        created_at=test.created_at
    )


@router.post("/generate", response_model=MockTestResponse, status_code=status.HTTP_201_CREATED)
async def generate_mock_test(
    data: MockTestGenerateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Generate a new AI-based career guidance mock test containing Aptitude, Reasoning, Coding, and Verbal questions."""
    test = await MockTestService.generate_test(db, current_user, data)
    return _to_test_response(test)


@router.post("/{test_id}/submit", response_model=MockTestSubmitResponse)
def submit_mock_test(
    test_id: int,
    data: MockTestSubmitRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Submit answers for a generated mock test. Evaluates section percentages and overall score, saving the result."""
    attempt = MockTestService.submit_test(db, current_user, test_id, data)

    # Send test results email in background
    subject = f"Your Mock Test Results - {attempt.level.title()} Level"
    body = f"""Hi {current_user.full_name or 'there'},

You have successfully completed a mock test on CareerForge AI. Here is your score breakdown:

- Level: {attempt.level.title()}
- Overall Score: {attempt.overall_score}%

Section Breakdown:
- Aptitude: {attempt.section_scores.get('aptitude', 0)}%
- Reasoning: {attempt.section_scores.get('reasoning', 0)}%
- Coding: {attempt.section_scores.get('coding', 0)}%
- Verbal: {attempt.section_scores.get('verbal', 0)}%

Keep practicing to improve your technical and logical skills!

Best regards,
CareerForge AI Team
"""
    background_tasks.add_task(send_email, current_user.email, subject, body)

    return MockTestSubmitResponse(
        attempt_id=attempt.id,
        mock_test_id=attempt.mock_test_id,
        level=attempt.level,
        section_scores=attempt.section_scores,
        overall_score=attempt.overall_score,
        created_at=attempt.created_at,
    )


@router.get("/history", response_model=list[TestAttemptHistoryResponse])
def get_attempt_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Retrieve all mock test attempt history for the authenticated user."""
    history = MockTestService.get_history(db, current_user)
    return history
