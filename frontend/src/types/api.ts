export interface UserPreference {
  user_id: string;
  preferred_parking_type: 'garage' | 'surface' | 'street';
  max_price: number;
  max_walking_distance_m: number;
  require_ev: boolean;
  prefer_covered: boolean;
  require_accessible: boolean;
}

export interface User {
  id: string;
  email: string;
  full_name: string;
  is_active: boolean;
  is_admin: boolean;
  preference?: UserPreference;
}

export interface ParkingZone {
  id: string;
  name: string;
  description?: string;
  is_active: boolean;
  created_at: string;
}

export interface ParkingLot {
  id: string;
  name: string;
  address: string;
  latitude: number;
  longitude: number;
  capacity: number;
  parking_zone_id: string;
  parking_type: 'garage' | 'surface' | 'street';
  price_per_hour: number;
  is_active: boolean;
  created_at: string;
  district?: string;
  state?: string;
  city?: string;
  pin_code?: string;
  covered_open?: string;
  security_rating?: number;
  weather_compatibility?: string;
  popular_landmarks?: string;
}

export interface ParkingSlot {
  id: string;
  lot_id: string;
  slot_code: string;
  slot_type: 'standard' | 'ev' | 'accessible';
  is_occupied: boolean;
  is_reserved: boolean;
  is_active: boolean;
}

export interface ParkingAllocation {
  id: string;
  slot_id: string;
  user_id?: string;
  license_plate?: string;
  allocated_at: string;
  released_at?: string;
  status: 'active' | 'completed' | 'cancelled';
  is_active: boolean;
  created_at: string;
}

export interface WeatherInfo {
  temperature: number;
  humidity: number;
  rainfall: number;
  wind_speed: number;
  weather_condition: string;
}

export interface TrafficInfo {
  distance_m: number;
  duration_s: number;
  travel_mode: string;
  traffic: {
    traffic_density: number;
    average_speed: number;
    road_congestion: number;
  };
}

export interface RecommendationResponseItem {
  lot_id: string;
  name: string;
  latitude: number;
  longitude: number;
  price_per_hour: number;
  distance_to_dest_m: number;
  eta_seconds: number;
  pps: number;
  prs: number;
  recommendation_score: number;
  explanation: string;
}

export interface RecommendationResponse {
  recommendations: RecommendationResponseItem[];
}

export interface PredictionResult {
  request_id: string;
  lot_id: string;
  zone_id: string;
  parking_probability_score: number;
  parking_risk_score: string;
  prediction_confidence: string;
  confidence_value: number;
  score_basis: {
    traffic: number;
    weather: number;
    occupancy: number;
  };
  model_version: string;
  generated_at: string;
}

export interface ModelMetadataResponse {
  best_model: string;
  target: string;
  secondary_targets: string[];
  validation_metrics: Record<string, number>;
  test_metrics: Record<string, number>;
  feature_count: number;
  generated_at: string;
}
