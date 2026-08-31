from __future__ import annotations

import argparse
import csv
import json
import math
import random
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
SYNTHETIC_DIR = ROOT / 'synthetic'
METADATA_DIR = ROOT / 'metadata'


@dataclass(frozen=True)
class ZoneProfile:
    parking_zone: str
    parking_type: str
    name_prefix: str
    city: str
    latitude: float
    longitude: float
    capacity_min: int
    capacity_max: int
    cost_min: float
    cost_max: float
    base_occupancy: float
    event_sensitivity: float
    weather_sensitivity: float
    weekend_sensitivity: float
    holiday_sensitivity: float
    traffic_sensitivity: float
    type_bias: float


ZONE_PROFILES: list[ZoneProfile] = [
    ZoneProfile('downtown_core', 'garage', 'Central Plaza Garage', 'San Francisco', 37.7932, -122.3966, 260, 720, 4.5, 14.0, 0.74, 0.05, 0.03, -0.04, -0.03, 0.10, 0.04),
    ZoneProfile('office_district', 'garage', 'Metro Office Parking', 'San Francisco', 37.7894, -122.4011, 180, 520, 3.5, 12.0, 0.82, 0.04, 0.02, -0.12, -0.05, 0.14, 0.06),
    ZoneProfile('mall_district', 'surface', 'City Mall Parking', 'San Jose', 37.3349, -121.8881, 220, 800, 2.0, 8.5, 0.68, 0.12, 0.10, 0.18, 0.06, 0.08, -0.01),
    ZoneProfile('hospital_zone', 'garage', 'CarePoint Parking', 'Oakland', 37.8044, -122.2711, 140, 420, 2.5, 10.0, 0.61, 0.03, 0.03, -0.01, 0.01, 0.06, 0.02),
    ZoneProfile('airport_zone', 'garage', 'SkyLink Parking', 'San Francisco', 37.6213, -122.3790, 500, 1600, 8.0, 28.0, 0.64, 0.09, 0.08, 0.24, 0.22, 0.16, 0.12),
    ZoneProfile('university_zone', 'surface', 'Campus Gate Parking', 'Berkeley', 37.8715, -122.2730, 120, 460, 1.5, 7.0, 0.57, 0.05, 0.04, 0.12, 0.03, 0.04, -0.02),
    ZoneProfile('residential_zone', 'street', 'Neighborhood Parking', 'Palo Alto', 37.4419, -122.1430, 90, 260, 0.0, 4.0, 0.46, 0.02, 0.04, 0.06, 0.02, 0.03, -0.10),
    ZoneProfile('event_zone', 'surface', 'Arena Event Parking', 'San Jose', 37.3352, -121.8930, 180, 680, 4.0, 16.0, 0.53, 0.28, 0.08, 0.10, 0.10, 0.07, 0.09),
    ZoneProfile('transit_hub', 'garage', 'Transit Hub Parking', 'San Francisco', 37.7749, -122.4194, 200, 650, 3.0, 11.0, 0.71, 0.06, 0.04, -0.02, 0.03, 0.11, 0.03),
    ZoneProfile('shopping_corridor', 'surface', 'Retail Boulevard Parking', 'Oakland', 37.8048, -122.2727, 150, 500, 1.0, 9.0, 0.63, 0.11, 0.07, 0.15, 0.05, 0.09, 0.01),
]

WEATHER_CONDITIONS = ['clear', 'cloudy', 'rainy', 'windy', 'foggy', 'stormy']
EVENT_TYPES = ['sports', 'concert', 'conference', 'festival', 'retail_sale', 'community', 'religious', 'airport_peak', 'none']
VEHICLE_TYPES = ['sedan', 'suv', 'compact', 'motorcycle', 'ev']
SEASONS = {
    12: 'winter', 1: 'winter', 2: 'winter',
    3: 'spring', 4: 'spring', 5: 'spring',
    6: 'summer', 7: 'summer', 8: 'summer',
    9: 'autumn', 10: 'autumn', 11: 'autumn',
}
HOLIDAYS = {
    (1, 1), (1, 15), (2, 19), (5, 27), (7, 4), (9, 2), (11, 28), (12, 25)
}

