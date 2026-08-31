import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict

import joblib
import numpy as np
import pandas as pd

from app.core.config import get_settings
from app.schemas.prediction import PredictionRequest, PredictionResult, ScoreBasis

logger = logging.getLogger('parksense.backend.prediction_service')


class PredictionService:
    _model = None
    _preprocessor = None
    _metadata = None

    @classmethod
    def load_artifacts(cls) -> None:
        """Load model, preprocessor, and metadata from disk if not already loaded."""
        settings = get_settings()

        if cls._model is None:
            logger.info(f'Loading best model from {settings.model_path}')
            if not Path(settings.model_path).exists():
                raise FileNotFoundError(f'Model file not found at {settings.model_path}')
            cls._model = joblib.load(settings.model_path)

        if cls._preprocessor is None:
            logger.info(f'Loading preprocessor from {settings.preprocessor_path}')
            if not Path(settings.preprocessor_path).exists():
                raise FileNotFoundError(f'Preprocessor file not found at {settings.preprocessor_path}')
            cls._preprocessor = joblib.load(settings.preprocessor_path)

        if cls._metadata is None:
            logger.info(f'Loading model metadata from {settings.metadata_path}')
            if not Path(settings.metadata_path).exists():
                raise FileNotFoundError(f'Metadata file not found at {settings.metadata_path}')
            with open(settings.metadata_path, 'r', encoding='utf-8') as f:
                cls._metadata = json.load(f)

    @classmethod
    def get_metadata(cls) -> Dict[str, Any]:
        cls.load_artifacts()
        return cls._metadata

    def __init__(self) -> None:
        self.load_artifacts()

    def predict(self, request: PredictionRequest) -> PredictionResult:
        # Extract features from request
        parking = request.parking_info
        traffic = request.traffic_info
        weather = request.weather_info
        event = request.event_info
        user = request.user_context
        temporal = request.temporal_info

        # Engineer timestamp features
        timestamp = temporal.timestamp
        # Convert timestamp to UTC if it has timezone info
        if timestamp.tzinfo is not None:
            timestamp = timestamp.astimezone(timezone.utc)
        timestamp_year = timestamp.year
        timestamp_month = timestamp.month
        timestamp_day = timestamp.day
        timestamp_hour = timestamp.hour
        timestamp_dayofweek = timestamp.weekday()

        # Build flat features dictionary
        raw_features = {
            'parking_type': parking.parking_type,
            'parking_zone': parking.parking_zone,
            'city': parking.city,
            'latitude': parking.latitude,
            'longitude': parking.longitude,
            'capacity': parking.capacity,
            'parking_cost': parking.parking_cost,
            'covered_parking': parking.covered_parking,
            'ev_charging': parking.ev_charging,
            'security_rating': parking.security_rating,
            'accessibility': parking.accessibility,
            'hour': temporal.hour,
            'minute': temporal.minute,
            'day': temporal.day,
            'week': temporal.week,
            'month': temporal.month,
            'season': temporal.season,
            'weekend': temporal.weekend,
            'holiday': temporal.holiday,
            'peak_hour': temporal.peak_hour,
            'traffic_density': traffic.traffic_density,
            'average_speed': traffic.average_speed,
            'road_congestion': traffic.road_congestion,
            'eta': user.eta,
            'distance': user.distance,
            'walking_distance': user.walking_distance,
            'temperature': weather.temperature,
            'humidity': weather.humidity,
            'rainfall': weather.rainfall,
            'wind_speed': weather.wind_speed,
            'weather_condition': weather.weather_condition,
            'nearby_event': event.nearby_event,
            'event_type': event.event_type,
            'expected_crowd': event.expected_crowd,
            'event_distance': event.event_distance,
            'preferred_distance': user.preferred_distance,
            'preferred_cost': user.preferred_cost,
            'vehicle_type': user.vehicle_type,
            'ev_vehicle': user.ev_vehicle,
            'timestamp_year': timestamp_year,
            'timestamp_month': timestamp_month,
            'timestamp_day': timestamp_day,
            'timestamp_hour': timestamp_hour,
            'timestamp_dayofweek': timestamp_dayofweek,
        }

        # Create DataFrame
        metadata = self.get_metadata()
        ordered_columns = metadata.get('feature_columns', list(raw_features.keys()))

        # Build DataFrame with ordered columns to ensure correct preprocessor mapping
        df = pd.DataFrame([raw_features], columns=ordered_columns)

        # Run Preprocessing
        logger.info(f'Preprocessing features for lot_id={request.lot_id}')
        X_preprocessed = self._preprocessor.transform(df)

        # Run Inference
        logger.info(f'Running inference for lot_id={request.lot_id}')
        pred = self._model.predict(X_preprocessed)
        availability_probability = float(pred[0])
        # Clamp probability to [0.0, 1.0]
        availability_probability = max(0.0, min(1.0, availability_probability))

        # Heuristic 1: Confidence Value & Label
        # Base confidence represents our validation quality
        val_r2 = metadata.get('validation_metrics', {}).get('r2', 0.85)
        confidence_val = val_r2

        # Penalize confidence if dynamic features indicate high volatility (extreme traffic or weather)
        if traffic.road_congestion > 0.7 or traffic.traffic_density > 0.7:
            confidence_val -= 0.10
        if weather.weather_condition in ['stormy', 'foggy']:
            confidence_val -= 0.10
        elif weather.weather_condition in ['rainy', 'windy']:
            confidence_val -= 0.05
        if event.nearby_event:
            confidence_val -= 0.05

        confidence_val = max(0.0, min(1.0, confidence_val))

        # Map value to label
        if confidence_val >= 0.80:
            confidence_label = 'High'
        elif confidence_val >= 0.60:
            confidence_label = 'Medium'
        elif confidence_val >= 0.40:
            confidence_label = 'Low'
        else:
            confidence_label = 'Very Low'

        # Heuristic 2: Parking Risk Score (PRS)
        # Risk of parking failure is inversely proportional to availability probability
        if availability_probability >= 0.75:
            risk_label = 'low'
        elif availability_probability >= 0.50:
            risk_label = 'medium'
        elif availability_probability >= 0.25:
            risk_label = 'high'
        elif availability_probability >= 0.10:
            risk_label = 'very high'
        else:
            risk_label = 'critical'

        # Heuristic 3: Score Basis (explaining the prediction factors)
        # - traffic: traffic density and road congestion
        # - weather: weather condition severity
        # - occupancy: baseline probability (influenced by capacity/cost and peak hour)
        traffic_factor = float(traffic.road_congestion * 0.7 + traffic.traffic_density * 0.3)

        weather_severity = 0.0
        if weather.weather_condition == 'clear':
            weather_severity = 0.1
        elif weather.weather_condition == 'cloudy':
            weather_severity = 0.3
        elif weather.weather_condition in ['windy', 'rainy']:
            weather_severity = 0.6
        elif weather.weather_condition in ['stormy', 'foggy']:
            weather_severity = 0.9
        weather_factor = float(weather_severity)

        base_occupancy = 0.4
        if temporal.peak_hour:
            base_occupancy += 0.3
        if event.nearby_event:
            base_occupancy += 0.2
        occupancy_factor = float(min(1.0, base_occupancy))

        score_basis = ScoreBasis(
            traffic=traffic_factor,
            weather=weather_factor,
            occupancy=occupancy_factor
        )

        model_version = f"pps-{metadata.get('best_model', 'GBR')}-v1"

        # Generate unique request_id if not provided
        req_id = request.request_id or f"pred_req_{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S%f')[:-3]}"

        return PredictionResult(
            request_id=req_id,
            lot_id=request.lot_id,
            zone_id=request.zone_id,
            parking_probability_score=availability_probability,
            parking_risk_score=risk_label,
            prediction_confidence=confidence_label,
            confidence_value=confidence_val,
            score_basis=score_basis,
            model_version=model_version,
            generated_at=datetime.now(timezone.utc),
        )
