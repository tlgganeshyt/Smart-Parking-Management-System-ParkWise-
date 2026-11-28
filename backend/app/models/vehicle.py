from datetime import datetime, timezone
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class Vehicle(Base):
    __tablename__ = 'vehicles'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey('users.id'), nullable=False)
    vehicle_nickname: Mapped[str] = mapped_column(String(50), nullable=False)
    vehicle_type: Mapped[str] = mapped_column(String(50), default='Car', nullable=False)  # Car, Bike, SUV, Truck
    registration_number: Mapped[str] = mapped_column(String(50), nullable=False)
    vehicle_length: Mapped[float] = mapped_column(Float, default=4.5, nullable=False)  # in meters
    vehicle_width: Mapped[float] = mapped_column(Float, default=1.8, nullable=False)   # in meters
    vehicle_height: Mapped[float] = mapped_column(Float, default=1.6, nullable=False)  # in meters
    fuel_type: Mapped[str] = mapped_column(String(50), default='Petrol', nullable=False)  # Petrol, Diesel, Electric, Hybrid
    is_electric: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    owner = relationship('User', back_populates='vehicles')
    bookings = relationship('Booking', back_populates='vehicle')