FIELDNAMES = [
    'record_id',
    'parking_id',
    'parking_name',
    'parking_type',
    'parking_zone',
    'city',
    'latitude',
    'longitude',
    'capacity',
    'occupied_slots',
    'available_slots',
    'parking_cost',
    'covered_parking',
    'ev_charging',
    'security_rating',
    'accessibility',
    'timestamp',
    'hour',
    'minute',
    'day',
    'week',
    'month',
    'season',
    'weekend',
    'holiday',
    'peak_hour',
    'traffic_density',
    'average_speed',
    'road_congestion',
    'eta',
    'distance',
    'walking_distance',
    'temperature',
    'humidity',
    'rainfall',
    'wind_speed',
    'weather_condition',
    'nearby_event',
    'event_type',
    'expected_crowd',
    'event_distance',
    'historical_occupancy',
    'average_daily_occupancy',
    'weekly_occupancy',
    'monthly_occupancy',
    'preferred_distance',
    'preferred_cost',
    'vehicle_type',
    'ev_vehicle',
    'predicted_occupancy',
    'occupancy_percentage',
    'availability_probability',
]


def sigmoid(value: float) -> float:
    return 1.0 / (1.0 + math.exp(-value))


def clamp(value: float, minimum: float, maximum: float) -> float:
    return max(minimum, min(maximum, value))


def season_for_month(month: int) -> str:
    return SEASONS[month]


def holiday_flag(dt: datetime) -> bool:
    return (dt.month, dt.day) in HOLIDAYS


def random_timestamp(rng: random.Random) -> datetime:
    start = datetime(2025, 1, 1, tzinfo=timezone.utc)
    end = datetime(2026, 12, 31, 23, 59, tzinfo=timezone.utc)
    delta = int((end - start).total_seconds())
    return start + timedelta(seconds=rng.randint(0, delta))


def choose_profile(rng: random.Random) -> ZoneProfile:
    weights = [1.2, 1.0, 1.15, 0.9, 0.85, 0.95, 0.8, 0.75, 0.9, 1.0]
    return rng.choices(ZONE_PROFILES, weights=weights, k=1)[0]


def parking_name(profile: ZoneProfile, rng: random.Random, record_index: int) -> str:
    suffix = rng.choice(['A', 'B', 'C', 'North', 'South', 'Level 1', 'Level 2', 'Lot'])
    return f'{profile.name_prefix} {suffix} {record_index % 97:02d}'


def generate_weather(rng: random.Random, season: str, weekend: bool) -> dict[str, Any]:
    base_temp = {
        'winter': 11.0,
        'spring': 18.0,
        'summer': 26.0,
        'autumn': 19.0,
    }[season]
    temp = base_temp + rng.uniform(-6.0, 7.0)
    humidity = clamp(58 + rng.uniform(-18, 22) + (8 if season == 'winter' else 0), 20, 98)
    rainfall = 0.0
    weather_condition = rng.choices(WEATHER_CONDITIONS, weights=[0.42, 0.22, 0.18, 0.08, 0.05, 0.05], k=1)[0]
    if weather_condition == 'rainy':
        rainfall = round(rng.uniform(0.6, 14.5), 2)
    elif weather_condition == 'stormy':
        rainfall = round(rng.uniform(8.0, 28.0), 2)
    elif weather_condition == 'foggy':
        humidity = clamp(humidity + rng.uniform(8, 15), 35, 99)
    wind_speed = round(clamp(rng.uniform(4.0, 22.0) + (4.0 if weather_condition == 'stormy' else 0.0), 1.0, 38.0), 2)
    if weekend and weather_condition == 'clear':
        weather_condition = rng.choice(['clear', 'cloudy'])
    return {
        'temperature': round(temp, 1),
        'humidity': round(humidity, 1),
        'rainfall': round(rainfall, 2),
        'wind_speed': wind_speed,
        'weather_condition': weather_condition,
    }


