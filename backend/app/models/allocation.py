from __future__ import annotations

from datetime import datetime
from typing import Optional, TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base

if TYPE_CHECKING:
    from app.models.slot import ParkingSlot


class ParkingAllocation(Base):
    __tablename__ = 'parking_allocations'

    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    slot_id: Mapped[str] = mapped_column(String(50), ForeignKey('parking_slots.id', ondelete='RESTRICT'), nullable=False)
    user_id: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    license_plate: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    allocated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    released_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str] = mapped_column(String(50), default='active')  # active, completed, cancelled
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    slot: Mapped[ParkingSlot] = relationship('ParkingSlot', back_populates='allocations')
