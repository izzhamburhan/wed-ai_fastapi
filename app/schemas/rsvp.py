from pydantic import BaseModel, Field, field_validator
from datetime import datetime
from typing import Optional
from uuid import UUID
from enum import Enum


class AttendanceStatus(str, Enum):
    ATTENDING = "attending"
    NOT_ATTENDING = "not-attending"
    MAYBE = "maybe"


class RsvpCreate(BaseModel):
    card_id: UUID
    guest_name: str = Field(..., min_length=2, max_length=255)
    attendance: AttendanceStatus
    message: Optional[str] = Field(None, max_length=1000)
    email: Optional[str] = None
    phone_number: Optional[str] = None

    @field_validator('guest_name')
    @classmethod
    def validate_guest_name(cls, v: str) -> str:
        if len(v.strip()) < 2:
            raise ValueError('Guest name must be at least 2 characters long')
        return v.strip()


class RsvpResponse(BaseModel):
    id: UUID
    card_id: UUID
    guest_name: str
    attendance: str
    message: Optional[str] = None
    email: Optional[str] = None
    phone_number: Optional[str] = None
    submitted_at: datetime

    class Config:
        from_attributes = True


class RsvpStatistics(BaseModel):
    total: int
    attending: int
    not_attending: int
    maybe: int


class RsvpListResponse(BaseModel):
    responses: list[RsvpResponse]
    statistics: RsvpStatistics