def generate_event(rng: random.Random, profile: ZoneProfile, dt: datetime, season: str, weekend: bool, holiday: bool) -> dict[str, Any]:
    if profile.parking_zone == 'hospital_zone':
        nearby_event = rng.random() < 0.22
        event_type = 'community' if nearby_event else 'none'
        expected_crowd = rng.randint(60, 800) if nearby_event else 0
    elif profile.parking_zone == 'airport_zone':
        nearby_event = rng.random() < 0.35
        event_type = 'airport_peak' if nearby_event else 'none'
        expected_crowd = rng.randint(150, 2200) if nearby_event else 0
    else:
        event_probability = 0.06
        if profile.parking_zone == 'event_zone':
            event_probability = 0.82 if weekend or holiday else 0.56
        elif profile.parking_zone == 'mall_district':
            event_probability = 0.26 if weekend else 0.12
        elif profile.parking_zone == 'downtown_core':
            event_probability = 0.18 if not weekend else 0.09
        nearby_event = rng.random() < event_probability
        event_type = rng.choices(EVENT_TYPES[:-1], weights=[0.16, 0.15, 0.18, 0.14, 0.16, 0.12, 0.09, 0.0], k=1)[0] if nearby_event else 'none'
        expected_crowd = rng.randint(80, 12000) if nearby_event else 0

    event_distance = round(rng.uniform(0.1, 3.5), 2) if nearby_event else round(rng.uniform(1.8, 6.5), 2)
    if season == 'summer' and profile.parking_zone == 'event_zone' and nearby_event:
        expected_crowd = int(expected_crowd * rng.uniform(1.05, 1.2))
    return {
        'nearby_event': nearby_event,
        'event_type': event_type,
        'expected_crowd': expected_crowd,
        'event_distance': event_distance,
    }


def generate_user_preferences(rng: random.Random, profile: ZoneProfile) -> dict[str, Any]:
    vehicle_type = rng.choices(VEHICLE_TYPES, weights=[0.4, 0.2, 0.22, 0.05, 0.13], k=1)[0]
    ev_vehicle = vehicle_type == 'ev' or rng.random() < 0.12
    preferred_distance = round(clamp(rng.gauss(0.9, 0.5), 0.1, 4.5), 2)
    preferred_cost = round(clamp(rng.gauss(profile.cost_max * 0.45, 2.0), 0.0, 30.0), 2)
    return {
        'preferred_distance': preferred_distance,
        'preferred_cost': preferred_cost,
        'vehicle_type': vehicle_type,
        'ev_vehicle': ev_vehicle,
    }


