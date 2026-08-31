from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class SlotBase(BaseModel):
    lot_id: str = Field(..., max_length=50)
    slot_code: str = Field(..., max_length=50)
    slot_type: str = Field('regular', max_length=50)
    is_occupied: Optional[bool] = False
    is_reserved: Optional[bool] = False
    is_ev_enabled: Optional[bool] = False
    is_accessible: Optional[bool] = False


class SlotCreate(SlotBase):
    id: str = Field(..., max_length=50)


class SlotUpdate(BaseModel):
    slot_code: Optional[str] = Field(None, max_length=50)
    slot_type: Optional[str] = Field(None, max_length=50)
    is_occupied: Optional[bool] = None
    is_reserved: Optional[bool] = None
    is_ev_enabled: Optional[bool] = None
    is_accessible: Optional[bool] = None
    is_active: Optional[bool] = None


class SlotResponse(SlotBase):
    id: str
    is_active: bool
    last_seen_at: datetime
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
