from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class AllocationBase(BaseModel):
    slot_id: str = Field(..., max_length=50)
    user_id: Optional[str] = Field(None, max_length=50)
    license_plate: Optional[str] = Field(None, max_length=20)


class AllocationCreate(AllocationBase):
    pass


class AllocationUpdate(BaseModel):
    license_plate: Optional[str] = Field(None, max_length=20)
    status: Optional[str] = Field(None, max_length=50)  # active, completed, cancelled
    is_active: Optional[bool] = None


class AllocationResponse(AllocationBase):
    id: str
    allocated_at: datetime
    released_at: Optional[datetime] = None
    status: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class AllocationHistoryResponse(BaseModel):
    id: str
    slot_id: str
    slot_code: str
    user_id: Optional[str] = None
    owner_name: str
    license_plate: str
    lot_name: str
    state: str
    city: str
    zone_name: str
    allocated_at: datetime
    released_at: Optional[datetime] = None
    duration_minutes: float
    parking_fee: float
    payment_method: str
    status: str
    is_active: bool

    class Config:
        from_attributes = True
