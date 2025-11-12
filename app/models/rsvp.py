from sqlalchemy import Column, String, DateTime, Text, ForeignKey, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID, INET
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from app.database import Base


class RsvpResponse(Base):
    __tablename__ = "rsvp_responses"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    card_id = Column(UUID(as_uuid=True), ForeignKey("wedding_cards.id", ondelete="CASCADE"), nullable=False)
    guest_name = Column(String(255), nullable=False)
    attendance = Column(String(20), nullable=False)
    message = Column(Text)
    email = Column(String(255))
    phone_number = Column(String(50))
    submitted_at = Column(DateTime(timezone=True), server_default=func.now())
    ip_address = Column(INET)

    # Relationships
    wedding_card = relationship("WeddingCard", back_populates="rsvp_responses")

    __table_args__ = (
        CheckConstraint(
            "attendance IN ('attending', 'not-attending', 'maybe')",
            name="check_attendance_status"
        ),
    )
