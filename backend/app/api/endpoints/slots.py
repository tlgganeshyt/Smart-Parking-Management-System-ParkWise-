from typing import List

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.schemas.slot import SlotCreate, SlotUpdate, SlotResponse
from app.services.parking_service import ParkingService

router = APIRouter()
parking_service = ParkingService()


@router.post('', response_model=SlotResponse, status_code=status.HTTP_201_CREATED, summary='Create a new parking slot')
async def create_slot(
    slot_in: SlotCreate,
    db: AsyncSession = Depends(get_db)
) -> SlotResponse:
    return await parking_service.create_slot(db, slot_in)


@router.get('/{id}', response_model=SlotResponse, summary='Fetch a specific parking slot by ID')
async def get_slot(
    id: str,
    db: AsyncSession = Depends(get_db)
) -> SlotResponse:
    return await parking_service.get_slot(db, id)


@router.get('/lot/{lot_id}', response_model=List[SlotResponse], summary='List active parking slots inside a lot')
async def list_slots_in_lot(
    lot_id: str,
    db: AsyncSession = Depends(get_db)
) -> List[SlotResponse]:
    return await parking_service.list_slots_in_lot(db, lot_id)


@router.put('/{id}', response_model=SlotResponse, summary='Update an existing parking slot')
async def update_slot(
    id: str,
    slot_in: SlotUpdate,
    db: AsyncSession = Depends(get_db)
) -> SlotResponse:
    return await parking_service.update_slot(db, id, slot_in)


@router.delete('/{id}', response_model=SlotResponse, summary='Soft delete a parking slot')
async def delete_slot(
    id: str,
    db: AsyncSession = Depends(get_db)
) -> SlotResponse:
    return await parking_service.delete_slot(db, id)