def generate_row(record_index: int, rng: random.Random) -> dict[str, Any]:
    profile = choose_profile(rng)
    dt = random_timestamp(rng)
    season = season_for_month(dt.month)
    weekend = dt.weekday() >= 5
    holiday = holiday_flag(dt)
    peak_hour = dt.hour in {7, 8, 9, 16, 17, 18, 19}

    weather = generate_weather(rng, season, weekend)
    event = generate_event(rng, profile, dt, season, weekend, holiday)
    user = generate_user_preferences(rng, profile)

    capacity = rng.randint(profile.capacity_min, profile.capacity_max)

    hour_factor = 0.0
    if profile.parking_zone == 'office_district':
        hour_factor += 0.10 if dt.hour in range(8, 11) or dt.hour in range(16, 19) else -0.05
    elif profile.parking_zone == 'mall_district':
        hour_factor += 0.15 if weekend and dt.hour in range(11, 20) else -0.02
    elif profile.parking_zone == 'hospital_zone':
        hour_factor += 0.02
    elif profile.parking_zone == 'airport_zone':
        hour_factor += 0.08 if dt.hour in range(5, 23) else -0.06
    elif profile.parking_zone == 'event_zone':
        hour_factor += 0.22 if event['nearby_event'] else -0.12
    elif profile.parking_zone == 'residential_zone':
        hour_factor += 0.14 if evening_or_night(dt.hour) else -0.04
    else:
        hour_factor += 0.05 if peak_hour else -0.02

    if holiday:
        hour_factor += profile.holiday_sensitivity
    if weekend:
        hour_factor += profile.weekend_sensitivity
    if event['nearby_event']:
        hour_factor += profile.event_sensitivity * min(1.5, event['expected_crowd'] / 2500)
    if weather['weather_condition'] in {'rainy', 'stormy'}:
        hour_factor += profile.weather_sensitivity * (1.0 if weather['weather_condition'] == 'stormy' else 0.6)

    traffic_density = clamp(
        0.25
        + profile.traffic_sensitivity
        + (0.16 if peak_hour else -0.04)
        + (0.10 if weekend and profile.parking_zone == 'mall_district' else 0.0)
        + (0.12 if holiday and profile.parking_zone in {'airport_zone', 'event_zone'} else 0.0)
        + (0.08 if weather['weather_condition'] in {'rainy', 'stormy'} else 0.0)
        + (0.10 if event['nearby_event'] else 0.0),
        0.05,
        0.98,
    )

    road_congestion = clamp(traffic_density * 0.92 + rng.uniform(-0.05, 0.08), 0.02, 0.99)
    average_speed = clamp(
        55 - (traffic_density * 35) - (weather['rainfall'] * 0.45) - (5 if weather['weather_condition'] == 'stormy' else 0),
        4.0,
        72.0,
    )

    distance = round(clamp(abs(rng.gauss(3.2, 2.0)), 0.25, 18.0), 2)
    walking_distance = round(clamp(distance * rng.uniform(0.18, 0.42), 0.05, 6.0), 2)
    eta = round(clamp((distance / max(average_speed, 1.0)) * 60 + (traffic_density * 10), 0.0, 180.0), 2)

    base_occupancy = profile.base_occupancy
    if peak_hour:
        base_occupancy += 0.10
    if weekend:
        base_occupancy += 0.04 if profile.parking_zone in {'mall_district', 'event_zone', 'airport_zone'} else -0.06
    if holiday:
        base_occupancy += 0.12 if profile.parking_zone in {'airport_zone', 'event_zone', 'mall_district'} else 0.02
    if event['nearby_event']:
        base_occupancy += min(0.28, 0.08 + event['expected_crowd'] / 45000)
    if weather['weather_condition'] in {'rainy', 'stormy'}:
        base_occupancy += 0.07 if profile.parking_type in {'garage', 'surface'} else 0.03
    if profile.parking_zone == 'hospital_zone':
        base_occupancy += 0.04
    if profile.parking_zone == 'residential_zone' and dt.hour >= 20:
        base_occupancy += 0.08

    base_occupancy = clamp(base_occupancy + rng.uniform(-0.10, 0.10), 0.08, 0.98)

    occupancy_percentage = clamp(
        base_occupancy * 100 + rng.uniform(-4.5, 4.5),
        0.0,
        100.0,
    )
    occupied_slots = int(round(capacity * occupancy_percentage / 100.0))
    occupied_slots = min(occupied_slots, capacity)
    available_slots = capacity - occupied_slots

    cost = rng.uniform(profile.cost_min, profile.cost_max)
    if peak_hour:
        cost += 0.75 if profile.parking_zone in {'downtown_core', 'office_district'} else 0.25
    if weekend and profile.parking_zone in {'mall_district', 'event_zone'}:
        cost += 0.35
    if holiday:
        cost += 0.65
    if weather['weather_condition'] in {'rainy', 'stormy'}:
        cost += 0.15
    if profile.parking_zone == 'residential_zone':
        cost = min(cost, 4.0)

    covered_parking = profile.parking_type in {'garage', 'surface'}
    ev_charging = profile.parking_zone in {'airport_zone', 'downtown_core', 'office_district', 'transit_hub'} and rng.random() < 0.75 or rng.random() < 0.12
    security_rating = round(clamp(rng.gauss(4.1 if profile.parking_type == 'garage' else 3.4, 0.55), 1.0, 5.0), 1)
    accessibility = rng.random() < (0.72 if profile.parking_zone in {'hospital_zone', 'airport_zone', 'downtown_core'} else 0.45)

    historical_occupancy = clamp(base_occupancy * 100 + rng.uniform(-7.0, 7.0), 0.0, 100.0)
    average_daily_occupancy = clamp((historical_occupancy * 0.94) + rng.uniform(-3.5, 3.5), 0.0, 100.0)
    weekly_occupancy = clamp((historical_occupancy * (1.02 if weekend else 0.97)) + rng.uniform(-4.0, 4.0), 0.0, 100.0)
    monthly_occupancy = clamp((historical_occupancy * (1.05 if month_high_demand(dt.month) else 0.96)) + rng.uniform(-4.0, 4.0), 0.0, 100.0)

    predicted_occupancy = clamp(occupied_slots + rng.gauss(0, capacity * 0.04), 0.0, capacity)
    predicted_occupancy_pct = clamp((predicted_occupancy / capacity) * 100.0, 0.0, 100.0)

    availability_raw = 1.0 - (predicted_occupancy_pct / 100.0)
    availability_raw += (0.10 if not peak_hour else -0.08)
    availability_raw += (0.07 if profile.parking_zone == 'residential_zone' and not weekend else 0.0)
    availability_raw -= (0.09 if event['nearby_event'] else 0.0)
    availability_raw -= (0.05 if weather['weather_condition'] in {'rainy', 'stormy'} else 0.0)
    availability_raw -= (0.06 if user['ev_vehicle'] and not ev_charging else 0.0)
    availability_probability = clamp(sigmoid((availability_raw - 0.5) * 3.2), 0.02, 0.99)

    return {
        'record_id': f'rec_{record_index + 1:07d}',
        'parking_id': f'PK-{profile.parking_zone[:3].upper()}-{record_index + 1:07d}',
        'parking_name': parking_name(profile, rng, record_index),
        'parking_type': profile.parking_type,
        'parking_zone': profile.parking_zone,
        'city': profile.city,
        'latitude': round(profile.latitude + rng.uniform(-0.035, 0.035), 6),
        'longitude': round(profile.longitude + rng.uniform(-0.035, 0.035), 6),
        'capacity': capacity,
        'occupied_slots': occupied_slots,
        'available_slots': available_slots,
        'parking_cost': round(cost, 2),
        'covered_parking': covered_parking,
        'ev_charging': bool(ev_charging),
        'security_rating': security_rating,
        'accessibility': accessibility,
        'timestamp': dt.isoformat().replace('+00:00', 'Z'),
        'hour': dt.hour,
        'minute': dt.minute,
        'day': dt.day,
        'week': int(dt.isocalendar().week),
        'month': dt.month,
        'season': season,
        'weekend': weekend,
        'holiday': holiday,
        'peak_hour': peak_hour,
        'traffic_density': round(traffic_density, 4),
        'average_speed': round(average_speed, 2),
        'road_congestion': round(road_congestion, 4),
        'eta': round(eta, 2),
        'distance': distance,
        'walking_distance': walking_distance,
        'temperature': weather['temperature'],
        'humidity': weather['humidity'],
        'rainfall': weather['rainfall'],
        'wind_speed': weather['wind_speed'],
        'weather_condition': weather['weather_condition'],
        'nearby_event': event['nearby_event'],
        'event_type': event['event_type'],
        'expected_crowd': event['expected_crowd'],
        'event_distance': event['event_distance'],
        'historical_occupancy': round(historical_occupancy, 2),
        'average_daily_occupancy': round(average_daily_occupancy, 2),
        'weekly_occupancy': round(weekly_occupancy, 2),
        'monthly_occupancy': round(monthly_occupancy, 2),
        'preferred_distance': user['preferred_distance'],
        'preferred_cost': user['preferred_cost'],
        'vehicle_type': user['vehicle_type'],
        'ev_vehicle': user['ev_vehicle'],
        'predicted_occupancy': int(round(predicted_occupancy)),
        'occupancy_percentage': round(predicted_occupancy_pct, 2),
        'availability_probability': round(availability_probability, 4),
    }


