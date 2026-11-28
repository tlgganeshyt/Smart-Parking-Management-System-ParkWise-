from datetime import datetime, timezone
from sqlalchemy import Boolean, DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class ParkingFacility(Base):
    __tablename__ = 'parking_facilities'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    facility_name: Mapped[str] = mapped_column(String(150), nullable=False)
    location: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    total_slots: Mapped[int] = mapped_column(Integer, default=100, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    slots = relationship('ParkingSlot', back_populates='facility', cascade='all, delete-orphan')
    nodes = relationship('ParkingNode', back_populates='facility', cascade='all, delete-orphan')
    edges = relationship('ParkingEdge', back_populates='facility', cascade='all, delete-orphan')
