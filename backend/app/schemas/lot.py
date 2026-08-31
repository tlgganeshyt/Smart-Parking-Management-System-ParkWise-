from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class LotBase(BaseModel):
    name: str = Field(..., max_length=100)
    address: str = Field(..., max_length=255)
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    capacity: int = Field(..., gt=0)
    parking_zone_id: str = Field(..., max_length=50)
    parking_type: str = Field('garage', max_length=50)
    price_per_hour: float = Field(0.0, ge=0.0)
    
    # New Indian Dataset Fields
    city: Optional[str] = Field(None, max_length=100)
    district: Optional[str] = Field(None, max_length=100)
    state: Optional[str] = Field(None, max_length=100)
    pin_code: Optional[str] = Field(None, max_length=20)
    covered_open: Optional[str] = Field('Covered', max_length=20)
    security_rating: Optional[float] = Field(4.0, ge=0.0, le=5.0)
    weather_compatibility: Optional[str] = Field('All Weather', max_length=100)
    popular_landmarks: Optional[str] = Field(None, max_length=255)


class LotCreate(LotBase):
    id: str = Field(..., max_length=50)


class LotUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=100)
    address: Optional[str] = Field(None, max_length=255)
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    capacity: Optional[int] = Field(None, gt=0)
    parking_zone_id: Optional[str] = Field(None, max_length=50)
    parking_type: Optional[str] = Field(None, max_length=50)
    price_per_hour: Optional[float] = Field(None, ge=0.0)
    is_active: Optional[bool] = None
    
    # New Indian Dataset Fields
    city: Optional[str] = Field(None, max_length=100)
    district: Optional[str] = Field(None, max_length=100)
    state: Optional[str] = Field(None, max_length=100)
    pin_code: Optional[str] = Field(None, max_length=20)
    covered_open: Optional[str] = Field(None, max_length=20)
    security_rating: Optional[float] = Field(None, ge=0.0, le=5.0)
    weather_compatibility: Optional[str] = Field(None, max_length=100)
    popular_landmarks: Optional[str] = Field(None, max_length=255)


class LotResponse(LotBase):
    id: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
