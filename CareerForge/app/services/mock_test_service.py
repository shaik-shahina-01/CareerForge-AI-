from sqlalchemy.orm import Session

from app.config import get_settings
from app.models.mock_test import MockTest, TestAttempt
from app.models.user import User
from app.schemas.mock_test import MockTestGenerateRequest, MockTestSubmitRequest
from app.utils.ai_client import generate_json_completion
from app.utils.exceptions import BadRequestException, NotFoundException

settings = get_settings()

MOCK_TEST_SYSTEM_PROMPT = """You are an expert examiner and technical recruiter.
Generate high-quality, challenging multiple-choice questions for career assessment.
Always respond with valid JSON only — no markdown fences, no extra text."""


class MockTestService:
    @staticmethod
    async def generate_test(db: Session, user: User, data: MockTestGenerateRequest) -> MockTest:
        prompt = f"""Generate a career mock test with level: {data.level.value}.
The test MUST contain exactly 4 sections: aptitude, reasoning, coding, and verbal.
For each section, generate exactly 3 multiple-choice questions.

Return JSON with this exact structure:
{{
  "sections": {{
    "aptitude": [
      {{
        "id": "apt_1",
        "question_text": "A detailed aptitude question",
        "options": ["Option A", "Option B", "Option C", "Option D"],
        "correct_option": "A"
      }}
    ],
    "reasoning": [
      {{
        "id": "reas_1",
        "question_text": "A detailed reasoning question",
        "options": ["Option A", "Option B", "Option C", "Option D"],
        "correct_option": "B"
      }}
    ],
    "coding": [
      {{
        "id": "cod_1",
        "question_text": "A detailed coding question",
        "options": ["Option A", "Option B", "Option C", "Option D"],
        "correct_option": "C"
      }}
    ],
    "verbal": [
      {{
        "id": "verb_1",
        "question_text": "A detailed verbal question",
        "options": ["Option A", "Option B", "Option C", "Option D"],
        "correct_option": "D"
      }}
    ]
  }}
}}

Rules:
- Generate EXACTLY 3 questions per section (12 questions total).
- level is '{data.level.value}'. If 'basic', questions should test core fundamentals. If 'advanced', they should test deep understanding, tricky corner cases, and advanced concepts.
- options must contain exactly 4 choices.
- correct_option must be exactly one of "A", "B", "C", or "D".
- All questions must be new, clear, and challenging.
"""

        ai_result = await generate_json_completion(
            prompt, MOCK_TEST_SYSTEM_PROMPT, error_context="mock test"
        )

        sections = ai_result.get("sections", {})
        required_sections = ["aptitude", "reasoning", "coding", "verbal"]
        for sec in required_sections:
            if sec not in sections or not isinstance(sections[sec], list) or len(sections[sec]) == 0:
                raise BadRequestException(f"AI failed to generate section: {sec}")
            
            for q in sections[sec]:
                if not all(k in q for k in ("id", "question_text", "options", "correct_option")):
                    raise BadRequestException(f"AI returned malformed question in section: {sec}")
                if len(q["options"]) != 4:
                    raise BadRequestException(f"AI question options must be exactly 4 in section: {sec}")
                if q["correct_option"] not in ("A", "B", "C", "D"):
                    raise BadRequestException(f"AI correct option must be A, B, C, or D in section: {sec}")

        mock_test = MockTest(
            user_id=user.id,
            level=data.level.value,
            questions=sections
        )
        db.add(mock_test)
        db.commit()
        db.refresh(mock_test)
        mock_test.is_demo = settings.demo_mode
        return mock_test

    @staticmethod
    def get_test(db: Session, user: User, test_id: int) -> MockTest:
        test = db.query(MockTest).filter(MockTest.id == test_id, MockTest.user_id == user.id).first()
        if not test:
            raise NotFoundException("Mock test not found")
        return test

    @staticmethod
    def submit_test(db: Session, user: User, test_id: int, data: MockTestSubmitRequest) -> TestAttempt:
        test = MockTestService.get_test(db, user, test_id)

        section_scores = {}
        total_correct = 0
        total_questions = 0

        sections = test.questions
        for section_name, questions in sections.items():
            correct_in_section = 0
            for q in questions:
                q_id = q["id"]
                correct_opt = q["correct_option"]
                user_opt = data.answers.get(q_id)
                if user_opt is not None and user_opt.strip().upper() == correct_opt.strip().upper():
                    correct_in_section += 1
            
            section_q_count = len(questions)
            if section_q_count > 0:
                score_percentage = round((correct_in_section / section_q_count) * 100, 2)
            else:
                score_percentage = 0.0
            
            section_scores[section_name] = score_percentage
            total_correct += correct_in_section
            total_questions += section_q_count

        overall_score = round((total_correct / total_questions) * 100, 2) if total_questions > 0 else 0.0

        attempt = TestAttempt(
            user_id=user.id,
            mock_test_id=test.id,
            level=test.level,
            section_scores=section_scores,
            overall_score=overall_score,
            user_answers=data.answers
        )
        db.add(attempt)
        db.commit()
        db.refresh(attempt)
        return attempt

    @staticmethod
    def get_history(db: Session, user: User) -> list[TestAttempt]:
        return (
            db.query(TestAttempt)
            .filter(TestAttempt.user_id == user.id)
            .order_by(TestAttempt.created_at.desc())
            .all()
        )
