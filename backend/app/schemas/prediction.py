from datetime import datetime
from typing import Dict, List, Optional
from pydantic import BaseModel, Field, field_validator


class ParkingInfo(BaseModel):
    parking_type: str = Field(..., description="Parking infrastructure type (garage, surface, street)")
    parking_zone: str = Field(..., description="Logical parking demand zone")
    city: str = Field(..., description="City where parking facility is located")
    latitude: float = Field(..., ge=-90, le=90, description="Parking latitude coordinate")
    longitude: float = Field(..., ge=-180, le=180, description="Parking longitude coordinate")
    capacity: int = Field(..., gt=0, description="Total parking capacity")
    parking_cost: float = Field(..., ge=0, description="Parking cost per hour")
    covered_parking: bool = Field(..., description="Whether parking is covered")
    ev_charging: bool = Field(..., description="Whether EV charging is available")
    security_rating: float = Field(..., ge=1.0, le=5.0, description="Security score for parking facility")
    accessibility: bool = Field(..., description="Accessibility availability flag")

    @field_validator('parking_type')
    @classmethod
    def validate_parking_type(cls, v: str) -> str:
        allowed = ['garage', 'surface', 'street']
        if v not in allowed:
            raise ValueError(f"parking_type must be one of {allowed}")
        return v


class TrafficInfo(BaseModel):
    traffic_density: float = Field(..., ge=0.0, le=1.0, description="Traffic density ratio")
    average_speed: float = Field(..., ge=0.0, description="Average speed in km/h")
    road_congestion: float = Field(..., ge=0.0, le=1.0, description="Road congestion ratio")


class WeatherInfo(BaseModel):
    temperature: float = Field(..., description="Temperature in Celsius")
    humidity: float = Field(..., ge=0.0, le=100.0, description="Humidity percentage")
    rainfall: float = Field(..., ge=0.0, description="Rainfall in mm")
    wind_speed: float = Field(..., ge=0.0, description="Wind speed in km/h")
    weather_condition: str = Field(..., description="Weather condition (clear, cloudy, foggy, rainy, stormy, windy)")

    @field_validator('weather_condition')
    @classmethod
    def validate_weather_condition(cls, v: str) -> str:
        allowed = ['clear', 'cloudy', 'foggy', 'rainy', 'stormy', 'windy']
        if v not in allowed:
            raise ValueError(f"weather_condition must be one of {allowed}")
        return v


class EventInfo(BaseModel):
    nearby_event: bool = Field(..., description="Whether there is a nearby event")
    event_type: str = Field(..., description="Event type (concert, sports, festival, conference, community, airport_peak, retail_sale, none)")
    expected_crowd: int = Field(..., ge=0, description="Expected crowd size")
    event_distance: float = Field(..., ge=0.0, description="Distance to event in km")

    @field_validator('event_type')
    @classmethod
    def validate_event_type(cls, v: str) -> str:
        allowed = ['concert', 'sports', 'festival', 'conference', 'community', 'airport_peak', 'retail_sale', 'none']
        if v not in allowed:
            raise ValueError(f"event_type must be one of {allowed}")
        return v


class UserContext(BaseModel):
    eta: float = Field(..., ge=0.0, description="Travel time to destination in minutes")
    distance: float = Field(..., ge=0.0, description="Distance in km")
    walking_distance: float = Field(..., ge=0.0, description="Walking distance from parking to destination in km")
    preferred_distance: float = Field(..., ge=0.0, description="User's preferred maximum walking distance in km")
    preferred_cost: float = Field(..., ge=0.0, description="User's preferred maximum cost per hour")
    vehicle_type: str = Field(..., description="Vehicle type (compact, ev, motorcycle, sedan, suv)")
    ev_vehicle: bool = Field(..., description="Whether the user vehicle is an EV")

    @field_validator('vehicle_type')
    @classmethod
    def validate_vehicle_type(cls, v: str) -> str:
        allowed = ['compact', 'ev', 'motorcycle', 'sedan', 'suv']
        if v not in allowed:
            raise ValueError(f"vehicle_type must be one of {allowed}")
        return v


class TemporalInfo(BaseModel):
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Prediction target timestamp")
    hour: int = Field(..., ge=0, le=23, description="Hour of the day")
    minute: int = Field(..., ge=0, le=59, description="Minute of the hour")
    day: int = Field(..., ge=1, le=31, description="Day of the month")
    week: int = Field(..., ge=1, le=53, description="Week of the year")
    month: int = Field(..., ge=1, le=12, description="Month of the year")
    season: str = Field(..., description="Season name (spring, summer, autumn, winter)")
    weekend: bool = Field(..., description="Whether it is a weekend")
    holiday: bool = Field(..., description="Whether it is a holiday")
    peak_hour: bool = Field(..., description="Whether it is a peak parking demand hour")

    @field_validator('season')
    @classmethod
    def validate_season(cls, v: str) -> str:
        allowed = ['spring', 'summer', 'autumn', 'winter']
        if v not in allowed:
            raise ValueError(f"season must be one of {allowed}")
        return v


class PredictionRequest(BaseModel):
    request_id: Optional[str] = Field(None, description="Unique prediction request ID")
    user_id: Optional[str] = Field(None, description="Unique user ID")
    lot_id: str = Field(..., description="Target parking lot ID")
    zone_id: str = Field(..., description="Target parking zone ID")
    parking_info: ParkingInfo
    traffic_info: TrafficInfo
    weather_info: WeatherInfo
    event_info: EventInfo
    user_context: UserContext
    temporal_info: TemporalInfo


class ScoreBasis(BaseModel):
    traffic: float = Field(..., description="Traffic impact basis score")
    weather: float = Field(..., description="Weather impact basis score")
    occupancy: float = Field(..., description="Occupancy impact basis score")


class PredictionResult(BaseModel):
    request_id: str = Field(..., description="Unique prediction request ID")
    lot_id: str = Field(..., description="Target parking lot ID")
    zone_id: str = Field(..., description="Target parking zone ID")
    parking_probability_score: float = Field(..., ge=0.0, le=1.0, description="Parking availability probability score (PPS)")
    parking_risk_score: str = Field(..., description="Parking risk score (PRS) label: low, medium, high, very high, critical")
    prediction_confidence: str = Field(..., description="Confidence label: High, Medium, Low, Very Low")
    confidence_value: float = Field(..., ge=0.0, le=1.0, description="Normalized confidence value")
    score_basis: ScoreBasis = Field(..., description="Explanation basis factors")
    model_version: str = Field(..., description="Model version/identity string")
    generated_at: datetime = Field(..., description="Generation ISO timestamp")


class ModelMetadataResponse(BaseModel):
    best_model: str = Field(..., description="Name of the best trained estimator class")
    target: str = Field(..., description="Primary prediction target name")
    secondary_targets: List[str] = Field(..., description="List of secondary targets")
    validation_metrics: Dict[str, float] = Field(..., description="Validation performance metrics")
    test_metrics: Dict[str, float] = Field(..., description="Test performance metrics")
    feature_count: int = Field(..., description="Number of model features")
    generated_at: str = Field(..., description="Model generation date")
