from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    name = Column(String, nullable=False)
    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
        nullable=False,
    )

    organization_memberships = relationship("OrganizationMember", back_populates="user", cascade="all, delete-orphan")
    contacts = relationship("Contact", back_populates="owner", foreign_keys="Contact.owner_id")
    deals = relationship("Deal", back_populates="owner", foreign_keys="Deal.owner_id")
    activities = relationship("Activity", back_populates="author", foreign_keys="Activity.author_id")

