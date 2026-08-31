from typing import List

from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.lot import ParkingLot
from app.models.slot import ParkingSlot
from app.models.zone import ParkingZone
from app.repositories.lot import lot_repository
from app.repositories.slot import slot_repository
from app.repositories.zone import zone_repository
from app.schemas.lot import LotCreate, LotUpdate
from app.schemas.slot import SlotCreate, SlotUpdate
from app.schemas.zone import ZoneCreate, ZoneUpdate


class ParkingService:
    """Service layer managing business logic for ParkingZones, ParkingLots, and ParkingSlots."""

    # --- Zone Operations ---
    async def create_zone(self, db: AsyncSession, zone_in: ZoneCreate) -> ParkingZone:
        existing = await zone_repository.get_raw(db, zone_in.id)
        if existing and existing.is_active:
            raise HTTPException(status_code=400, detail='Zone with this ID already exists')
        elif existing:
            # Reactivate soft-deleted zone
            return await zone_repository.update(
                db,
                db_obj=existing,
                obj_in_data={**zone_in.model_dump(), 'is_active': True}
            )
        return await zone_repository.create(db, obj_in_data=zone_in.model_dump())

    async def get_zone(self, db: AsyncSession, id: str) -> ParkingZone:
        zone = await zone_repository.get(db, id)
        if not zone:
            raise HTTPException(status_code=404, detail='Zone not found')
        return zone

    async def list_zones(self, db: AsyncSession, skip: int = 0, limit: int = 100) -> List[ParkingZone]:
        return await zone_repository.get_all(db, skip=skip, limit=limit)

    async def update_zone(self, db: AsyncSession, id: str, zone_in: ZoneUpdate) -> ParkingZone:
        zone = await self.get_zone(db, id)
        return await zone_repository.update(
            db,
            db_obj=zone,
            obj_in_data=zone_in.model_dump(exclude_unset=True)
        )

    async def delete_zone(self, db: AsyncSession, id: str) -> ParkingZone:
        zone = await self.get_zone(db, id)
        from sqlalchemy import select
        from app.models.lot import ParkingLot

        # Query active lots belonging to this zone directly to avoid lazy loading issues
        lots_result = await db.execute(
            select(ParkingLot).filter(
                ParkingLot.parking_zone_id == id,
                ParkingLot.is_active == True
            )
        )
        lots = list(lots_result.scalars().all())

        # Cascade deactivation to lots
        for lot in lots:
            await self.delete_lot(db, lot.id)
        return await zone_repository.soft_delete(db, id=id)

    # --- Lot Operations ---
    async def create_lot(self, db: AsyncSession, lot_in: LotCreate) -> ParkingLot:
        # Verify parent zone exists
        await self.get_zone(db, lot_in.parking_zone_id)
        existing = await lot_repository.get_raw(db, lot_in.id)
        if existing and existing.is_active:
            raise HTTPException(status_code=400, detail='Lot with this ID already exists')
        elif existing:
            # Reactivate soft-deleted lot
            return await lot_repository.update(
                db,
                db_obj=existing,
                obj_in_data={**lot_in.model_dump(), 'is_active': True}
            )
        return await lot_repository.create(db, obj_in_data=lot_in.model_dump())

    async def get_lot(self, db: AsyncSession, id: str) -> ParkingLot:
        lot = await lot_repository.get(db, id)
        if not lot:
            raise HTTPException(status_code=404, detail='Lot not found')
        return lot

    async def list_lots(self, db: AsyncSession, skip: int = 0, limit: int = 100) -> List[ParkingLot]:
        return await lot_repository.get_all(db, skip=skip, limit=limit)

    async def update_lot(self, db: AsyncSession, id: str, lot_in: LotUpdate) -> ParkingLot:
        lot = await self.get_lot(db, id)
        if lot_in.parking_zone_id is not None:
            await self.get_zone(db, lot_in.parking_zone_id)
        return await lot_repository.update(
            db,
            db_obj=lot,
            obj_in_data=lot_in.model_dump(exclude_unset=True)
        )

    async def delete_lot(self, db: AsyncSession, id: str) -> ParkingLot:
        lot = await self.get_lot(db, id)
        # Soft delete slots within this lot
        slots = await slot_repository.get_by_lot_id(db, id)
        for slot in slots:
            await slot_repository.soft_delete(db, id=slot.id)
        return await lot_repository.soft_delete(db, id=id)

    # --- Slot Operations ---
    async def create_slot(self, db: AsyncSession, slot_in: SlotCreate) -> ParkingSlot:
        # Verify parent lot exists
        await self.get_lot(db, slot_in.lot_id)
        existing = await slot_repository.get_raw(db, slot_in.id)
        if existing and existing.is_active:
            raise HTTPException(status_code=400, detail='Slot with this ID already exists')
        elif existing:
            # Reactivate soft-deleted slot
            return await slot_repository.update(
                db,
                db_obj=existing,
                obj_in_data={**slot_in.model_dump(), 'is_active': True}
            )
        return await slot_repository.create(db, obj_in_data=slot_in.model_dump())

    async def get_slot(self, db: AsyncSession, id: str) -> ParkingSlot:
        slot = await slot_repository.get(db, id)
        if not slot:
            raise HTTPException(status_code=404, detail='Slot not found')
        return slot

    async def list_slots_in_lot(self, db: AsyncSession, lot_id: str) -> List[ParkingSlot]:
        await self.get_lot(db, lot_id)
        return await slot_repository.get_by_lot_id(db, lot_id)

    async def update_slot(self, db: AsyncSession, id: str, slot_in: SlotUpdate) -> ParkingSlot:
        slot = await self.get_slot(db, id)
        return await slot_repository.update(
            db,
            db_obj=slot,
            obj_in_data=slot_in.model_dump(exclude_unset=True)
        )

    async def delete_slot(self, db: AsyncSession, id: str) -> ParkingSlot:
        await self.get_slot(db, id)
        return await slot_repository.soft_delete(db, id=id)
