# Domain Model

## 1. Parking Lot

Purpose: Represents a physical parking facility or commercial lot.

Fields:

- `id`: string, unique identifier.
- `name`: string, human-readable lot name.
- `address`: string, street address.
- `latitude`: number, decimal degrees.
- `longitude`: number, decimal degrees.
- `capacity`: integer, total parking capacity.
- `parking_zone_id`: string, parent zone reference.
- `parking_type`: string, public/private/garage/street.
- `price_per_hour`: number, non-negative.
- `is_active`: boolean.
- `created_at`: datetime.
- `updated_at`: datetime.

Relationships:

- Belongs to one Parking Zone.
- Contains many Parking Slots.
- Has many Parking Occupancy snapshots.

Data Types: string, number, integer, boolean, datetime.

Validation Rules:

- Capacity must be greater than zero.
- Latitude and longitude must be valid coordinates.
- Price must be non-negative.

Future ML Usage:

- Location, capacity, and price feed ranking and probability models.

Example JSON:

```json
{
  "id": "lot_101",
  "name": "Central Plaza Garage",
  "address": "120 Market Street, San Francisco, CA",
  "latitude": 37.7932,
  "longitude": -122.3966,
  "capacity": 420,
  "parking_zone_id": "zone_downtown_01",
  "parking_type": "garage",
  "price_per_hour": 6.5,
  "is_active": true,
  "created_at": "2026-07-18T08:00:00Z",
  "updated_at": "2026-07-18T08:00:00Z"
}
```

## 2. Parking Slot

Purpose: Represents an individual parking space inside a lot.

Fields:

- `id`: string.
- `lot_id`: string.
- `slot_code`: string.
- `slot_type`: string, regular/EV/handicap/compact.
- `is_occupied`: boolean.
- `is_reserved`: boolean.
- `is_ev_enabled`: boolean.
- `is_accessible`: boolean.
- `last_seen_at`: datetime.

Relationships:

- Belongs to one Parking Lot.
- Can appear in occupancy snapshots.

Validation Rules:

- `slot_code` must be unique inside a lot.
- Status flags must be boolean.

Future ML Usage:

- Slot type and availability contribute to fine-grained recommendation logic.

Example JSON:

```json
{
  "id": "slot_8841",
  "lot_id": "lot_101",
  "slot_code": "B-42",
  "slot_type": "regular",
  "is_occupied": false,
  "is_reserved": false,
  "is_ev_enabled": false,
  "is_accessible": false,
  "last_seen_at": "2026-07-18T08:05:00Z"
}
```

## 3. Parking Zone

Purpose: Logical geographic area for grouping lots and demand patterns.

Fields:

- `id`: string.
- `name`: string.
- `city`: string.
- `region`: string.
- `geofence`: object or string reference.
- `priority_level`: integer.
- `average_price`: number.
- `notes`: string.

Relationships:

- Contains many Parking Lots.
- Used by prediction and recommendation scoring.

Validation Rules:

- Priority should be within an allowed range.
- Zone geometry must be valid.

Future ML Usage:

- Zone identity supports zone-level demand forecasting and stratified analytics.

Example JSON:

```json
{
  "id": "zone_downtown_01",
  "name": "Downtown Core",
  "city": "San Francisco",
  "region": "CA",
  "geofence": "POLYGON((...))",
  "priority_level": 1,
  "average_price": 7.2,
  "notes": "High demand during business hours"
}
```

## 4. Parking Occupancy

Purpose: Captures occupancy state at a point in time.

Fields:

- `id`: string.
- `lot_id`: string.
- `zone_id`: string.
- `timestamp`: datetime.
- `occupied_slots`: integer.
- `available_slots`: integer.
- `capacity`: integer.
- `occupancy_rate`: number.
- `source`: string.

Relationships:

- Belongs to Parking Lot.
- Belongs to Parking Zone.

Validation Rules:

- `occupied_slots + available_slots` should not exceed capacity.
- Occupancy rate must be between 0 and 1.

Future ML Usage:

- Historical occupancy drives time-series features and peak detection.

Example JSON:

```json
{
  "id": "occ_7781",
  "lot_id": "lot_101",
  "zone_id": "zone_downtown_01",
  "timestamp": "2026-07-18T08:05:00Z",
  "occupied_slots": 312,
  "available_slots": 108,
  "capacity": 420,
  "occupancy_rate": 0.7428,
  "source": "sensor_fusion"
}
```

