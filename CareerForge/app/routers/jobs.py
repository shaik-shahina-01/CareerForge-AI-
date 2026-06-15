from fastapi import APIRouter, Depends, Query, status, BackgroundTasks
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.auth import MessageResponse
from app.schemas.job_listing import (
    JobApplicationResponse,
    JobListingCreate,
    JobListingMode,
    JobListingResponse,
    JobListingType,
    JobListingUpdate,
)
from app.services.job_service import JobService
from app.utils.email import send_email

router = APIRouter(prefix="/jobs", tags=["Jobs & Internships"])


@router.post("", response_model=JobListingResponse, status_code=status.HTTP_201_CREATED)
def create_job_listing(
    data: JobListingCreate,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Create a new job or internship listing."""
    job = JobService.create_job(db, data)

    # Send confirmation email to job poster
    subject = f"Listing Posted: {job.title} at {job.company_name}"
    body = f"""Hi {current_user.full_name or 'there'},

Your listing for "{job.title}" at {job.company_name} has been successfully posted on CareerForge AI!

Details:
- Type: {job.type.title()}
- Mode: {job.mode.title()}
- Location: {job.location}

Best regards,
CareerForge AI Team
"""
    background_tasks.add_task(send_email, current_user.email, subject, body)

    return job


@router.get("", response_model=list[JobListingResponse])
def list_job_listings(
    type: JobListingType | None = Query(None, description="Filter by type (job/internship)"),
    mode: JobListingMode | None = Query(None, description="Filter by mode (remote/offline)"),
    location: str | None = Query(None, description="Filter by location (case-insensitive substring)"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List job/internship listings with optional filters for type, mode, and location."""
    type_val = type.value if type else None
    mode_val = mode.value if mode else None
    jobs = JobService.list_jobs(db, type_val, mode_val, location)
    return jobs


@router.get("/{job_id}", response_model=JobListingResponse)
def get_job_listing(
    job_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Retrieve details of a specific job/internship listing by ID."""
    job = JobService.get_job(db, job_id)
    return job


@router.put("/{job_id}", response_model=JobListingResponse)
def update_job_listing(
    job_id: int,
    data: JobListingUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update details of a specific job/internship listing."""
    job = JobService.update_job(db, job_id, data)
    return job


@router.delete("/{job_id}", response_model=MessageResponse)
def delete_job_listing(
    job_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Delete a specific job/internship listing."""
    JobService.delete_job(db, job_id)
    return MessageResponse(message="Job listing deleted successfully")


@router.post("/{job_id}/apply", response_model=JobApplicationResponse, status_code=status.HTTP_201_CREATED)
def apply_to_job_listing(
    job_id: int,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Apply to a job or internship listing. Increments listing's application count and logs application history."""
    application = JobService.apply_to_job(db, current_user, job_id)

    # Fetch job details to include in email
    job = JobService.get_job(db, job_id)

    # Send application confirmation email
    subject = f"Application Confirmed: {job.title} at {job.company_name}"
    body = f"""Hi {current_user.full_name or 'there'},

You have successfully applied to the following opportunity on CareerForge AI:

- Position: {job.title}
- Company: {job.company_name}
- Location: {job.location}
- Mode: {job.mode.title()}

Your application details have been shared with the recruiter. Good luck!

Best regards,
CareerForge AI Team
"""
    background_tasks.add_task(send_email, current_user.email, subject, body)

    return application