def month_high_demand(month: int) -> bool:
    return month in {1, 6, 7, 8, 11, 12}


def evening_or_night(hour: int) -> bool:
    return hour >= 18 or hour <= 5


def build_metadata() -> list[dict[str, Any]]:
    return [
        {'column': 'record_id', 'data_type': 'string', 'description': 'Unique synthetic dataset record identifier', 'valid_range': 'non-empty unique value'},
        {'column': 'parking_id', 'data_type': 'string', 'description': 'Stable parking facility identifier', 'valid_range': 'pattern PK-XXX-0000000'},
        {'column': 'parking_name', 'data_type': 'string', 'description': 'Human-readable parking name', 'valid_range': 'non-empty string'},
        {'column': 'parking_type', 'data_type': 'categorical', 'description': 'Parking infrastructure type', 'valid_range': 'garage, surface, street'},
        {'column': 'parking_zone', 'data_type': 'categorical', 'description': 'Logical parking demand zone', 'valid_range': 'defined zone profile'},
        {'column': 'city', 'data_type': 'string', 'description': 'City where parking facility is located', 'valid_range': 'non-empty string'},
        {'column': 'latitude', 'data_type': 'float', 'description': 'Parking latitude coordinate', 'valid_range': '-90 to 90'},
        {'column': 'longitude', 'data_type': 'float', 'description': 'Parking longitude coordinate', 'valid_range': '-180 to 180'},
        {'column': 'capacity', 'data_type': 'integer', 'description': 'Total parking capacity', 'valid_range': 'positive integer'},
        {'column': 'occupied_slots', 'data_type': 'integer', 'description': 'Occupied slots at timestamp', 'valid_range': '0 to capacity'},
        {'column': 'available_slots', 'data_type': 'integer', 'description': 'Available slots at timestamp', 'valid_range': '0 to capacity'},
        {'column': 'parking_cost', 'data_type': 'float', 'description': 'Parking cost per hour', 'valid_range': '0 or greater'},
        {'column': 'covered_parking', 'data_type': 'boolean', 'description': 'Whether parking is covered', 'valid_range': 'true or false'},
        {'column': 'ev_charging', 'data_type': 'boolean', 'description': 'Whether EV charging is available', 'valid_range': 'true or false'},
        {'column': 'security_rating', 'data_type': 'float', 'description': 'Security score for parking facility', 'valid_range': '1.0 to 5.0'},
        {'column': 'accessibility', 'data_type': 'boolean', 'description': 'Accessibility availability flag', 'valid_range': 'true or false'},
        {'column': 'timestamp', 'data_type': 'datetime', 'description': 'Observation timestamp', 'valid_range': 'ISO 8601 UTC'},
        {'column': 'hour', 'data_type': 'integer', 'description': 'Hour of day', 'valid_range': '0 to 23'},
        {'column': 'minute', 'data_type': 'integer', 'description': 'Minute of hour', 'valid_range': '0 to 59'},
        {'column': 'day', 'data_type': 'integer', 'description': 'Day of month', 'valid_range': '1 to 31'},
        {'column': 'week', 'data_type': 'integer', 'description': 'ISO week number', 'valid_range': '1 to 53'},
        {'column': 'month', 'data_type': 'integer', 'description': 'Calendar month', 'valid_range': '1 to 12'},
        {'column': 'season', 'data_type': 'categorical', 'description': 'Season derived from timestamp', 'valid_range': 'winter, spring, summer, autumn'},
        {'column': 'weekend', 'data_type': 'boolean', 'description': 'Weekend flag', 'valid_range': 'true or false'},
        {'column': 'holiday', 'data_type': 'boolean', 'description': 'Holiday flag', 'valid_range': 'true or false'},
        {'column': 'peak_hour', 'data_type': 'boolean', 'description': 'Peak-hour flag', 'valid_range': 'true or false'},
        {'column': 'traffic_density', 'data_type': 'float', 'description': 'Traffic density index', 'valid_range': '0.0 to 1.0'},
        {'column': 'average_speed', 'data_type': 'float', 'description': 'Average road speed in kph', 'valid_range': '0 or greater'},
        {'column': 'road_congestion', 'data_type': 'float', 'description': 'Road congestion index', 'valid_range': '0.0 to 1.0'},
        {'column': 'eta', 'data_type': 'float', 'description': 'Estimated arrival time in minutes', 'valid_range': '0 or greater'},
        {'column': 'distance', 'data_type': 'float', 'description': 'Route distance in kilometers', 'valid_range': '0 or greater'},
        {'column': 'walking_distance', 'data_type': 'float', 'description': 'Estimated walking distance in kilometers', 'valid_range': '0 or greater'},
        {'column': 'temperature', 'data_type': 'float', 'description': 'Ambient temperature in Celsius', 'valid_range': 'reasonable weather range'},
        {'column': 'humidity', 'data_type': 'float', 'description': 'Relative humidity percentage', 'valid_range': '0 to 100'},
        {'column': 'rainfall', 'data_type': 'float', 'description': 'Rainfall in millimeters', 'valid_range': '0 or greater'},
        {'column': 'wind_speed', 'data_type': 'float', 'description': 'Wind speed in kph', 'valid_range': '0 or greater'},
        {'column': 'weather_condition', 'data_type': 'categorical', 'description': 'Weather state', 'valid_range': 'clear, cloudy, rainy, windy, foggy, stormy'},
        {'column': 'nearby_event', 'data_type': 'boolean', 'description': 'Nearby event presence flag', 'valid_range': 'true or false'},
        {'column': 'event_type', 'data_type': 'categorical', 'description': 'Nearby event classification', 'valid_range': 'sports, concert, conference, festival, retail_sale, community, religious, airport_peak, none'},
        {'column': 'expected_crowd', 'data_type': 'integer', 'description': 'Expected event crowd size', 'valid_range': '0 or greater'},
        {'column': 'event_distance', 'data_type': 'float', 'description': 'Distance to event in kilometers', 'valid_range': '0 or greater'},
        {'column': 'historical_occupancy', 'data_type': 'float', 'description': 'Historical average occupancy percentage', 'valid_range': '0 to 100'},
        {'column': 'average_daily_occupancy', 'data_type': 'float', 'description': 'Average daily occupancy percentage', 'valid_range': '0 to 100'},
        {'column': 'weekly_occupancy', 'data_type': 'float', 'description': 'Weekly occupancy percentage', 'valid_range': '0 to 100'},
        {'column': 'monthly_occupancy', 'data_type': 'float', 'description': 'Monthly occupancy percentage', 'valid_range': '0 to 100'},
        {'column': 'preferred_distance', 'data_type': 'float', 'description': 'User preferred walking or drive distance in km', 'valid_range': '0 or greater'},
        {'column': 'preferred_cost', 'data_type': 'float', 'description': 'User preferred parking cost', 'valid_range': '0 or greater'},
        {'column': 'vehicle_type', 'data_type': 'categorical', 'description': 'User vehicle type', 'valid_range': 'sedan, suv, compact, motorcycle, ev'},
        {'column': 'ev_vehicle', 'data_type': 'boolean', 'description': 'Whether the user drives an EV', 'valid_range': 'true or false'},
        {'column': 'predicted_occupancy', 'data_type': 'integer', 'description': 'Predicted occupied slots', 'valid_range': '0 to capacity'},
        {'column': 'occupancy_percentage', 'data_type': 'float', 'description': 'Predicted occupancy percentage', 'valid_range': '0 to 100'},
        {'column': 'availability_probability', 'data_type': 'float', 'description': 'Probability of suitable availability', 'valid_range': '0.0 to 1.0'},
    ]