## 5. Prediction Request

Purpose: The input contract used to request availability forecasting.

Fields:

- `request_id`: string.
- `user_id`: string.
- `destination`: object.
- `current_location`: object.
- `eta`: object.
- `preferred_time`: datetime.
- `context_snapshot`: object.

Relationships:

- Produces one Prediction Result.

Validation Rules:

- Destination is required.
- ETA must be present or derivable.

Future ML Usage:

- Becomes the canonical inference payload.

Example JSON:

```json
{
  "request_id": "pred_req_901",
  "user_id": "user_27",
  "destination": { "lat": 37.7932, "lng": -122.3966 },
  "current_location": { "lat": 37.781, "lng": -122.404 },
  "eta": { "minutes": 14, "distance_km": 4.3 },
  "preferred_time": "2026-07-18T08:20:00Z",
  "context_snapshot": {}
}
```

## 6. Prediction Result

Purpose: Forecast output containing scores, confidence, and metadata.

Fields:

- `request_id`: string.
- `lot_id`: string.
- `zone_id`: string.
- `parking_probability_score`: number.
- `parking_risk_score`: string.
- `prediction_confidence`: string.
- `confidence_value`: number.
- `score_basis`: object.
- `model_version`: string.
- `generated_at`: datetime.

Relationships:

- Belongs to Prediction Request.
- Feeds Recommendation Request.

Validation Rules:

- Scores must be within defined ranges.
- Confidence values must be normalized.

Future ML Usage:

- Direct model output and audit artifact.

Example JSON:

```json
{
  "request_id": "pred_req_901",
  "lot_id": "lot_101",
  "zone_id": "zone_downtown_01",
  "parking_probability_score": 0.87,
  "parking_risk_score": "medium",
  "prediction_confidence": "high",
  "confidence_value": 0.91,
  "score_basis": { "traffic": 0.74, "weather": 0.12, "occupancy": 0.88 },
  "model_version": "pps-v1",
  "generated_at": "2026-07-18T08:06:00Z"
}
```

## 7. Recommendation Request

Purpose: Ranking request built from prediction and context.

Fields:

- `request_id`: string.
- `prediction_result_id`: string.
- `destination`: object.
- `constraints`: object.
- `user_preferences`: object.

Relationships:

- Consumes Prediction Result.
- Produces Recommendation Result.

Validation Rules:

- Must include prediction context.

Future ML Usage:

- Enables ranking and alternative generation.

Example JSON:

```json
{
  "request_id": "rec_req_551",
  "prediction_result_id": "pred_res_901",
  "destination": { "lat": 37.7932, "lng": -122.3966 },
  "constraints": { "max_walk_minutes": 8, "max_price": 10 },
  "user_preferences": { "prefer_ev": false, "prefer_garage": true }
}
```

## 8. Recommendation Result

Purpose: Ranked parking choices and explanation payload.

Fields:

- `request_id`: string.
- `top_parking_options`: array.
- `selected_option`: object.
- `alternatives`: array.
- `explanation`: object.
- `generated_at`: datetime.

Relationships:

- Belongs to Recommendation Request.
- Consumed by frontend dashboard.

Validation Rules:

- Top results must be ordered by score.

Future ML Usage:

- Serves as the user-facing decision response.

Example JSON:

```json
{
  "request_id": "rec_req_551",
  "top_parking_options": [],
  "selected_option": { "lot_id": "lot_101", "score": 0.94 },
  "alternatives": [],
  "explanation": {
    "selected_because": ["closest availability", "low risk", "acceptable price"],
    "rejected_others": ["higher price", "longer walk", "lower confidence"]
  },
  "generated_at": "2026-07-18T08:06:20Z"
}
```

## 9. Traffic Data

Purpose: Captures traffic intensity, road speed, and congestion context.

Fields:

- `id`: string.
- `route_id`: string.
- `timestamp`: datetime.
- `traffic_density`: number.
- `road_speed`: number.
- `travel_time_minutes`: number.
- `congestion_level`: string.

Validation Rules:

- Speed and travel time must be non-negative.

Future ML Usage:

- Strong feature source for ETA and demand pressure.

Example JSON:

```json
{
  "id": "traffic_1001",
  "route_id": "route_88",
  "timestamp": "2026-07-18T08:05:00Z",
  "traffic_density": 0.76,
  "road_speed": 29.5,
  "travel_time_minutes": 14.2,
  "congestion_level": "medium"
}
```

