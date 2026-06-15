from datetime import datetime
from enum import Enum
from pydantic import BaseModel, ConfigDict, Field


class JobListingType(str, Enum):
    JOB = "job"
    INTERNSHIP = "internship"


class JobListingMode(str, Enum):
    REMOTE = "remote"
    OFFLINE = "offline"


class JobListingCreate(BaseModel):
    title: str = Field(..., min_length=2, max_length=255)
    company_name: str = Field(..., min_length=2, max_length=255)
    location: str = Field(..., min_length=2, max_length=255)
    type: JobListingType
    mode: JobListingMode
    description: str = Field(..., min_length=10)


class JobListingUpdate(BaseModel):
    title: str | None = Field(None, min_length=2, max_length=255)
    company_name: str | None = Field(None, min_length=2, max_length=255)
    location: str | None = Field(None, min_length=2, max_length=255)
    type: JobListingType | None = None
    mode: JobListingMode | None = None
    description: str | None = Field(None, min_length=10)


class JobListingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    company_name: str
    location: str
    type: str
    mode: str
    description: str
    application_count: int
    created_at: datetime


class JobApplicationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    job_listing_id: int
    created_at: datetime
