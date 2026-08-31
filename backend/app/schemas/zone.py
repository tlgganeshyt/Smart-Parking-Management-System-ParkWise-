from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class ZoneBase(BaseModel):
    name: str = Field(..., max_length=100)
    city: str = Field(..., max_length=100)
    region: str = Field(..., max_length=50)
    geofence: Optional[str] = None
    priority_level: Optional[int] = Field(1, ge=1)
    average_price: Optional[float] = Field(0.0, ge=0.0)
    notes: Optional[str] = None


class ZoneCreate(ZoneBase):
    id: str = Field(..., max_length=50)


class ZoneUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=100)
    city: Optional[str] = Field(None, max_length=100)
    region: Optional[str] = Field(None, max_length=50)
    geofence: Optional[str] = None
    priority_level: Optional[int] = Field(None, ge=1)
    average_price: Optional[float] = Field(None, ge=0.0)
    notes: Optional[str] = None
    is_active: Optional[bool] = None


class ZoneResponse(ZoneBase):
    id: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
