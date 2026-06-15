from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models.resume_analysis import ResumeAnalysis
from app.models.user import User
from app.utils.ai_client import ATS_SYSTEM_PROMPT, build_ats_prompt, generate_json_completion
from app.utils.exceptions import BadRequestException, NotFoundException
from app.utils.resume_parser import (
    extract_text_from_bytes,
    extract_text_from_path,
    read_upload_file,
)

settings = get_settings()


class ResumeService:
    @staticmethod
    async def _analyze_text(
        db: Session,
        user: User,
        resume_text: str,
        filename: str | None,
        job_description: str | None,
    ) -> ResumeAnalysis:
        prompt = build_ats_prompt(resume_text, job_description)
        ai_result = await generate_json_completion(
            prompt, ATS_SYSTEM_PROMPT, error_context="resume analysis"
        )

        ats_score = ai_result.get("ats_score")
        if ats_score is None:
            raise BadRequestException("AI did not return an ATS score")

        ats_score = max(0, min(100, int(ats_score)))

        analysis = ResumeAnalysis(
            user_id=user.id,
            filename=filename,
            job_description=job_description,
            ats_score=ats_score,
            suggestions=ai_result.get("suggestions", []),
            missing_keywords=ai_result.get("missing_keywords", []),
            matched_keywords=ai_result.get("matched_keywords", []),
            summary=ai_result.get("summary"),
        )
        db.add(analysis)
        db.commit()
        db.refresh(analysis)
        analysis.is_demo = settings.demo_mode
        return analysis

    @staticmethod
    async def analyze_upload(
        db: Session,
        user: User,
        file: UploadFile,
        job_description: str | None,
    ) -> ResumeAnalysis:
        content, extension = await read_upload_file(file)
        if len(content) > settings.max_upload_size_bytes:
            raise BadRequestException(
                f"File too large. Maximum size is {settings.max_upload_size_mb}MB"
            )

        resume_text = extract_text_from_bytes(content, extension)
        return await ResumeService._analyze_text(
            db, user, resume_text, file.filename, job_description
        )

    @staticmethod
    async def analyze_saved(
        db: Session,
        user: User,
        job_description: str | None,
    ) -> ResumeAnalysis:
        if not user.resume_path:
            raise BadRequestException(
                "No resume on profile. Upload one via POST /auth/resume or use POST /resume/analyze."
            )

        resume_text = extract_text_from_path(user.resume_path)
        from pathlib import Path

        filename = Path(user.resume_path).name
        return await ResumeService._analyze_text(
            db, user, resume_text, filename, job_description
        )

    @staticmethod
    def list_analyses(db: Session, user: User) -> list[ResumeAnalysis]:
        return (
            db.query(ResumeAnalysis)
            .filter(ResumeAnalysis.user_id == user.id)
            .order_by(ResumeAnalysis.created_at.desc())
            .all()
        )

    @staticmethod
    def get_analysis(db: Session, user: User, analysis_id: int) -> ResumeAnalysis:
        analysis = (
            db.query(ResumeAnalysis)
            .filter(ResumeAnalysis.id == analysis_id, ResumeAnalysis.user_id == user.id)
            .first()
        )
        if not analysis:
            raise NotFoundException("Resume analysis not found")
        return analysis

    @staticmethod
    def delete_analysis(db: Session, user: User, analysis_id: int) -> None:
        analysis = ResumeService.get_analysis(db, user, analysis_id)
        db.delete(analysis)
        db.commit()
