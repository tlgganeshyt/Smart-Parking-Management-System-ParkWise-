from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.models.slot import ParkingSlot

router = APIRouter()


class SlotUpdate(BaseModel):
    is_occupied: bool | None = None
    status: str | None = None
    congestion_level: str | None = None


@router.get('/')
async def list_slots(facility_id: int | None = None, db: AsyncSession = Depends(get_db)):
    query = select(ParkingSlot)
    if facility_id:
        query = query.where(ParkingSlot.facility_id == facility_id)
    result = await db.execute(query)
    slots = result.scalars().all()
    return [
        {
            'id': s.id,
            'facility_id': s.facility_id,
            'slot_code': s.slot_code,
            'slot_type': s.slot_type,
            'slot_length': s.slot_length,
            'slot_width': s.slot_width,
            'is_electric_charging': s.is_electric_charging,
            'is_accessible': s.is_accessible,
            'is_occupied': s.is_occupied,
            'congestion_level': s.congestion_level,
            'distance_to_destination': s.distance_to_destination,
            'status': s.status,
            'dimensions': f'{s.slot_length} x {s.slot_width} m',
            'features': (
                ('EV charging, ' if s.is_electric_charging else '') +
                ('Accessible, ' if s.is_accessible else '') +
                (f'{s.congestion_level.capitalize()} congestion, ' if s.congestion_level else '')
            ).strip(', ') or 'Standard',
        }
        for s in slots
    ]


@router.patch('/{slot_id}')
async def update_slot(slot_id: int, data: SlotUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(ParkingSlot).where(ParkingSlot.id == slot_id))
    slot = result.scalars().first()
    if not slot:
        raise HTTPException(status_code=404, detail='Slot not found')

    if data.is_occupied is not None:
        slot.is_occupied = data.is_occupied
        slot.status = 'occupied' if data.is_occupied else 'available'
    if data.status is not None:
        slot.status = data.status
        slot.is_occupied = (data.status == 'occupied')
    if data.congestion_level is not None:
        slot.congestion_level = data.congestion_level

    await db.commit()
    await db.refresh(slot)
    return {'message': 'Slot updated successfully', 'slot_id': slot.id, 'status': slot.status}
