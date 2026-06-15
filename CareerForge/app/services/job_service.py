from sqlalchemy.orm import Session

from app.models.job_listing import JobApplication, JobListing
from app.models.user import User
from app.schemas.job_listing import JobListingCreate, JobListingUpdate
from app.utils.exceptions import ConflictException, NotFoundException


class JobService:
    @staticmethod
    def create_job(db: Session, data: JobListingCreate) -> JobListing:
        job = JobListing(
            title=data.title,
            company_name=data.company_name,
            location=data.location,
            type=data.type.value,
            mode=data.mode.value,
            description=data.description,
        )
        db.add(job)
        db.commit()
        db.refresh(job)
        return job

    @staticmethod
    def get_job(db: Session, job_id: int) -> JobListing:
        job = db.query(JobListing).filter(JobListing.id == job_id).first()
        if not job:
            raise NotFoundException("Job listing not found")
        return job

    @staticmethod
    def update_job(db: Session, job_id: int, data: JobListingUpdate) -> JobListing:
        job = JobService.get_job(db, job_id)

        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            if value is not None:
                # Handle Enums if present
                if key in ("type", "mode"):
                    setattr(job, key, value.value)
                else:
                    setattr(job, key, value)

        db.commit()
        db.refresh(job)
        return job

    @staticmethod
    def delete_job(db: Session, job_id: int) -> None:
        job = JobService.get_job(db, job_id)
        db.delete(job)
        db.commit()

    @staticmethod
    def apply_to_job(db: Session, user: User, job_id: int) -> JobApplication:
        # Verify job listing exists
        job = JobService.get_job(db, job_id)

        # Check for duplicate applications
        existing = (
            db.query(JobApplication)
            .filter(
                JobApplication.user_id == user.id,
                JobApplication.job_listing_id == job_id,
            )
            .first()
        )
        if existing:
            raise ConflictException("You have already applied to this listing")

        # Create application log
        application = JobApplication(user_id=user.id, job_listing_id=job_id)
        db.add(application)

        # Increment application count atomically
        job.application_count += 1

        db.commit()
        db.refresh(application)
        return application

    @staticmethod
    def list_jobs(
        db: Session,
        type: str | None = None,
        mode: str | None = None,
        location: str | None = None,
    ) -> list[JobListing]:
        query = db.query(JobListing)
        if type:
            query = query.filter(JobListing.type == type)
        if mode:
            query = query.filter(JobListing.mode == mode)
        if location:
            query = query.filter(JobListing.location.ilike(f"%{location}%"))
        
        return query.order_by(JobListing.created_at.desc()).all()
