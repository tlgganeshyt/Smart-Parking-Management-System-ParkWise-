import logging
import math
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.lot import ParkingLot
from app.models.slot import ParkingSlot
from app.schemas.prediction import (
    EventInfo,
    ParkingInfo,
    PredictionRequest,
    TemporalInfo,
    UserContext,
    WeatherInfo as PredictWeatherInfo,
    TrafficInfo as PredictTrafficInfo,
)
from app.models.user import User
from app.schemas.recommendation import (
    RecommendationRequest,
    RecommendationResponseItem,
    UserPreferences,
)
from app.services.prediction_service import PredictionService
from app.services.traffic_service import traffic_service
from app.services.weather_service import weather_service

logger = logging.getLogger('parksense.services.recommendation')


class RecommendationService:
    """Service layer executing proximity filtering, ML prediction gathering, and weighted lot rankings with XAI reasons."""

    def __init__(self) -> None:
        self.prediction_service = PredictionService()

    async def get_recommendations(
        self,
        db: AsyncSession,
        request: RecommendationRequest,
        current_user: Optional[User] = None
    ) -> List[RecommendationResponseItem]:
        """Rank nearby parking lots within 5km, evaluate PPS/PRS, and return top 5 recommendation items."""
        # 1. Fetch active lots within 5km using Haversine formula in SQL
        lat_rad = math.radians(request.dest_lat)
        lon_rad = math.radians(request.dest_lon)

        # Haversine expression (distance in km)
        distance_expr = 6371 * func.acos(
            func.cos(lat_rad) * func.cos(func.radians(ParkingLot.latitude)) *
            func.cos(func.radians(ParkingLot.longitude) - lon_rad) +
            func.sin(lat_rad) * func.sin(func.radians(ParkingLot.latitude))
        )

        query = (
            select(ParkingLot, distance_expr.label('distance'))
            .filter(ParkingLot.is_active == True, distance_expr <= 5.0)
            .order_by(distance_expr)
        )
        result = await db.execute(query)
        candidates = result.all()

        if not candidates:
            return []

        # 2. Extract preferences (overlay database defaults with request values if authenticated)
        if current_user and current_user.preference:
            db_prefs = current_user.preference
            prefs = UserPreferences(
                preferred_parking_type=db_prefs.preferred_parking_type,
                max_price=db_prefs.max_price,
                max_walking_distance_m=db_prefs.max_walking_distance_m,
                require_ev=db_prefs.require_ev,
                prefer_covered=db_prefs.prefer_covered,
                require_accessible=db_prefs.require_accessible
            )
            if request.preferences:
                req_prefs = request.preferences
                if req_prefs.require_ev is not False or 'require_ev' in req_prefs.model_fields_set:
                    prefs.require_ev = req_prefs.require_ev
                if req_prefs.require_accessible is not False or 'require_accessible' in req_prefs.model_fields_set:
                    prefs.require_accessible = req_prefs.require_accessible
                if req_prefs.prefer_covered is not False or 'prefer_covered' in req_prefs.model_fields_set:
                    prefs.prefer_covered = req_prefs.prefer_covered
                if 'max_price' in req_prefs.model_fields_set:
                    prefs.max_price = req_prefs.max_price
                if 'max_walking_distance_m' in req_prefs.model_fields_set:
                    prefs.max_walking_distance_m = req_prefs.max_walking_distance_m
                if req_prefs.weights is not None:
                    prefs.weights = req_prefs.weights
        else:
            prefs = request.preferences or UserPreferences()
        recommendations: List[RecommendationResponseItem] = []

        for candidate_lot, distance_km in candidates:
            distance_m = distance_km * 1000.0

            # Price filter
            if prefs.max_price is not None and candidate_lot.price_per_hour > prefs.max_price:
                continue

            # Distance filter
            if prefs.max_walking_distance_m is not None and distance_m > prefs.max_walking_distance_m:
                continue

            # Check EV slots
            ev_result = await db.execute(
                select(ParkingSlot).filter(
                    ParkingSlot.lot_id == candidate_lot.id,
                    ParkingSlot.is_ev_enabled == True,
                    ParkingSlot.is_active == True
                )
            )
            has_ev = ev_result.scalars().first() is not None
            if prefs.require_ev and not has_ev:
                continue

            # Check Accessible slots
            acc_result = await db.execute(
                select(ParkingSlot).filter(
                    ParkingSlot.lot_id == candidate_lot.id,
                    ParkingSlot.is_accessible == True,
                    ParkingSlot.is_active == True
                )
            )
            has_accessible = acc_result.scalars().first() is not None
            if prefs.require_accessible and not has_accessible:
                continue

            # 3. Gather real-time context
            weather = await weather_service.get_current_weather(
                candidate_lot.latitude, candidate_lot.longitude
            )
            origin_str = f'{request.origin_lat},{request.origin_lon}'
            dest_str = f'{candidate_lot.latitude},{candidate_lot.longitude}'
            traffic = await traffic_service.get_route_and_traffic(
                origin_str, dest_str, request.travel_mode
            )

            # 4. Request ML Availability Prediction
            predicted_occupancy_rate = await self._query_occupancy_prediction(
                candidate_lot, weather, traffic, distance_km, has_ev, has_accessible
            )

            # 5. Calculate PPS, PRS & Weighted Score
            pps = await self._calculate_pps(db, candidate_lot, predicted_occupancy_rate)
            prs = await self._calculate_prs(candidate_lot, weather, traffic, predicted_occupancy_rate)
            rec_score = await self._calculate_recommendation_score(
                candidate_lot, pps, distance_m, traffic, weather, has_ev, has_accessible, prefs
            )

            # 6. Generate Explainable AI justification
            explanation = self._generate_explanation(candidate_lot, pps, distance_m, traffic, weather, has_ev, prefs)

            recommendations.append(
                RecommendationResponseItem(
                    lot_id=candidate_lot.id,
                    name=candidate_lot.name,
                    latitude=candidate_lot.latitude,
                    longitude=candidate_lot.longitude,
                    price_per_hour=candidate_lot.price_per_hour,
                    distance_to_dest_m=round(distance_m, 1),
                    eta_seconds=float(traffic['duration_s']),
                    pps=round(pps, 1),
                    prs=round(prs, 1),
                    recommendation_score=round(rec_score, 1),
                    explanation=explanation
                )
            )

        # Sort by final recommendation score descending, limit to Top 5
        recommendations.sort(key=lambda x: x.recommendation_score, reverse=True)
        return recommendations[:5]

    async def _query_occupancy_prediction(
        self,
        lot: ParkingLot,
        weather: Dict[str, Any],
        traffic: Dict[str, Any],
        distance_km: float,
        has_ev: bool,
        has_accessible: bool
    ) -> float:
        """Call prediction service to get predicted availability probability."""
        now = datetime.now(timezone.utc)
        request = PredictionRequest(
            request_id=f'rec_pred_{lot.id}',
            lot_id=lot.id,
            zone_id=lot.parking_zone_id,
            parking_info=ParkingInfo(
                parking_type=lot.parking_type,
                parking_zone=lot.parking_zone_id.replace('zone_', ''),
                city='Oakland',
                latitude=lot.latitude,
                longitude=lot.longitude,
                capacity=lot.capacity,
                parking_cost=lot.price_per_hour,
                covered_parking=(lot.parking_type == 'garage'),
                ev_charging=has_ev,
                security_rating=4.5,  # stable default security rating
                accessibility=has_accessible
            ),
            traffic_info=PredictTrafficInfo(
                traffic_density=traffic['traffic']['traffic_density'],
                average_speed=traffic['traffic']['average_speed'],
                road_congestion=traffic['traffic']['road_congestion']
            ),
            weather_info=PredictWeatherInfo(
                temperature=weather['temperature'],
                humidity=weather['humidity'],
                rainfall=weather['rainfall'],
                wind_speed=weather['wind_speed'],
                weather_condition=weather['weather_condition']
            ),
            event_info=EventInfo(
                nearby_event=False,
                event_type='none',
                expected_crowd=0,
                event_distance=999.0
            ),
            user_context=UserContext(
                eta=traffic['duration_s'] / 60.0,
                distance=traffic['distance_m'] / 1000.0,
                walking_distance=distance_km,
                preferred_distance=1.0,
                preferred_cost=10.0,
                vehicle_type='suv',
                ev_vehicle=has_ev
            ),
            temporal_info=TemporalInfo(
                timestamp=now,
                hour=now.hour,
                minute=now.minute,
                day=now.day,
                week=now.isocalendar()[1],
                month=now.month,
                season='summer',
                weekend=(now.weekday() >= 5),
                holiday=False,
                peak_hour=(now.hour in [8, 9, 17, 18])
            )
        )
        try:
            pred_result = self.prediction_service.predict(request)
            return float(pred_result.parking_probability_score)
        except Exception as e:
            logger.error(f'Prediction infer failed for recommendation engine: {e}')
            # fallback availability probability
            return 0.5

    async def _calculate_pps(self, db: AsyncSession, lot: ParkingLot, availability_rate: float) -> float:
        """Calculate Parking Probability Score (PPS) combining occupancy forecast and vacancy sensors."""
        slots_result = await db.execute(
            select(ParkingSlot).filter(ParkingSlot.lot_id == lot.id, ParkingSlot.is_active == True)
        )
        lot_slots = list(slots_result.scalars().all())
        total_slots = len(lot_slots) or lot.capacity
        vacant_slots = len([s for s in lot_slots if not s.is_occupied])
        sensor_vacancy_rate = vacant_slots / total_slots

        # PPS Formula: 70% predicted availability + 30% live sensor vacancy
        pps = (0.7 * availability_rate + 0.3 * sensor_vacancy_rate) * 100.0
        return max(0.0, min(100.0, pps))

    async def _calculate_prs(
        self,
        lot: ParkingLot,
        weather: Dict[str, Any],
        traffic: Dict[str, Any],
        availability_rate: float
    ) -> float:
        """Calculate Parking Risk Score (PRS) composite risk metrics."""
        occupancy_rate = 1.0 - availability_rate
        congestion_ratio = traffic['traffic']['road_congestion']

        # Weather risk: uncovered parking in precipitation carries high risk
        weather_cond = weather['weather_condition']
        weather_risk = 100.0 if (weather_cond in ['stormy', 'rainy'] and lot.parking_type != 'garage') else 0.0

        # Travel ETA risk: longer travel times increase probability of spot depletion before arrival
        eta_seconds = traffic['duration_s']
        eta_risk = min((eta_seconds / 1800.0) * 100.0, 100.0)  # max risk reached at 30 mins

        prs = 0.5 * (occupancy_rate * 100.0) + 0.2 * (congestion_ratio * 100.0) + 0.1 * weather_risk + 0.2 * eta_risk
        return max(0.0, min(100.0, prs))

    async def _calculate_recommendation_score(
        self,
        lot: ParkingLot,
        pps: float,
        walking_distance_m: float,
        traffic: Dict[str, Any],
        weather: Dict[str, Any],
        has_ev: bool,
        has_accessible: bool,
        prefs: UserPreferences
    ) -> float:
        """Evaluate weighted recommendation score based on configurable preferences."""
        # Default Weights
        weights = {
            'availability': 0.40,
            'eta': 0.20,
            'walking_distance': 0.15,
            'cost': 0.10,
            'weather': 0.05,
            'security': 0.05,
            'user_preference': 0.05
        }
        if prefs.weights:
            weights.update(prefs.weights)

        # Normalize components [0.0 - 1.0]
        avail_score = pps / 100.0
        eta_score = 1.0 - min(traffic['duration_s'] / 1800.0, 1.0)
        walking_score = 1.0 - min(walking_distance_m / 1000.0, 1.0)
        cost_score = 1.0 - min(lot.price_per_hour / 15.0, 1.0)

        weather_cond = weather['weather_condition']
        weather_score = 0.5 if (weather_cond in ['stormy', 'rainy'] and lot.parking_type != 'garage') else 1.0
        security_score = (4.5 - 1.0) / 4.0  # scaled stable security rating of 4.5

        # Preference Match Score
        pref_score = 1.0
        if prefs.prefer_covered and lot.parking_type != 'garage':
            pref_score -= 0.3
        if prefs.require_ev and not has_ev:
            pref_score -= 0.3
        if prefs.require_accessible and not has_accessible:
            pref_score -= 0.3
        pref_score = max(0.0, pref_score)

        final_score = (
            weights['availability'] * avail_score +
            weights['eta'] * eta_score +
            weights['walking_distance'] * walking_score +
            weights['cost'] * cost_score +
            weights['weather'] * weather_score +
            weights['security'] * security_score +
            weights['user_preference'] * pref_score
        ) * 100.0

        return max(0.0, min(100.0, final_score))

    def _generate_explanation(
        self,
        lot: ParkingLot,
        pps: float,
        walking_distance_m: float,
        traffic: Dict[str, Any],
        weather: Dict[str, Any],
        has_ev: bool,
        prefs: UserPreferences
    ) -> str:
        """Generate human-readable justification for the rank assignment (Explainable AI)."""
        congestion = traffic['traffic']['road_congestion']
        weather_cond = weather['weather_condition']

        if pps > 80.0 and walking_distance_m < 300.0:
            return 'Recommended because availability is high and walking distance is short.'
        if lot.price_per_hour <= 3.0 and congestion > 0.4:
            return 'Lower ranked due to heavy traffic despite low parking cost.'
        if weather_cond in ['stormy', 'rainy'] and lot.parking_type != 'garage':
            return "Weather reduced this lot's score because it is uncovered."
        if prefs.require_ev and has_ev:
            return 'Highly rated as it features active EV charging slots per your preference.'

        price_rupees = lot.price_per_hour * 83.0
        return f'Recommended lot offering balanced pricing of ₹{price_rupees:.2f}/hr and {round(walking_distance_m)}m walking distance.'


recommendation_service = RecommendationService()
