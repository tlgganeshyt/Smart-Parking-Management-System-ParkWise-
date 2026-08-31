from typing import List

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.slot import ParkingSlot
from app.repositories.base import BaseRepository


class ParkingSlotRepository(BaseRepository[ParkingSlot]):
    def __init__(self) -> None:
        super().__init__(ParkingSlot)

    async def get_by_lot_id(self, db: AsyncSession, lot_id: str) -> List[ParkingSlot]:
        """Fetch all active slots belonging to a specific parking lot."""
        result = await db.execute(
            select(self.model).filter(
                self.model.lot_id == lot_id,
                self.model.is_active == True
            )
        )
        return list(result.scalars().all())


slot_repository = ParkingSlotRepository()
