import os

from fastapi import APIRouter, Depends, File, UploadFile, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.auth import (
    MessageResponse,
    Token,
    UserLogin,
    UserProfileUpdate,
    UserResponse,
    UserSignup,
)
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/signup", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def signup(data: UserSignup, db: Session = Depends(get_db)):
    """Register a new user with email and password."""
    user = AuthService.register_user(db, data)
    return user


@router.post("/login", response_model=Token)
def login(data: UserLogin, db: Session = Depends(get_db)):
    """Authenticate user and return JWT access token."""
    user = AuthService.authenticate_user(db, data.email, data.password)
    access_token = AuthService.create_token_for_user(user)
    return Token(access_token=access_token)


@router.get("/me", response_model=UserResponse)
def get_profile(current_user: User = Depends(get_current_user)):
    """Get the authenticated user's profile."""
    return current_user


@router.put("/profile", response_model=UserResponse)
def update_profile(
    data: UserProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update user profile (name, college, branch, year, skills)."""
    return AuthService.update_profile(db, current_user, data)


@router.post("/resume", response_model=UserResponse)
def upload_resume(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Upload or replace the user's resume (PDF/DOCX)."""
    return AuthService.upload_resume(db, current_user, file)


@router.delete("/resume", response_model=MessageResponse)
def delete_resume(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Remove the user's uploaded resume."""
    if current_user.resume_path and os.path.exists(current_user.resume_path):
        os.remove(current_user.resume_path)
    current_user.resume_path = None
    db.commit()
    db.refresh(current_user)
    return MessageResponse(message="Resume deleted successfully")
