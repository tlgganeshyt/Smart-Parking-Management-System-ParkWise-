"""
Database Seeding Script for Smart Parking Management System.
Seeds initial demo dataset corresponding to Chapter 4 (Figures 4.2 to 4.11) of the Capstone Project Report.
"""

from datetime import datetime, timedelta, timezone
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_password_hash
from app.models.booking import Booking
from app.models.facility import ParkingFacility
from app.models.graph import ParkingEdge, ParkingNode
from app.models.slot import ParkingSlot
from app.models.user import User
from app.models.vehicle import Vehicle


async def seed_smart_parking_data(session: AsyncSession) -> None:
    # Check if users already exist
    result = await session.execute(select(User).limit(1))
    if result.scalars().first():
        return

    # 1. Users
    user1 = User(
        full_name="Alex Morgan",
        email="alex.morgan@example.com",
        password_hash=get_password_hash("password123"),
        role="user",
        is_active=True,
    )
    admin_user = User(
        full_name="System Administrator",
        email="admin@mits.ac.in",
        password_hash=get_password_hash("admin123"),
        role="admin",
        is_active=True,
    )
    session.add_all([user1, admin_user])
    await session.flush()

    # 2. Vehicles
    v1 = Vehicle(
        user_id=user1.id,
        vehicle_nickname="Daily Car",
        vehicle_type="Car",
        registration_number="ABC-1234",
        vehicle_length=4.45,
        vehicle_width=1.80,
        vehicle_height=1.60,
        fuel_type="Petrol",
        is_electric=False,
    )
    v2 = Vehicle(
        user_id=user1.id,
        vehicle_nickname="EV Commuter",
        vehicle_type="Car",
        registration_number="EV-5678",
        vehicle_length=4.49,
        vehicle_width=1.79,
        vehicle_height=1.54,
        fuel_type="Electric",
        is_electric=True,
    )
    session.add_all([v1, v2])
    await session.flush()

    # 3. Parking Facilities (Figure 4.11)
    fac_central = ParkingFacility(
        facility_name="Central Parking Facility",
        location="MITS Campus - Main Entrance Block A",
        description="Multi-level central smart parking with EV charging and automated indoor navigation.",
        total_slots=120,
        is_active=True,
    )
    fac_north = ParkingFacility(
        facility_name="North Garage",
        location="North Gate & Academic Wing",
        description="Structured multi-deck parking with high clearance for SUVs and commercial vehicles.",
        total_slots=80,
        is_active=True,
    )
    fac_east = ParkingFacility(
        facility_name="East Lot",
        location="East Entrance - Sports & Auditorium",
        description="Open ground surface parking with solar charging canopies.",
        total_slots=40,
        is_active=True,
    )
    session.add_all([fac_central, fac_north, fac_east])
    await session.flush()

    # 4. Parking Slots (Figure 4.6 & 4.7)
    slots_data = [
        ("B-14", "EV enabled", 5.0, 2.5, True, True, False, "low", 35.0, "available"),
        ("B-12", "Standard", 4.8, 2.4, False, False, False, "medium", 40.0, "available"),
        ("C-03", "Compact", 4.2, 2.2, False, False, False, "low", 75.0, "available"),
        ("B-18", "Accessible", 5.0, 3.0, False, True, False, "medium", 55.0, "available"),
        ("C-07", "Standard", 4.8, 2.4, False, False, True, "high", 65.0, "occupied"),
        ("A-01", "Standard", 4.8, 2.4, False, False, False, "low", 25.0, "available"),
        ("A-02", "EV enabled", 5.0, 2.5, True, False, False, "low", 30.0, "available"),
        ("A-03", "Accessible", 5.0, 3.0, False, True, False, "low", 20.0, "available"),
        ("B-01", "Compact", 4.2, 2.2, False, False, False, "medium", 45.0, "available"),
        ("B-02", "Standard", 4.8, 2.4, False, False, False, "high", 48.0, "available"),
        ("B-05", "EV enabled", 5.0, 2.5, True, False, False, "low", 50.0, "available"),
        ("C-10", "Large", 5.5, 2.6, False, False, False, "low", 80.0, "available"),
    ]

    created_slots = {}
    for code, stype, length, width, ev, acc, occ, cong, dist, status in slots_data:
        slot = ParkingSlot(
            facility_id=fac_central.id,
            slot_code=code,
            slot_type=stype,
            slot_length=length,
            slot_width=width,
            is_electric_charging=ev,
            is_accessible=acc,
            is_occupied=occ,
            congestion_level=cong,
            distance_to_destination=dist,
            status=status,
        )
        session.add(slot)
        created_slots[code] = slot

    await session.flush()

    # 5. Graph Topology: Nodes and Edges (Figure 4.8 & 4.9)
    nodes_info = [
        ("Entrance", "entrance", None, 10.0, 80.0, False),
        ("J1", "intersection", None, 30.0, 40.0, False),
        ("J2", "intersection", None, 30.0, 80.0, False),
        ("J3", "intersection", None, 60.0, 40.0, False),
        ("J4", "intersection", None, 60.0, 80.0, False),
        ("B-14", "slot", created_slots.get("B-14").id, 80.0, 30.0, False),
        ("B-12", "slot", created_slots.get("B-12").id, 80.0, 50.0, False),
        ("C-03", "slot", created_slots.get("C-03").id, 80.0, 70.0, False),
        ("Blocked", "intersection", None, 50.0, 95.0, True),
    ]

    node_objects = {}
    for code, ntype, slot_id, x, y, blocked in nodes_info:
        node = ParkingNode(
            facility_id=fac_central.id,
            node_code=code,
            node_type=ntype,
            slot_id=slot_id,
            x_coordinate=x,
            y_coordinate=y,
            is_blocked=blocked,
        )
        session.add(node)
        node_objects[code] = node

    await session.flush()

    edges_info = [
        ("Entrance", "J1", 30.0, True),
        ("Entrance", "J2", 20.0, True),
        ("J1", "J3", 30.0, True),
        ("J2", "J4", 30.0, True),
        ("J1", "J2", 25.0, True),
        ("J3", "J4", 25.0, True),
        ("J3", "B-14", 20.0, True),
        ("J3", "B-12", 22.0, True),
        ("J4", "C-03", 20.0, True),
        ("J2", "Blocked", 25.0, False),
    ]

    for from_c, to_c, cost, avail in edges_info:
        edge1 = ParkingEdge(
            facility_id=fac_central.id,
            from_node_id=node_objects[from_c].id,
            to_node_id=node_objects[to_c].id,
            distance_cost=cost,
            is_available=avail,
        )
        edge2 = ParkingEdge(
            facility_id=fac_central.id,
            from_node_id=node_objects[to_c].id,
            to_node_id=node_objects[from_c].id,
            distance_cost=cost,
            is_available=avail,
        )
        session.add_all([edge1, edge2])

    # 6. Bookings (Figure 4.10)
    now = datetime.now(timezone.utc)
    booking1 = Booking(
        booking_reference="PK-2048",
        user_id=user1.id,
        vehicle_id=v2.id,
        slot_id=created_slots["B-14"].id,
        booking_start=now,
        booking_end=now + timedelta(hours=2),
        booking_status="confirmed",
    )
    session.add(booking1)

    await session.commit()
