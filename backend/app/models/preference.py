from __future__ import annotations
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base

if TYPE_CHECKING:
    from app.models.user import User


class UserPreference(Base):
    __tablename__ = 'user_preferences'

    user_id: Mapped[str] = mapped_column(String(50), ForeignKey('users.id', ondelete='CASCADE'), primary_key=True)
    preferred_parking_type: Mapped[str] = mapped_column(String(50), default='garage')
    max_price: Mapped[float] = mapped_column(Float, default=10.0)
    max_walking_distance_m: Mapped[float] = mapped_column(Float, default=5000.0)
    require_ev: Mapped[bool] = mapped_column(Boolean, default=False)
    prefer_covered: Mapped[bool] = mapped_column(Boolean, default=False)
    require_accessible: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    user: Mapped[User] = relationship('User', back_populates='preference')
