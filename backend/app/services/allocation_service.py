from datetime import datetime, timezone
import logging
from typing import List

from fastapi import HTTPException
from sqlalchemy import select, func
from sqlalchemy.orm import joinedload
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.allocation import ParkingAllocation
from app.models.slot import ParkingSlot
from app.models.lot import ParkingLot
from app.repositories.allocation import allocation_repository
from app.repositories.slot import slot_repository
from app.schemas.allocation import AllocationCreate

logger = logging.getLogger('parksense.services.allocation')


class AllocationService:
    """Service layer managing business logic and transactions for ParkingAllocations."""

    async def allocate_slot(self, db: AsyncSession, allocation_in: AllocationCreate) -> ParkingAllocation:
        """
        Allocate a vacant parking slot. Marks the slot as occupied.
        Executes both updates inside a transaction.
        """
        # 1. Fetch slot with lot eagerly loaded
        stmt = select(ParkingSlot).filter(ParkingSlot.id == allocation_in.slot_id).options(joinedload(ParkingSlot.lot))
        res = await db.execute(stmt)
        slot = res.scalars().first()
        if not slot:
            raise HTTPException(status_code=404, detail='Slot not found')

        # 2. Check availability
        if slot.is_occupied or slot.is_reserved:
            raise HTTPException(status_code=409, detail='Slot is already occupied or reserved')

        # 3. Create unique allocation session ID
        allocation_id = f"alc_{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S%f')[:-3]}"
        allocation_data = {
            'id': allocation_id,
            'slot_id': allocation_in.slot_id,
            'user_id': allocation_in.user_id,
            'license_plate': allocation_in.license_plate,
            'allocated_at': datetime.now(timezone.utc),
            'status': 'active',
        }

        try:
            # Create allocation session
            allocation = await allocation_repository.create(db, obj_in_data=allocation_data)

            # Update slot occupancy
            slot.is_occupied = True
            db.add(slot)

            await db.commit()
            await db.refresh(allocation)

            # Broadcast update via WebSocket
            try:
                from app.api.endpoints.websocket import manager
                # 1. Broadcast slot status change
                await manager.broadcast_slot_update(
                    lot_id=slot.lot_id,
                    slot_id=slot.id,
                    slot_code=slot.slot_code,
                    is_occupied=True
                )
                
                # 2. Broadcast generic notification
                lot_name = slot.lot.name if slot.lot else "Facility"
                await manager.broadcast_notification(
                    notif_type='parking_booked',
                    message=f"Slot {slot.slot_code} at {lot_name} has been booked.",
                    details={
                        'lot_id': slot.lot_id,
                        'lot_name': lot_name,
                        'slot_id': slot.id,
                        'slot_code': slot.slot_code,
                        'license_plate': allocation.license_plate
                    }
                )

                # 3. Check if lot is now full
                vacant_stmt = select(func.count(ParkingSlot.id)).filter(
                    ParkingSlot.lot_id == slot.lot_id,
                    ParkingSlot.is_occupied == False,
                    ParkingSlot.is_active == True
                )
                vacant_res = await db.execute(vacant_stmt)
                vacant_count = vacant_res.scalar() or 0
                if vacant_count == 0:
                    await manager.broadcast_notification(
                        notif_type='parking_full',
                        message=f"Parking lot '{lot_name}' is now FULL.",
                        details={'lot_id': slot.lot_id, 'lot_name': lot_name}
                    )
            except Exception as ex:
                logger.error(f'WebSocket broadcast failed on allocate: {ex}')

            return allocation
        except Exception as e:
            await db.rollback()
            raise HTTPException(status_code=500, detail=f'Allocation transaction failed: {str(e)}')

    async def release_slot(self, db: AsyncSession, allocation_id: str) -> ParkingAllocation:
        """
        Release an active parking slot allocation. Sets status to 'completed' and marks slot as vacant.
        """
        # 1. Fetch allocation session
        allocation = await allocation_repository.get(db, allocation_id)
        if not allocation:
            raise HTTPException(status_code=404, detail='Allocation session not found')

        if allocation.status != 'active':
            raise HTTPException(status_code=400, detail='Allocation session is already inactive')

        try:
            # 2. Update allocation session
            allocation.released_at = datetime.now(timezone.utc)
            allocation.status = 'completed'
            db.add(allocation)

            # 3. Set associated slot vacant (eagerly loading lot)
            stmt = select(ParkingSlot).filter(ParkingSlot.id == allocation.slot_id).options(joinedload(ParkingSlot.lot))
            res = await db.execute(stmt)
            slot = res.scalars().first()
            if slot:
                slot.is_occupied = False
                db.add(slot)

            await db.commit()
            await db.refresh(allocation)

            # Broadcast update via WebSocket
            if slot:
                try:
                    from app.api.endpoints.websocket import manager
                    # 1. Broadcast slot update
                    await manager.broadcast_slot_update(
                        lot_id=slot.lot_id,
                        slot_id=slot.id,
                        slot_code=slot.slot_code,
                        is_occupied=False
                    )
                    
                    # 2. Broadcast release notification
                    lot_name = slot.lot.name if slot.lot else "Facility"
                    await manager.broadcast_notification(
                        notif_type='parking_released',
                        message=f"Slot {slot.slot_code} at {lot_name} has been released.",
                        details={
                            'lot_id': slot.lot_id,
                            'lot_name': lot_name,
                            'slot_id': slot.id,
                            'slot_code': slot.slot_code
                        }
                    )

                    # 3. Check if lot just became available (was full, now has 1 vacancy)
                    vacant_stmt = select(func.count(ParkingSlot.id)).filter(
                        ParkingSlot.lot_id == slot.lot_id,
                        ParkingSlot.is_occupied == False,
                        ParkingSlot.is_active == True
                    )
                    vacant_res = await db.execute(vacant_stmt)
                    vacant_count = vacant_res.scalar() or 0
                    if vacant_count == 1:
                        await manager.broadcast_notification(
                            notif_type='parking_available',
                            message=f"Spaces are now available in lot '{lot_name}'.",
                            details={'lot_id': slot.lot_id, 'lot_name': lot_name, 'vacant_count': vacant_count}
                        )
                except Exception as ex:
                    logger.error(f'WebSocket broadcast failed on release: {ex}')

            return allocation
        except Exception as e:
            await db.rollback()
            raise HTTPException(status_code=500, detail=f'Release transaction failed: {str(e)}')

    async def get_allocation(self, db: AsyncSession, allocation_id: str) -> ParkingAllocation:
        """Fetch details of a specific allocation session."""
        allocation = await allocation_repository.get(db, allocation_id)
        if not allocation:
            raise HTTPException(status_code=404, detail='Allocation session not found')
        return allocation

    async def list_active_allocations(self, db: AsyncSession, skip: int = 0, limit: int = 100) -> List[ParkingAllocation]:
        """Fetch all current active allocations sessions."""
        return await allocation_repository.get_active_allocations(db, skip=skip, limit=limit)

    async def delete_allocation(self, db: AsyncSession, allocation_id: str) -> ParkingAllocation:
        """
        Deactivate/Cancel an allocation session. If active, releases the slot.
        """
        allocation = await self.get_allocation(db, allocation_id)
        slot = None

        # Release the slot if allocation is currently active
        if allocation.status == 'active':
            stmt = select(ParkingSlot).filter(ParkingSlot.id == allocation.slot_id).options(joinedload(ParkingSlot.lot))
            res = await db.execute(stmt)
            slot = res.scalars().first()
            if slot:
                slot.is_occupied = False
                db.add(slot)
            allocation.status = 'cancelled'
            db.add(allocation)

        db_obj = await allocation_repository.soft_delete(db, id=allocation_id)

        # Broadcast update via WebSocket
        if slot:
            try:
                from app.api.endpoints.websocket import manager
                # 1. Broadcast slot status
                await manager.broadcast_slot_update(
                    lot_id=slot.lot_id,
                    slot_id=slot.id,
                    slot_code=slot.slot_code,
                    is_occupied=False
                )
                # 2. Broadcast cancellation
                lot_name = slot.lot.name if slot.lot else "Facility"
                await manager.broadcast_notification(
                    notif_type='parking_released',
                    message=f"Booking for slot {slot.slot_code} at {lot_name} was cancelled.",
                    details={
                        'lot_id': slot.lot_id,
                        'lot_name': lot_name,
                        'slot_id': slot.id,
                        'slot_code': slot.slot_code
                    }
                )
            except Exception as ex:
                logger.error(f'WebSocket broadcast failed on delete_allocation: {ex}')

        return db_obj

    async def list_allocation_history(self, db: AsyncSession, skip: int = 0, limit: int = 1000) -> List[dict]:
        """Fetch all allocation sessions with slotted lot/zone info eagerly loaded."""
        from sqlalchemy.orm import joinedload
        import hashlib
        
        stmt = (
            select(ParkingAllocation)
            .options(
                joinedload(ParkingAllocation.slot)
                .joinedload(ParkingSlot.lot)
                .joinedload(ParkingLot.zone)
            )
            .order_by(ParkingAllocation.allocated_at.desc())
            .offset(skip)
            .limit(limit)
        )
        res = await db.execute(stmt)
        allocations = res.scalars().all()
        
        indian_owners = ["Aarav Sharma", "Aditya Patel", "Rahul Verma", "Neha Gupta", "Priya Singh", 
                         "Amit Kumar", "Vikram Rathore", "Siddharth Malhotra", "Ananya Iyer", "Rohan Joshi",
                         "Deepak Reddy", "Karan Johar", "Arjun Kapoor", "Sanjay Dutt", "Vijay Mallya",
                         "Kabir Mehta", "Anish Goel", "Meera Nair", "Riya Sen", "Divya Teja"]
        payment_methods = ["UPI", "Credit Card", "Debit Card", "Cash", "Fastag"]
        
        history_list = []
        for a in allocations:
            slot = a.slot
            lot = slot.lot if slot else None
            zone = lot.zone if lot else None
            
            # Deterministic owner based on license plate
            owner_name = "Guest Analyst"
            if a.license_plate:
                idx = int(hashlib.md5(a.license_plate.encode('utf-8')).hexdigest(), 16) % len(indian_owners)
                owner_name = indian_owners[idx]
                
            # Deterministic payment method based on ID
            pay_idx = int(hashlib.md5(a.id.encode('utf-8')).hexdigest(), 16) % len(payment_methods)
            payment_method = payment_methods[pay_idx]
            
            # Duration & Fee calculation
            duration_minutes = 0.0
            if a.released_at:
                duration_minutes = (a.released_at - a.allocated_at).total_seconds() / 60.0
            elif a.status == 'completed':
                duration_minutes = 120.0 # fallback default 2h
                
            parking_fee = 0.0
            if lot:
                # price per hour * duration in hours * 83 (Indian Rupees conversion multiplier)
                parking_fee = (duration_minutes / 60.0) * lot.price_per_hour * 83.0
                
            history_list.append({
                "id": a.id,
                "slot_id": a.slot_id,
                "slot_code": slot.slot_code if slot else "A-00",
                "user_id": a.user_id,
                "owner_name": owner_name,
                "license_plate": a.license_plate or "---",
                "lot_name": lot.name if lot else "Unknown Facility",
                "state": lot.state if lot else "Unknown",
                "city": lot.city if lot else "Unknown",
                "zone_name": zone.name if zone else "Unknown",
                "allocated_at": a.allocated_at,
                "released_at": a.released_at,
                "duration_minutes": round(duration_minutes, 1),
                "parking_fee": round(parking_fee, 2),
                "payment_method": payment_method,
                "status": a.status,
                "is_active": a.is_active
            })
            
        return history_list