def write_metadata() -> Path:
    METADATA_DIR.mkdir(parents=True, exist_ok=True)
    metadata_path = METADATA_DIR / 'column_metadata.json'
    with metadata_path.open('w', encoding='utf-8') as file_handle:
        json.dump(build_metadata(), file_handle, indent=2)
    return metadata_path


def generate_dataset(rows: int, output_path: Path, seed: int) -> Path:
    rng = random.Random(seed)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open('w', newline='', encoding='utf-8') as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=FIELDNAMES)
        writer.writeheader()
        for record_index in range(rows):
            writer.writerow(generate_row(record_index, rng))

    write_metadata()
    return output_path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description='Generate synthetic ParkSense AI parking datasets.')
    parser.add_argument('--rows', type=int, default=10000, choices=[10000, 50000, 100000, 500000], help='Number of records to generate')
    parser.add_argument('--output', type=str, default='', help='Output CSV path')
    parser.add_argument('--seed', type=int, default=20260718, help='Random seed for reproducibility')
    return parser.parse_args()


def default_output_for_rows(rows: int) -> Path:
    suffix = f'{rows // 1000}k' if rows >= 1000 else str(rows)
    return SYNTHETIC_DIR / f'parksense_synthetic_{suffix}.csv'


def main() -> None:
    args = parse_args()
    output_path = Path(args.output) if args.output else default_output_for_rows(args.rows)
    generated_path = generate_dataset(args.rows, output_path, args.seed)
    print(json.dumps({'generated_file': str(generated_path), 'rows': args.rows}, indent=2))


if __name__ == '__main__':
    main()