from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.models.facility import ParkingFacility
from app.models.slot import ParkingSlot

router = APIRouter()


class FacilityCreate(BaseModel):
    facility_name: str
    location: str
    description: str | None = None
    total_slots: int = 100


@router.get('/')
async def list_facilities(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(ParkingFacility))
    facilities = result.scalars().all()
    out = []
    for f in facilities:
        slots_res = await db.execute(select(ParkingSlot).where(ParkingSlot.facility_id == f.id))
        slots = slots_res.scalars().all()
        occupied_count = sum(1 for s in slots if s.is_occupied)
        available_count = len(slots) - occupied_count
        out.append({
            'id': f.id,
            'facility_name': f.facility_name,
            'location': f.location,
            'description': f.description,
            'total_slots': f.total_slots,
            'current_slots_count': len(slots),
            'available_slots': available_count,
            'occupied_slots': occupied_count,
            'is_active': f.is_active,
        })
    return out


@router.post('/')
async def create_facility(data: FacilityCreate, db: AsyncSession = Depends(get_db)):
    fac = ParkingFacility(
        facility_name=data.facility_name,
        location=data.location,
        description=data.description,
        total_slots=data.total_slots,
        is_active=True,
    )
    db.add(fac)
    await db.commit()
    await db.refresh(fac)
    return {'message': 'Facility created successfully', 'facility': fac}
