from pydantic import BaseModel, Field, field_validator
from datetime import datetime
from typing import Optional, List
from uuid import UUID


class EventScheduleItem(BaseModel):
    event_name: str = Field(..., min_length=2, max_length=255)
    event_time: str = Field(..., min_length=1, max_length=100)
    event_description: Optional[str] = None
    display_order: int


class EventScheduleResponse(EventScheduleItem):
    id: UUID
    card_id: UUID

    class Config:
        from_attributes = True


class WeddingCardCreate(BaseModel):
    groom_name: str = Field(..., min_length=2, max_length=255)
    bride_name: str = Field(..., min_length=2, max_length=255)
    wedding_date: datetime
    wedding_time: str = Field(..., max_length=100)
    venue: str = Field(..., min_length=2, max_length=500)
    location: str = Field(..., min_length=2, max_length=500)
    couple_image_url: Optional[str] = None
    background_image_url: Optional[str] = None
    theme: str = Field(default="elegant", max_length=100)
    enable_rsvp: bool = True
    enable_countdown: bool = True
    enable_doa: bool = False
    enable_wishes: bool = True
    enable_schedule: bool = False
    doa_text: Optional[str] = None
    google_maps_url: Optional[str] = None
    schedule: Optional[List[EventScheduleItem]] = None

    @field_validator('wedding_date')
    @classmethod
    def validate_future_date(cls, v: datetime) -> datetime:
        if v < datetime.now():
            raise ValueError('Wedding date cannot be in the past')
        return v

    @field_validator('groom_name', 'bride_name')
    @classmethod
    def validate_name_length(cls, v: str) -> str:
        if len(v.strip()) < 2:
            raise ValueError('Name must be at least 2 characters long')
        return v.strip()


class WeddingCardUpdate(BaseModel):
    groom_name: Optional[str] = Field(None, min_length=2, max_length=255)
    bride_name: Optional[str] = Field(None, min_length=2, max_length=255)
    wedding_date: Optional[datetime] = None
    wedding_time: Optional[str] = Field(None, max_length=100)
    venue: Optional[str] = Field(None, min_length=2, max_length=500)
    location: Optional[str] = Field(None, min_length=2, max_length=500)
    couple_image_url: Optional[str] = None
    background_image_url: Optional[str] = None
    theme: Optional[str] = Field(None, max_length=100)
    enable_rsvp: Optional[bool] = None
    enable_countdown: Optional[bool] = None
    enable_doa: Optional[bool] = None
    enable_wishes: Optional[bool] = None
    enable_schedule: Optional[bool] = None
    doa_text: Optional[str] = None
    google_maps_url: Optional[str] = None
    schedule: Optional[List[EventScheduleItem]] = None

    @field_validator('wedding_date')
    @classmethod
    def validate_future_date(cls, v: Optional[datetime]) -> Optional[datetime]:
        if v is not None and v < datetime.now():
            raise ValueError('Wedding date cannot be in the past')
        return v


class WeddingCardResponse(BaseModel):
    id: UUID
    groom_name: str
    bride_name: str
    wedding_date: datetime
    wedding_time: str
    venue: str
    location: str
    couple_image_url: Optional[str] = None
    background_image_url: Optional[str] = None
    theme: str
    enable_rsvp: bool
    enable_countdown: bool
    enable_doa: bool
    enable_wishes: bool
    enable_schedule: bool
    doa_text: Optional[str] = None
    google_maps_url: Optional[str] = None
    schedule: Optional[List[EventScheduleItem]] = None
    user_id: Optional[UUID] = None
    created_at: datetime
    updated_at: datetime
    published: bool
    view_count: int
    shareable_url: str

    class Config:
        from_attributes = True


class WeddingCardPublishResponse(BaseModel):
    card_id: UUID
    shareable_url: str
    created_at: datetime
