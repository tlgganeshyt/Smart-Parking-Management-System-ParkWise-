from typing import List

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.schemas.lot import LotCreate, LotUpdate, LotResponse
from app.services.parking_service import ParkingService

router = APIRouter()
parking_service = ParkingService()


@router.post('', response_model=LotResponse, status_code=status.HTTP_201_CREATED, summary='Create a new parking lot')
async def create_lot(
    lot_in: LotCreate,
    db: AsyncSession = Depends(get_db)
) -> LotResponse:
    return await parking_service.create_lot(db, lot_in)


@router.get('/{id}', response_model=LotResponse, summary='Fetch a specific parking lot by ID')
async def get_lot(
    id: str,
    db: AsyncSession = Depends(get_db)
) -> LotResponse:
    return await parking_service.get_lot(db, id)


@router.get('', response_model=List[LotResponse], summary='List active parking lots')
async def list_lots(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
) -> List[LotResponse]:
    return await parking_service.list_lots(db, skip=skip, limit=limit)


@router.put('/{id}', response_model=LotResponse, summary='Update an existing parking lot')
async def update_lot(
    id: str,
    lot_in: LotUpdate,
    db: AsyncSession = Depends(get_db)
) -> LotResponse:
    return await parking_service.update_lot(db, id, lot_in)


@router.delete('/{id}', response_model=LotResponse, summary='Soft delete a parking lot')
async def delete_lot(
    id: str,
    db: AsyncSession = Depends(get_db)
) -> LotResponse:
    return await parking_service.delete_lot(db, id)
