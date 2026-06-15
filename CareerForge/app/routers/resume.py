from fastapi import APIRouter, Depends, File, Form, UploadFile, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.auth import MessageResponse
from app.schemas.resume import ResumeAnalysisResponse, ResumeAnalysisSummary
from app.services.resume_service import ResumeService

router = APIRouter(prefix="/resume", tags=["Resume Analyzer"])


def _to_response(analysis) -> ResumeAnalysisResponse:
    return ResumeAnalysisResponse(
        id=analysis.id,
        user_id=analysis.user_id,
        filename=analysis.filename,
        ats_score=analysis.ats_score,
        suggestions=analysis.suggestions,
        missing_keywords=analysis.missing_keywords or [],
        matched_keywords=analysis.matched_keywords or [],
        summary=analysis.summary,
        job_description=analysis.job_description,
        is_demo=getattr(analysis, "is_demo", False),
        created_at=analysis.created_at,
    )


@router.post("/analyze", response_model=ResumeAnalysisResponse, status_code=status.HTTP_201_CREATED)
async def analyze_resume(
    file: UploadFile = File(...),
    job_description: str | None = Form(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Upload a resume (PDF/DOCX), extract text, and run ATS analysis."""
    analysis = await ResumeService.analyze_upload(db, current_user, file, job_description)
    return _to_response(analysis)


@router.post("/analyze-saved", response_model=ResumeAnalysisResponse, status_code=status.HTTP_201_CREATED)
async def analyze_saved_resume(
    job_description: str | None = Form(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Analyze the resume already uploaded to the user's profile."""
    analysis = await ResumeService.analyze_saved(db, current_user, job_description)
    return _to_response(analysis)


@router.get("/analyses", response_model=list[ResumeAnalysisSummary])
def list_analyses(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List all past resume analyses for the authenticated user."""
    analyses = ResumeService.list_analyses(db, current_user)
    return [
        ResumeAnalysisSummary(
            id=a.id,
            filename=a.filename,
            ats_score=a.ats_score,
            summary=a.summary,
            created_at=a.created_at,
        )
        for a in analyses
    ]


@router.get("/analyses/{analysis_id}", response_model=ResumeAnalysisResponse)
def get_analysis(
    analysis_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get a specific resume analysis by ID."""
    analysis = ResumeService.get_analysis(db, current_user, analysis_id)
    return _to_response(analysis)


@router.delete("/analyses/{analysis_id}", response_model=MessageResponse)
def delete_analysis(
    analysis_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Delete a stored resume analysis."""
    ResumeService.delete_analysis(db, current_user, analysis_id)
    return MessageResponse(message="Resume analysis deleted successfully")
