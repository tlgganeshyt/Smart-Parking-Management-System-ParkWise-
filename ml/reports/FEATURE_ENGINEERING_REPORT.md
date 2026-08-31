# Feature Engineering Report

## Recommended Target
- Primary target: availability_probability
- Target type: regression
- Reason: The dataset contains a continuous availability score that is suitable for supervised prediction without requiring label creation.

## Encoding Strategy
- One-hot encoding: parking_type, parking_zone, city, season, weather_condition, event_type, vehicle_type
- Label encoding: only as a fallback for model-specific experiments where ordinal compression is explicitly needed
- Boolean handling: keep boolean columns as binary indicators

## Scaling Strategy
- Scale numeric demand and distance features before linear, distance-based, or neural models
- Suggested scaled features: latitude, longitude, capacity, occupied_slots, available_slots, parking_cost, security_rating, hour, minute, day, week, month, traffic_density, average_speed, road_congestion, eta, distance, walking_distance, temperature, humidity, rainfall, wind_speed, expected_crowd, event_distance, historical_occupancy, average_daily_occupancy, weekly_occupancy, monthly_occupancy, preferred_distance, preferred_cost, predicted_occupancy, occupancy_percentage

## Normalization Strategy
- Normalize skewed or bounded positive features using log1p or min-max scaling where appropriate
- Suggested normalization candidates: parking_cost, eta, distance, walking_distance, rainfall, expected_crowd, event_distance, preferred_cost

## Features to Remove
- record_id, parking_id, parking_name, predicted_occupancy, occupancy_percentage

## Derived Features
- occupancy_utilization = occupied_slots / capacity
- free_space_ratio = available_slots / capacity
- cost_per_km = parking_cost / max(distance, 0.1)
- event_pressure = expected_crowd / max(event_distance, 0.1)
- travel_efficiency = average_speed / max(eta, 1.0)
- weather_severity = rainfall + wind_speed + humidity
- congestion_load = traffic_density * road_congestion
- parking_density = occupied_slots / max(capacity, 1)

## Time Features
- day_of_week
- is_weekend
- is_holiday
- is_peak_hour
- hour_sin
- hour_cos
- month_sin
- month_cos
- rolling_7d_mean_occupancy
- rolling_7d_std_occupancy

## Rolling Features
- 7-day rolling mean of occupancy by parking_id
- 7-day rolling standard deviation of occupancy by parking_zone
- 30-day rolling mean of availability_probability by city

## Interaction Features
- traffic_density x rainfall
- traffic_density x road_congestion
- nearby_event x expected_crowd
- parking_cost x distance
- eta x traffic_density
- weekend x parking_zone
- holiday x peak_hour
- temperature x humidity

## Model Candidates
- HistGradientBoostingRegressor
- RandomForestRegressor
- GradientBoostingRegressor
- ExtraTreesRegressor
- XGBoostRegressor or LightGBMRegressor when available
- CatBoostRegressor for mixed categorical and numeric features

## Notes
- The dataset is suitable for supervised regression on availability or occupancy signals.
- Identifiers should stay out of the training matrix to avoid leakage and memorization.
- Use time-based validation if you split by timestamp to preserve temporal structure.
