from sqlalchemy import Boolean, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class ParkingNode(Base):
    __tablename__ = 'parking_nodes'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    facility_id: Mapped[int] = mapped_column(Integer, ForeignKey('parking_facilities.id'), nullable=False)
    node_code: Mapped[str] = mapped_column(String(30), nullable=False)  # e.g. Entrance, J1, J2, J3, J4, B-14, Exit
    node_type: Mapped[str] = mapped_column(String(30), nullable=False)  # entrance, intersection, slot, exit
    slot_id: Mapped[int | None] = mapped_column(Integer, ForeignKey('parking_slots.id'), nullable=True)
    x_coordinate: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    y_coordinate: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    is_blocked: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    facility = relationship('ParkingFacility', back_populates='nodes')
    slot = relationship('ParkingSlot', back_populates='node')


class ParkingEdge(Base):
    __tablename__ = 'parking_edges'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    facility_id: Mapped[int] = mapped_column(Integer, ForeignKey('parking_facilities.id'), nullable=False)
    from_node_id: Mapped[int] = mapped_column(Integer, ForeignKey('parking_nodes.id'), nullable=False)
    to_node_id: Mapped[int] = mapped_column(Integer, ForeignKey('parking_nodes.id'), nullable=False)
    distance_cost: Mapped[float] = mapped_column(Float, default=10.0, nullable=False)
    is_available: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    facility = relationship('ParkingFacility', back_populates='edges')
