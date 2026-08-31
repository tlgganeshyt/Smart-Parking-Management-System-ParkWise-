from __future__ import annotations

from datetime import datetime
from typing import List, TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base

if TYPE_CHECKING:
    from app.models.slot import ParkingSlot
    from app.models.zone import ParkingZone


class ParkingLot(Base):
    __tablename__ = 'parking_lots'

    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    address: Mapped[str] = mapped_column(String(255), nullable=False)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    capacity: Mapped[int] = mapped_column(Integer, nullable=False)
    parking_zone_id: Mapped[str] = mapped_column(String(50), ForeignKey('parking_zones.id', ondelete='RESTRICT'), nullable=False)
    parking_type: Mapped[str] = mapped_column(String(50), default='garage')
    price_per_hour: Mapped[float] = mapped_column(Float, default=0.0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    
    # New Indian Dataset Fields
    city: Mapped[str | None] = mapped_column(String(100), nullable=True)
    district: Mapped[str | None] = mapped_column(String(100), nullable=True)
    state: Mapped[str | None] = mapped_column(String(100), nullable=True)
    pin_code: Mapped[str | None] = mapped_column(String(20), nullable=True)
    covered_open: Mapped[str | None] = mapped_column(String(20), default='Covered')
    security_rating: Mapped[float | None] = mapped_column(Float, default=4.0)
    weather_compatibility: Mapped[str | None] = mapped_column(String(100), default='All Weather')
    popular_landmarks: Mapped[str | None] = mapped_column(String(255), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    zone: Mapped[ParkingZone] = relationship('ParkingZone', back_populates='lots')
    slots: Mapped[List[ParkingSlot]] = relationship(
        'ParkingSlot',
        back_populates='lot',
        cascade='all, delete-orphan',
    )
