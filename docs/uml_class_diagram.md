# UML Class Diagram

```mermaid
classDiagram
  class ParkingLot {
    +string id
    +string name
    +string address
    +float latitude
    +float longitude
    +int capacity
    +float price_per_hour
  }

  class ParkingSlot {
    +string id
    +string lot_id
    +string slot_code
    +string slot_type
    +bool is_occupied
  }

  class ParkingZone {
    +string id
    +string name
    +string city
    +string region
  }

  class ParkingOccupancy {
    +string id
    +string lot_id
    +string zone_id
    +datetime timestamp
    +float occupancy_rate
  }

  class PredictionRequest {
    +string request_id
    +string user_id
    +object destination
    +object eta
  }

  class PredictionResult {
    +string request_id
    +string lot_id
    +float parking_probability_score
    +string parking_risk_score
    +string prediction_confidence
  }

  class RecommendationRequest {
    +string request_id
    +string prediction_result_id
    +object user_preferences
  }

  class RecommendationResult {
    +string request_id
    +object selected_option
    +array alternatives
    +object explanation
  }

  class TrafficData {
    +string id
    +string route_id
    +float traffic_density
    +float road_speed
    +float travel_time_minutes
  }

  class WeatherData {
    +string id
    +float temperature_c
    +float rain_mm
    +string weather_condition
  }

  class NearbyEvent {
    +string id
    +string name
    +string event_type
    +float distance_km
    +int attendance_estimate
  }

  class RoadInformation {
    +string id
    +string road_name
    +string status
    +bool closure_flag
  }

  class ETAInformation {
    +string id
    +int travel_minutes
    +int walk_minutes
    +float distance_km
  }

  class UserPreferences {
    +string user_id
    +string preferred_parking_type
    +int max_walk_minutes
    +float max_price
  }

  ParkingZone "1" --> "many" ParkingLot
  ParkingLot "1" --> "many" ParkingSlot
  ParkingLot "1" --> "many" ParkingOccupancy
  ParkingZone "1" --> "many" ParkingOccupancy
  PredictionRequest --> PredictionResult
  PredictionResult --> RecommendationRequest
  RecommendationRequest --> RecommendationResult
  TrafficData --> ETAInformation
  WeatherData --> PredictionRequest
  NearbyEvent --> PredictionRequest
  RoadInformation --> ETAInformation
  UserPreferences --> RecommendationRequest
```
