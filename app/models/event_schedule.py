from sqlalchemy import Column, String, Integer, Text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
from app.database import Base


class EventSchedule(Base):
    __tablename__ = "event_schedules"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    card_id = Column(UUID(as_uuid=True), ForeignKey("wedding_cards.id", ondelete="CASCADE"), nullable=False)
    event_name = Column(String(255), nullable=False)
    event_time = Column(String(100), nullable=False)
    event_description = Column(Text)
    display_order = Column(Integer, nullable=False)

    # Relationships
    wedding_card = relationship("WeddingCard", back_populates="event_schedules")
