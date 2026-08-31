from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


class UserPreferenceBase(BaseModel):
    preferred_parking_type: str = Field('garage', max_length=50, description='Preferred parking type')
    max_price: float = Field(10.0, ge=0.0, description='Preferred maximum price per hour')
    max_walking_distance_m: float = Field(5000.0, ge=0.0, description='Preferred maximum walking distance in meters')
    require_ev: bool = Field(False, description='Require slots to be EV enabled')
    prefer_covered: bool = Field(False, description='Prefer covered parking garages')
    require_accessible: bool = Field(False, description='Require slots to be ADA accessible')


class UserPreferenceUpdate(BaseModel):
    preferred_parking_type: Optional[str] = Field(None, max_length=50)
    max_price: Optional[float] = Field(None, ge=0.0)
    max_walking_distance_m: Optional[float] = Field(None, ge=0.0)
    require_ev: Optional[bool] = None
    prefer_covered: Optional[bool] = None
    require_accessible: Optional[bool] = None


class UserPreferenceResponse(UserPreferenceBase):
    user_id: str

    class Config:
        from_attributes = True


class UserBase(BaseModel):
    email: EmailStr = Field(..., description='Email address of the user')
    full_name: Optional[str] = Field(None, max_length=100, description="User's full name")


class UserCreate(UserBase):
    password: str = Field(..., min_length=6, max_length=100, description='User password')


class UserUpdate(BaseModel):
    password: Optional[str] = Field(None, min_length=6, max_length=100, description='User password')
    full_name: Optional[str] = Field(None, max_length=100, description="User's full name")


class UserResponse(UserBase):
    id: str
    is_active: bool
    is_admin: bool
    preference: Optional[UserPreferenceResponse] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenPayload(BaseModel):
    sub: Optional[str] = None
