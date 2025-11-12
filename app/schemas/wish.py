from pydantic import BaseModel, Field, field_validator
from datetime import datetime
from typing import Optional
from uuid import UUID


class WishCreate(BaseModel):
    card_id: UUID
    guest_name: str = Field(..., min_length=2, max_length=255)
    message: str = Field(..., min_length=1, max_length=500)

    @field_validator('guest_name')
    @classmethod
    def validate_guest_name(cls, v: str) -> str:
        if len(v.strip()) < 2:
            raise ValueError('Guest name must be at least 2 characters long')
        return v.strip()

    @field_validator('message')
    @classmethod
    def validate_message(cls, v: str) -> str:
        if len(v.strip()) < 1:
            raise ValueError('Message cannot be empty')
        if len(v) > 500:
            raise ValueError('Message cannot exceed 500 characters')
        return v.strip()


class WishResponse(BaseModel):
    id: UUID
    card_id: UUID
    guest_name: str
    message: str
    submitted_at: datetime
    approved: bool

    class Config:
        from_attributes = True


class WishListResponse(BaseModel):
    wishes: list[WishResponse]
    pagination: dict
