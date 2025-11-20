from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship

from app.database import Base


class Contact(Base):
    __tablename__ = "contacts"

    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    owner_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=False)
    name = Column(String, nullable=False)
    email = Column(String)
    phone = Column(String)
    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
        nullable=False,
    )

    organization = relationship("Organization")
    owner = relationship("User", back_populates="contacts", foreign_keys=[owner_id])
    deals = relationship("Deal", back_populates="contact", cascade="all, delete-orphan")

