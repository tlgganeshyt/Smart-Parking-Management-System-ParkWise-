from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.allocation import ParkingAllocation
from app.repositories.base import BaseRepository


class ParkingAllocationRepository(BaseRepository[ParkingAllocation]):
    def __init__(self) -> None:
        super().__init__(ParkingAllocation)

    async def get_active_by_slot_id(self, db: AsyncSession, slot_id: str) -> Optional[ParkingAllocation]:
        """Retrieve the current active allocation for a given parking slot, if any."""
        result = await db.execute(
            select(self.model).filter(
                self.model.slot_id == slot_id,
                self.model.status == 'active',
                self.model.is_active == True
            )
        )
        return result.scalars().first()

    async def get_active_allocations(self, db: AsyncSession, skip: int = 0, limit: int = 100) -> List[ParkingAllocation]:
        """Fetch all active allocations sessions across the system."""
        result = await db.execute(
            select(self.model).filter(
                self.model.status == 'active',
                self.model.is_active == True
            ).offset(skip).limit(limit)
        )
        return list(result.scalars().all())


allocation_repository = ParkingAllocationRepository()
