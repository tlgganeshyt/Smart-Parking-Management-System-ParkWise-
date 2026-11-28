from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.models.vehicle import Vehicle

router = APIRouter()


class VehicleCreate(BaseModel):
    user_id: int = 1
    vehicle_nickname: str
    vehicle_type: str = 'Car'
    registration_number: str
    vehicle_length: float = 4.5
    vehicle_width: float = 1.8
    vehicle_height: float = 1.6
    fuel_type: str = 'Petrol'
    is_electric: bool = False


@router.get('/')
async def list_vehicles(user_id: int | None = None, db: AsyncSession = Depends(get_db)):
    query = select(Vehicle)
    if user_id:
        query = query.where(Vehicle.user_id == user_id)
    result = await db.execute(query)
    vehicles = result.scalars().all()
    return [
        {
            'id': v.id,
            'user_id': v.user_id,
            'vehicle_nickname': v.vehicle_nickname,
            'vehicle_type': v.vehicle_type,
            'registration_number': v.registration_number,
            'vehicle_length': v.vehicle_length,
            'vehicle_width': v.vehicle_width,
            'vehicle_height': v.vehicle_height,
            'fuel_type': v.fuel_type,
            'is_electric': v.is_electric,
            'created_at': v.created_at.isoformat() if v.created_at else None,
        }
        for v in vehicles
    ]


@router.post('/')
async def create_vehicle(data: VehicleCreate, db: AsyncSession = Depends(get_db)):
    vehicle = Vehicle(
        user_id=data.user_id,
        vehicle_nickname=data.vehicle_nickname,
        vehicle_type=data.vehicle_type,
        registration_number=data.registration_number,
        vehicle_length=data.vehicle_length,
        vehicle_width=data.vehicle_width,
        vehicle_height=data.vehicle_height,
        fuel_type=data.fuel_type,
        is_electric=data.is_electric,
    )
    db.add(vehicle)
    await db.commit()
    await db.refresh(vehicle)
    return {
        'message': 'Vehicle registered successfully',
        'vehicle': {
            'id': vehicle.id,
            'vehicle_nickname': vehicle.vehicle_nickname,
            'vehicle_type': vehicle.vehicle_type,
            'registration_number': vehicle.registration_number,
            'vehicle_length': vehicle.vehicle_length,
            'vehicle_width': vehicle.vehicle_width,
            'vehicle_height': vehicle.vehicle_height,
            'fuel_type': vehicle.fuel_type,
            'is_electric': vehicle.is_electric,
        },
    }


@router.delete('/{vehicle_id}')
async def delete_vehicle(vehicle_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Vehicle).where(Vehicle.id == vehicle_id))
    vehicle = result.scalars().first()
    if not vehicle:
        raise HTTPException(status_code=404, detail='Vehicle not found')
    await db.delete(vehicle)
    await db.commit()
    return {'message': 'Vehicle deleted successfully'}
