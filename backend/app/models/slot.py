from datetime import datetime, timezone
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class ParkingSlot(Base):
    __tablename__ = 'parking_slots'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    facility_id: Mapped[int] = mapped_column(Integer, ForeignKey('parking_facilities.id'), nullable=False)
    slot_code: Mapped[str] = mapped_column(String(30), nullable=False)
    slot_type: Mapped[str] = mapped_column(String(30), default='Standard', nullable=False)  # Standard, EV enabled, Accessible, Compact
    slot_length: Mapped[float] = mapped_column(Float, default=4.8, nullable=False)  # in meters
    slot_width: Mapped[float] = mapped_column(Float, default=2.4, nullable=False)   # in meters
    is_electric_charging: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_accessible: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_occupied: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    congestion_level: Mapped[str] = mapped_column(String(20), default='low', nullable=False)  # low, medium, high
    distance_to_destination: Mapped[float] = mapped_column(Float, default=50.0, nullable=False)  # in meters
    status: Mapped[str] = mapped_column(String(20), default='available', nullable=False)  # available, occupied, reserved
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    facility = relationship('ParkingFacility', back_populates='slots')
    bookings = relationship('Booking', back_populates='slot')
    node = relationship('ParkingNode', back_populates='slot', uselist=False)
