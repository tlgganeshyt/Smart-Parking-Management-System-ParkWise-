from typing import List

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.schemas.allocation import AllocationCreate, AllocationResponse, AllocationHistoryResponse
from app.services.allocation_service import AllocationService

router = APIRouter()
allocation_service = AllocationService()


@router.post('', response_model=AllocationResponse, status_code=status.HTTP_201_CREATED, summary='Allocate an available parking slot')
async def allocate_slot(
    allocation_in: AllocationCreate,
    db: AsyncSession = Depends(get_db)
) -> AllocationResponse:
    return await allocation_service.allocate_slot(db, allocation_in)


@router.post('/{id}/release', response_model=AllocationResponse, summary='Release a parking slot allocation')
async def release_slot(
    id: str,
    db: AsyncSession = Depends(get_db)
) -> AllocationResponse:
    return await allocation_service.release_slot(db, id)


@router.get('/active', response_model=List[AllocationResponse], summary='List all current active allocations')
async def list_active_allocations(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
) -> List[AllocationResponse]:
    return await allocation_service.list_active_allocations(db, skip=skip, limit=limit)


@router.get('/{id}', response_model=AllocationResponse, summary='Fetch a specific allocation by ID')
async def get_allocation(
    id: str,
    db: AsyncSession = Depends(get_db)
) -> AllocationResponse:
    return await allocation_service.get_allocation(db, id)


@router.delete('/{id}', response_model=AllocationResponse, summary='Soft delete/Cancel an allocation session')
async def delete_allocation(
    id: str,
    db: AsyncSession = Depends(get_db)
) -> AllocationResponse:
    return await allocation_service.delete_allocation(db, id)


@router.get('/history', response_model=List[AllocationHistoryResponse], summary='Fetch allocation history including completed sessions')
async def list_allocation_history(
    skip: int = 0,
    limit: int = 1000,
    db: AsyncSession = Depends(get_db)
) -> List[AllocationHistoryResponse]:
    return await allocation_service.list_allocation_history(db, skip=skip, limit=limit)