## 10. Weather Data

Purpose: Captures weather context affecting parking demand and walking comfort.

Fields:

- `id`: string.
- `timestamp`: datetime.
- `temperature_c`: number.
- `rain_mm`: number.
- `wind_speed_kph`: number.
- `weather_condition`: string.

Validation Rules:

- Temperature and precipitation must be numeric.

Future ML Usage:

- Weather conditions influence probability and risk scoring.

Example JSON:

```json
{
  "id": "weather_51",
  "timestamp": "2026-07-18T08:05:00Z",
  "temperature_c": 24.1,
  "rain_mm": 0,
  "wind_speed_kph": 12.4,
  "weather_condition": "clear"
}
```

## 11. Nearby Event

Purpose: Represents a nearby event likely to affect parking pressure.

Fields:

- `id`: string.
- `name`: string.
- `event_type`: string.
- `start_time`: datetime.
- `end_time`: datetime.
- `distance_km`: number.
- `attendance_estimate`: integer.

Validation Rules:

- End time must be after start time.

Future ML Usage:

- Event intensity contributes to demand forecasting.

Example JSON:

```json
{
  "id": "event_88",
  "name": "City Tech Expo",
  "event_type": "conference",
  "start_time": "2026-07-18T09:00:00Z",
  "end_time": "2026-07-18T17:00:00Z",
  "distance_km": 1.8,
  "attendance_estimate": 5200
}
```

## 12. Road Information

Purpose: Stores road restrictions, closures, and driveability context.

Fields:

- `id`: string.
- `road_name`: string.
- `status`: string.
- `speed_limit_kph`: number.
- `closure_flag`: boolean.
- `notes`: string.

Validation Rules:

- Status must be from an allowed list.

Future ML Usage:

- Road restrictions feed route scoring and ETA adjustment.

Example JSON:

```json
{
  "id": "road_19",
  "road_name": "Market Street",
  "status": "open",
  "speed_limit_kph": 40,
  "closure_flag": false,
  "notes": "Normal weekday traffic"
}
```

## 13. ETA Information

Purpose: Represents estimated arrival and walk times.

Fields:

- `id`: string.
- `travel_minutes`: number.
- `walk_minutes`: number.
- `distance_km`: number.
- `calculated_at`: datetime.

Validation Rules:

- All time values must be non-negative.

Future ML Usage:

- ETA is a direct recommendation input.

Example JSON:

```json
{
  "id": "eta_220",
  "travel_minutes": 14,
  "walk_minutes": 7,
  "distance_km": 4.3,
  "calculated_at": "2026-07-18T08:05:30Z"
}
```

## 14. User Preferences

Purpose: Stores user-level parking preferences and soft constraints.

Fields:

- `user_id`: string.
- `preferred_parking_type`: string.
- `max_walk_minutes`: integer.
- `max_price`: number.
- `prefer_ev`: boolean.
- `prefer_accessible`: boolean.
- `avoid_street_parking`: boolean.

Validation Rules:

- Maximum walk minutes and price must be non-negative.

Future ML Usage:

- Personalization and ranking constraints.

Example JSON:

```json
{
  "user_id": "user_27",
  "preferred_parking_type": "garage",
  "max_walk_minutes": 8,
  "max_price": 10,
  "prefer_ev": false,
  "prefer_accessible": false,
  "avoid_street_parking": true
}
```

## 15. Prediction Confidence

Purpose: Confidence label for forecast reliability.

Allowed Values: High, Medium, Low, Very Low.

Validation Rules:

- Must be derived from a confidence function later.

Future ML Usage:

- Communicates forecast uncertainty to the decision layer.

Example JSON:

```json
{
  "prediction_confidence": "high",
  "confidence_value": 0.91
}
```

## 16. Parking Probability Score (PPS)

Purpose: Numeric likelihood score representing chance of finding suitable parking.

Validation Rules:

- Must be normalized to a fixed scale later.

Future ML Usage:

- Primary decision input for ranking and alerts.

Example JSON:

```json
{ "parking_probability_score": 0.87 }
```

## 17. Parking Risk Score (PRS)

Purpose: Risk label for parking failure or poor-quality parking outcomes.

Allowed Values: Low, Medium, High, Very High, Critical.

Future ML Usage:

- Helps suppress impossible or low-value parking candidates.

Example JSON:

```json
{ "parking_risk_score": "medium" }
```
