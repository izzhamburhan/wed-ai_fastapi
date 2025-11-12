from sqlalchemy import Column, String, DateTime, Boolean, Integer, Text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from app.database import Base


class WeddingCard(Base):
    __tablename__ = "wedding_cards"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    groom_name = Column(String(255), nullable=False)
    bride_name = Column(String(255), nullable=False)
    wedding_date = Column(DateTime(timezone=True), nullable=False)
    wedding_time = Column(String(100))
    venue = Column(String(500), nullable=False)
    location = Column(String(500), nullable=False)
    couple_image_url = Column(Text)
    background_image_url = Column(Text)
    theme = Column(String(100), default="elegant")
    enable_rsvp = Column(Boolean, default=True)
    enable_countdown = Column(Boolean, default=True)
    enable_doa = Column(Boolean, default=False)
    enable_wishes = Column(Boolean, default=True)
    enable_schedule = Column(Boolean, default=False)
    doa_text = Column(Text)
    google_maps_url = Column(Text)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    published = Column(Boolean, default=False)
    view_count = Column(Integer, default=0)

    # Relationships
    rsvp_responses = relationship("RsvpResponse", back_populates="wedding_card", cascade="all, delete-orphan")
    guest_wishes = relationship("GuestWish", back_populates="wedding_card", cascade="all, delete-orphan")
    event_schedules = relationship("EventSchedule", back_populates="wedding_card", cascade="all, delete-orphan")
    user = relationship("User", back_populates="wedding_cards")
