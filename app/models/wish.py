from sqlalchemy import Column, String, DateTime, Text, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, INET
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from app.database import Base


class GuestWish(Base):
    __tablename__ = "guest_wishes"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    card_id = Column(UUID(as_uuid=True), ForeignKey("wedding_cards.id", ondelete="CASCADE"), nullable=False)
    guest_name = Column(String(255), nullable=False)
    message = Column(Text, nullable=False)
    submitted_at = Column(DateTime(timezone=True), server_default=func.now())
    ip_address = Column(INET)
    approved = Column(Boolean, default=True)

    # Relationships
    wedding_card = relationship("WeddingCard", back_populates="guest_wishes")
