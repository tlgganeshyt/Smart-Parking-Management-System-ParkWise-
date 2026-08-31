from typing import Dict, List, Optional

from pydantic import BaseModel, Field, field_validator


class UserPreferences(BaseModel):
    require_ev: bool = Field(False, description='Require slots to be EV enabled')
    require_accessible: bool = Field(False, description='Require slots to be ADA accessible')
    prefer_covered: bool = Field(False, description='Prefer covered parking garages')
    max_price: Optional[float] = Field(None, ge=0.0, description='Maximum price per hour')
    max_walking_distance_m: Optional[float] = Field(None, ge=0.0, description='Max walking distance from lot to destination')
    weights: Optional[Dict[str, float]] = Field(None, description='Custom ranking component weights')

    @field_validator('weights')
    @classmethod
    def validate_weights(cls, v: Optional[Dict[str, float]]) -> Optional[Dict[str, float]]:
        if v is None:
            return v
        allowed_keys = {'availability', 'eta', 'walking_distance', 'cost', 'weather', 'security', 'user_preference'}
        # Validate keys
        for key in v.keys():
            if key not in allowed_keys:
                raise ValueError(f"Weight key '{key}' is invalid. Allowed keys: {allowed_keys}")
        # Normalize/Validate sum
        total_weight = sum(v.values())
        if not (0.99 <= total_weight <= 1.01):
            raise ValueError('Weights must sum to approximately 1.0')
        return v


class RecommendationRequest(BaseModel):
    origin_lat: float = Field(..., ge=-90, le=90, description="User's starting latitude")
    origin_lon: float = Field(..., ge=-180, le=180, description="User's starting longitude")
    dest_lat: float = Field(..., ge=-90, le=90, description="User's target destination latitude")
    dest_lon: float = Field(..., ge=-180, le=180, description="User's target destination longitude")
    travel_mode: str = Field('driving', description="Travel mode ('driving', 'walking', 'cycling')")
    preferences: Optional[UserPreferences] = None

    @field_validator('travel_mode')
    @classmethod
    def validate_travel_mode(cls, v: str) -> str:
        allowed = ['driving', 'walking', 'cycling']
        if v.lower() not in allowed:
            raise ValueError(f"travel_mode must be one of {allowed}")
        return v.lower()


class RecommendationResponseItem(BaseModel):
    lot_id: str = Field(..., description='Parking lot ID')
    name: str = Field(..., description='Name of the parking facility')
    latitude: float = Field(..., description='Latitude coordinate')
    longitude: float = Field(..., description='Longitude coordinate')
    price_per_hour: float = Field(..., description='Parking hourly fee')
    distance_to_dest_m: float = Field(..., description='Walking distance from lot to destination in meters')
    eta_seconds: float = Field(..., description='Travel time from origin to lot in seconds')
    pps: float = Field(..., description='Parking Probability Score (0-100)')
    prs: float = Field(..., description='Parking Risk Score (0-100)')
    recommendation_score: float = Field(..., description='Final Recommendation Score (0-100)')
    explanation: str = Field(..., description='AI-generated explanation of the recommendation')


class RecommendationResponse(BaseModel):
    recommendations: List[RecommendationResponseItem] = Field(..., description='Ranked candidate parking facilities')
