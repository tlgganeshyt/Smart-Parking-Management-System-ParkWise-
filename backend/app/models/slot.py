from __future__ import annotations

from datetime import datetime
from typing import List, TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base

if TYPE_CHECKING:
    from app.models.allocation import ParkingAllocation
    from app.models.lot import ParkingLot


class ParkingSlot(Base):
    __tablename__ = 'parking_slots'

    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    lot_id: Mapped[str] = mapped_column(String(50), ForeignKey('parking_lots.id', ondelete='CASCADE'), nullable=False)
    slot_code: Mapped[str] = mapped_column(String(50), nullable=False)
    slot_type: Mapped[str] = mapped_column(String(50), default='regular')
    is_occupied: Mapped[bool] = mapped_column(Boolean, default=False)
    is_reserved: Mapped[bool] = mapped_column(Boolean, default=False)
    is_ev_enabled: Mapped[bool] = mapped_column(Boolean, default=False)
    is_accessible: Mapped[bool] = mapped_column(Boolean, default=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    last_seen_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    lot: Mapped[ParkingLot] = relationship('ParkingLot', back_populates='slots')
    allocations: Mapped[List[ParkingAllocation]] = relationship(
        'ParkingAllocation',
        back_populates='slot',
        cascade='all, delete-orphan',
    )
