import sys
import sqlite3
import json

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
from app.schemas.job_listing import JobListingCreate, JobListingUpdate
from app.services.job_service import JobService
from app.utils.exceptions import ConflictException, NotFoundException

# Use an in-memory SQLite database for test verification
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def run_tests():
    # 1. Create tables
    Base.metadata.create_all(bind=engine)
    print("[-] Database tables created successfully.")

    db = TestingSessionLocal()
    try:
        # 2. Seed a test User
        user = User(
            email="applicant@example.com",
            hashed_password="hashed_password",
            full_name="Bob Applicant",
            college="Test University",
            branch="Mechanical Engineering",
            year=4,
            skills=["CAD", "Python"],
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        print(f"[-] Seeded test user: ID={user.id}")

        # 3. Create job listing
        print("[-] Testing create_job...")
        create_data = JobListingCreate(
            title="Software Engineer Intern",
            company_name="TechCorp",
            location="Bangalore, India",
            type="internship",
            mode="remote",
            description="We are seeking a Python backend developer intern.",
        )
        job = JobService.create_job(db, create_data)
        print(f"[+] Created job listing: ID={job.id}, Title={job.title}, Company={job.company_name}")
        assert job.title == "Software Engineer Intern"
        assert job.company_name == "TechCorp"
        assert job.application_count == 0
        assert job.type == "internship"
        assert job.mode == "remote"

        # Create another offline job listing to test filtering
        create_data_2 = JobListingCreate(
            title="Data Analyst",
            company_name="DataInc",
            location="San Francisco, CA",
            type="job",
            mode="offline",
            description="Looking for a seasoned data analyst with SQL skills.",
        )
        job2 = JobService.create_job(db, create_data_2)
        print(f"[+] Created second job listing: ID={job2.id}, Title={job2.title}")

        # 4. Get job listing
        print("[-] Testing get_job...")
        fetched = JobService.get_job(db, job.id)
        assert fetched.id == job.id
        assert fetched.title == job.title
        print("[OK] Fetched job matches created job.")

        # 5. List and Filter job listings
        print("[-] Testing list_jobs filters...")
        
        # Test filter by type
        internships = JobService.list_jobs(db, type="internship")
        assert len(internships) == 1
        assert internships[0].id == job.id

        # Test filter by mode
        remote_listings = JobService.list_jobs(db, mode="remote")
        assert len(remote_listings) == 1
        assert remote_listings[0].id == job.id

        # Test filter by location substring (case-insensitive)
        bangalore_listings = JobService.list_jobs(db, location="banGalO")
        assert len(bangalore_listings) == 1
        assert bangalore_listings[0].location == "Bangalore, India"

        # Test filter with no matches
        empty_listings = JobService.list_jobs(db, location="London")
        assert len(empty_listings) == 0

        print("[OK] Job filtering assertions passed.")

        # 6. Update job listing
        print("[-] Testing update_job...")
        update_data = JobListingUpdate(
            title="Senior Backend Engineer Intern",
            location="Bangalore (Hybrid)",
            mode="offline",
        )
        updated = JobService.update_job(db, job.id, update_data)
        assert updated.title == "Senior Backend Engineer Intern"
        assert updated.location == "Bangalore (Hybrid)"
        assert updated.mode == "offline"  # Verify enum to value conversion
        print("[OK] Job update assertions passed.")

        # 7. Apply to job
        print("[-] Testing apply_to_job and atomic increments...")
        assert updated.application_count == 0
        app = JobService.apply_to_job(db, user, job.id)
        print(f"[+] Created application log: ID={app.id}")
        
        # Fetch job listing again to verify count incremented
        db.refresh(updated)
        print(f"    Application count after applying: {updated.application_count}")
        assert updated.application_count == 1
        print("[OK] Application count incremented successfully.")

        # 8. Test duplicate application prevention
        print("[-] Testing duplicate application constraint...")
        try:
            JobService.apply_to_job(db, user, job.id)
            print("[FAIL] Allowed duplicate application!")
            sys.exit(1)
        except ConflictException as e:
            print(f"[OK] Blocked duplicate application as expected: '{e.detail}'")

        # 9. Delete job listing
        print("[-] Testing delete_job...")
        JobService.delete_job(db, job2.id)
        try:
            JobService.get_job(db, job2.id)
            print("[FAIL] Found deleted job!")
            sys.exit(1)
        except NotFoundException:
            print("[OK] Deleted job is no longer retrievable.")

        print("\n[SUCCESS] All Job Referral service layer and filtering tests passed successfully!")

    finally:
        db.close()


if __name__ == "__main__":
    run_tests()
