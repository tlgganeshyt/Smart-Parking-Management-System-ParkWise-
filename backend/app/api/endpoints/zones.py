from typing import List

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.schemas.zone import ZoneCreate, ZoneUpdate, ZoneResponse
from app.services.parking_service import ParkingService

router = APIRouter()
parking_service = ParkingService()


@router.post('', response_model=ZoneResponse, status_code=status.HTTP_201_CREATED, summary='Create a new parking zone')
async def create_zone(
    zone_in: ZoneCreate,
    db: AsyncSession = Depends(get_db)
) -> ZoneResponse:
    return await parking_service.create_zone(db, zone_in)


@router.get('/{id}', response_model=ZoneResponse, summary='Fetch a specific parking zone by ID')
async def get_zone(
    id: str,
    db: AsyncSession = Depends(get_db)
) -> ZoneResponse:
    return await parking_service.get_zone(db, id)


@router.get('', response_model=List[ZoneResponse], summary='List active parking zones')
async def list_zones(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
) -> List[ZoneResponse]:
    return await parking_service.list_zones(db, skip=skip, limit=limit)


@router.put('/{id}', response_model=ZoneResponse, summary='Update an existing parking zone')
async def update_zone(
    id: str,
    zone_in: ZoneUpdate,
    db: AsyncSession = Depends(get_db)
) -> ZoneResponse:
    return await parking_service.update_zone(db, id, zone_in)


@router.delete('/{id}', response_model=ZoneResponse, summary='Soft delete a parking zone')
async def delete_zone(
    id: str,
    db: AsyncSession = Depends(get_db)
) -> ZoneResponse:
    return await parking_service.delete_zone(db, id)
