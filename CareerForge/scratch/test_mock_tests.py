import asyncio
import json
import sqlite3
import sys
from unittest.mock import AsyncMock, patch

# Register SQLite adapters for list and dict so SQLite can store lists/dicts as JSON strings
sqlite3.register_adapter(list, lambda l: json.dumps(l))
sqlite3.register_adapter(dict, lambda d: json.dumps(d))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.dialects.postgresql import ARRAY, JSONB

# Register SQLite compilation rules for Postgres-specific datatypes
@compiles(ARRAY, "sqlite")
def compile_array_sqlite(element, compiler, **kw):
    return "TEXT"


@compiles(JSONB, "sqlite")
def compile_jsonb_sqlite(element, compiler, **kw):
    return "TEXT"


# Set up path to import app modules correctly
sys.path.append(".")

from app.database import Base
from app.models.user import User
from app.schemas.mock_test import MockTestGenerateRequest, MockTestSubmitRequest
from app.services.mock_test_service import MockTestService

# Use an in-memory SQLite database for test verification
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


async def run_tests():
    # 1. Create tables
    Base.metadata.create_all(bind=engine)
    print("[-] Database tables created successfully.")

    db = TestingSessionLocal()
    try:
        # 2. Seed a test User
        user = User(
            email="test_user@example.com",
            hashed_password="hashed_password",
            full_name="Alice Test",
            college="Test College",
            branch="Computer Science",
            year=3,
            skills=["Python", "SQL"],
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        print(f"[-] Seeded test user: ID={user.id}, Email={user.email}")

        # 3. Define a mock AI response
        mock_ai_json = {
            "sections": {
                "aptitude": [
                    {
                        "id": "apt_1",
                        "question_text": "What is 2 + 2?",
                        "options": ["3", "4", "5", "6"],
                        "correct_option": "B",
                    },
                    {
                        "id": "apt_2",
                        "question_text": "Solve 10 * 5",
                        "options": ["40", "45", "50", "55"],
                        "correct_option": "C",
                    },
                    {
                        "id": "apt_3",
                        "question_text": "Find 20% of 150",
                        "options": ["20", "25", "30", "35"],
                        "correct_option": "C",
                    },
                ],
                "reasoning": [
                    {
                        "id": "reas_1",
                        "question_text": "If A > B and B > C, then:",
                        "options": ["A > C", "C > A", "A = C", "None"],
                        "correct_option": "A",
                    },
                    {
                        "id": "reas_2",
                        "question_text": "Complete the sequence: 2, 4, 8, 16, ...",
                        "options": ["20", "24", "30", "32"],
                        "correct_option": "D",
                    },
                    {
                        "id": "reas_3",
                        "question_text": "Identify the odd one out",
                        "options": ["Apple", "Orange", "Banana", "Carrot"],
                        "correct_option": "D",
                    },
                ],
                "coding": [
                    {
                        "id": "cod_1",
                        "question_text": "What does print(type([])) output?",
                        "options": ["list", "<class 'list'>", "[]", "Error"],
                        "correct_option": "B",
                    },
                    {
                        "id": "cod_2",
                        "question_text": "Which is a mutable datatype in Python?",
                        "options": ["tuple", "list", "str", "int"],
                        "correct_option": "B",
                    },
                    {
                        "id": "cod_3",
                        "question_text": "Complexity of binary search is:",
                        "options": ["O(1)", "O(n)", "O(log n)", "O(n log n)"],
                        "correct_option": "C",
                    },
                ],
                "verbal": [
                    {
                        "id": "verb_1",
                        "question_text": "Choose the synonym of 'Happy'",
                        "options": ["Sad", "Joyful", "Angry", "Tired"],
                        "correct_option": "B",
                    },
                    {
                        "id": "verb_2",
                        "question_text": "Complete: She ___ a teacher.",
                        "options": ["is", "am", "are", "be"],
                        "correct_option": "A",
                    },
                    {
                        "id": "verb_3",
                        "question_text": "Antonym of 'Hot' is:",
                        "options": ["Warm", "Spicy", "Cold", "Boiling"],
                        "correct_option": "C",
                    },
                ],
            }
        }

        # 4. Generate test using Mocked generate_json_completion
        print("[-] Testing generate_test...")
        with patch("app.services.mock_test_service.generate_json_completion", new_callable=AsyncMock) as mock_complete:
            mock_complete.return_value = mock_ai_json
            
            gen_req = MockTestGenerateRequest(level="basic")
            test = await MockTestService.generate_test(db, user, gen_req)
            
            print(f"[+] Successfully generated test: ID={test.id}, Level={test.level}")
            assert test.level == "basic"
            # Since SQLite stores as string, SQLAlchemy will return it as list/dict parsed or raw depending on type.
            # Let's verify that the structure is present (if stored as JSON string, we can parse or SQLAlchemy does it)
            # Actually, because JSONB maps to JSON, SQLAlchemy's JSON deserializes it automatically!
            assert "aptitude" in test.questions
            assert len(test.questions["aptitude"]) == 3
            print("[OK] Generation asserts passed.")

        # 5. Submit answers and verify scores
        print("[-] Testing submit_test...")
        # We will submit answers:
        # Aptitude: 3/3 correct -> 100%
        # Reasoning: 2/3 correct -> reas_1: A (correct), reas_2: D (correct), reas_3: A (wrong, should be D) -> 66.67%
        # Coding: 1/3 correct -> cod_1: B (correct), cod_2: A (wrong), cod_3: A (wrong) -> 33.33%
        # Verbal: 0/3 correct -> verb_1: A (wrong), verb_2: B (wrong), verb_3: A (wrong) -> 0%
        # Overall correct answers: 3 + 2 + 1 + 0 = 6 out of 12 -> 50.00%
        submit_req = MockTestSubmitRequest(
            answers={
                "apt_1": "B",
                "apt_2": "C",
                "apt_3": "C",
                "reas_1": "A",
                "reas_2": "D",
                "reas_3": "A",
                "cod_1": "B",
                "cod_2": "A",
                "cod_3": "A",
                "verb_1": "A",
                "verb_2": "B",
                "verb_3": "A",
            }
        )

        attempt = MockTestService.submit_test(db, user, test.id, submit_req)
        print(f"[+] Submitted answers. Attempt ID={attempt.id}")
        print(f"    Scores breakdown: {attempt.section_scores}")
        print(f"    Overall Score: {attempt.overall_score}%")

        assert attempt.section_scores["aptitude"] == 100.0
        assert attempt.section_scores["reasoning"] == 66.67
        assert attempt.section_scores["coding"] == 33.33
        assert attempt.section_scores["verbal"] == 0.0
        assert attempt.overall_score == 50.0
        print("[OK] Submission scoring asserts passed.")

        # 6. Check history
        print("[-] Testing get_history...")
        history = MockTestService.get_history(db, user)
        assert len(history) == 1
        assert history[0].id == attempt.id
        print(f"[OK] History check passed (Attempts count: {len(history)}).")
        
        print("\n[SUCCESS] All Mock Test service layer and grading logic tests passed successfully!")

    finally:
        db.close()


if __name__ == "__main__":
    asyncio.run(run_tests())
