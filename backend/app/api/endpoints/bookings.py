import random
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.models.booking import Booking
from app.models.facility import ParkingFacility
from app.models.slot import ParkingSlot
from app.models.vehicle import Vehicle

router = APIRouter()


class BookingCreate(BaseModel):
    user_id: int = 1
    vehicle_id: int
    slot_id: int
    duration_hours: int = 2


@router.get('/')
async def list_bookings(user_id: int | None = None, db: AsyncSession = Depends(get_db)):
    query = select(Booking)
    if user_id:
        query = query.where(Booking.user_id == user_id)
    result = await db.execute(query)
    bookings = result.scalars().all()
    out = []
    for b in bookings:
        slot_res = await db.execute(select(ParkingSlot).where(ParkingSlot.id == b.slot_id))
        slot = slot_res.scalars().first()
        veh_res = await db.execute(select(Vehicle).where(Vehicle.id == b.vehicle_id))
        veh = veh_res.scalars().first()
        fac_name = 'Central Parking Facility'
        if slot:
            fac_res = await db.execute(select(ParkingFacility).where(ParkingFacility.id == slot.facility_id))
            fac = fac_res.scalars().first()
            if fac:
                fac_name = fac.facility_name

        out.append({
            'id': b.id,
            'booking_reference': b.booking_reference,
            'user_id': b.user_id,
            'facility_name': fac_name,
            'slot_code': slot.slot_code if slot else 'Unknown',
            'slot_id': b.slot_id,
            'vehicle_name': f'{veh.vehicle_nickname} ({veh.vehicle_type})' if veh else 'Registered Vehicle',
            'vehicle_reg': veh.registration_number if veh else '',
            'booking_start': b.booking_start.strftime('%Y-%m-%d %I:%M %p') if b.booking_start else '',
            'booking_end': b.booking_end.strftime('%Y-%m-%d %I:%M %p') if b.booking_end else '',
            'booking_status': b.booking_status,
        })
    return out


@router.post('/')
async def create_booking(data: BookingCreate, db: AsyncSession = Depends(get_db)):
    # Check if slot exists and is available
    slot_res = await db.execute(select(ParkingSlot).where(ParkingSlot.id == data.slot_id))
    slot = slot_res.scalars().first()
    if not slot:
        raise HTTPException(status_code=404, detail='Parking slot not found')
    if slot.is_occupied:
        raise HTTPException(status_code=400, detail='Selected slot is already occupied')

    # Retrieve vehicle & facility info
    veh_res = await db.execute(select(Vehicle).where(Vehicle.id == data.vehicle_id))
    vehicle = veh_res.scalars().first()
    if not vehicle:
        raise HTTPException(status_code=404, detail='Vehicle not found')

    fac_res = await db.execute(select(ParkingFacility).where(ParkingFacility.id == slot.facility_id))
    facility = fac_res.scalars().first()
    facility_name = facility.facility_name if facility else 'Central Parking Facility'

    now = datetime.now(timezone.utc)
    ref = f'PK-{random.randint(1000, 9999)}'

    new_booking = Booking(
        booking_reference=ref,
        user_id=data.user_id,
        vehicle_id=data.vehicle_id,
        slot_id=data.slot_id,
        booking_start=now,
        booking_end=now + timedelta(hours=data.duration_hours),
        booking_status='confirmed',
    )
    # Mark slot as occupied / reserved
    slot.is_occupied = True
    slot.status = 'reserved'

    db.add(new_booking)
    await db.commit()
    await db.refresh(new_booking)

    return {
        'message': 'Booking confirmed successfully',
        'booking': {
            'id': new_booking.id,
            'booking_reference': new_booking.booking_reference,
            'facility': facility_name,
            'parking_slot': slot.slot_code,
            'vehicle': f'{vehicle.vehicle_nickname} ({vehicle.vehicle_type})',
            'date_time': f"Today, {new_booking.booking_start.strftime('%I:%M %p')} - {new_booking.booking_end.strftime('%I:%M %p')}",
            'status': new_booking.booking_status.capitalize(),
        },
    }
