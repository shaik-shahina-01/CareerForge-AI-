import os
import uuid
from pathlib import Path

from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models.user import User
from app.schemas.auth import UserProfileUpdate, UserSignup
from app.utils.exceptions import (
    BadRequestException,
    ConflictException,
    CredentialsException,
    NotFoundException,
)
from app.utils.security import create_access_token, hash_password, verify_password

settings = get_settings()

ALLOWED_RESUME_EXTENSIONS = {".pdf", ".docx"}


class AuthService:
    @staticmethod
    def register_user(db: Session, data: UserSignup) -> User:
        existing = db.query(User).filter(User.email == data.email).first()
        if existing:
            raise ConflictException("Email already registered")

        user = User(
            email=data.email,
            hashed_password=hash_password(data.password),
            full_name=data.full_name,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def authenticate_user(db: Session, email: str, password: str) -> User:
        user = db.query(User).filter(User.email == email).first()
        if not user or not verify_password(password, user.hashed_password):
            raise CredentialsException("Invalid email or password")
        return user

    @staticmethod
    def create_token_for_user(user: User) -> str:
        return create_access_token(data={"sub": str(user.id)})

    @staticmethod
    def get_user_by_id(db: Session, user_id: int) -> User:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise NotFoundException("User not found")
        return user

    @staticmethod
    def update_profile(db: Session, user: User, data: UserProfileUpdate) -> User:
        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(user, field, value)
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def upload_resume(db: Session, user: User, file: UploadFile) -> User:
        if not file.filename:
            raise BadRequestException("No file provided")

        extension = Path(file.filename).suffix.lower()
        if extension not in ALLOWED_RESUME_EXTENSIONS:
            raise BadRequestException("Only PDF and DOCX files are allowed")

        content = file.file.read()
        if len(content) > settings.max_upload_size_bytes:
            raise BadRequestException(
                f"File too large. Maximum size is {settings.max_upload_size_mb}MB"
            )

        upload_dir = Path(settings.upload_dir)
        upload_dir.mkdir(parents=True, exist_ok=True)

        if user.resume_path and os.path.exists(user.resume_path):
            os.remove(user.resume_path)

        filename = f"{user.id}_{uuid.uuid4().hex}{extension}"
        file_path = upload_dir / filename

        with open(file_path, "wb") as f:
            f.write(content)

        user.resume_path = str(file_path)
        db.commit()
        db.refresh(user)
        return user
