import logging
import time
from typing import Any, Dict, Tuple

import httpx

from app.core.config import get_settings

logger = logging.getLogger('parksense.services.traffic')


class TrafficService:
    """Service fetching directions, ETAs, and traffic congestion from Google Maps API with TTL caching and mock fallbacks."""

    def __init__(self) -> None:
        self.settings = get_settings()
        # In-memory cache mapping: (origin_str, dest_str, mode) -> (expiry_time, route_dict)
        self._cache: Dict[Tuple[str, str, str], Tuple[float, Dict[str, Any]]] = {}

    async def get_route_and_traffic(
        self,
        origin: str,
        destination: str,
        mode: str = 'driving'
    ) -> Dict[str, Any]:
        """Fetch routing details, distance, ETA, and traffic metrics."""
        cache_key = (origin.strip(), destination.strip(), mode.lower())
        now = time.time()

        # Check cache
        if cache_key in self._cache:
            expiry, cached_data = self._cache[cache_key]
            if now < expiry:
                logger.debug(f'Traffic cache hit for {cache_key}')
                return cached_data
            else:
                del self._cache[cache_key]

        # Fetch new data
        if not self.settings.google_maps_api_key:
            # Fallback mock mode
            route_data = self._generate_mock_route(origin, destination, mode)
            logger.info(f'Google Maps API key missing. Using mock routing for {cache_key}')
        else:
            try:
                route_data = await self._fetch_live_route(origin, destination, mode)
            except Exception as e:
                logger.error(f'Failed to fetch live route, falling back to mock: {e}')
                route_data = self._generate_mock_route(origin, destination, mode)

        # Store in cache
        expiry = now + self.settings.traffic_cache_ttl
        self._cache[cache_key] = (expiry, route_data)
        return route_data

    async def _fetch_live_route(self, origin: str, destination: str, mode: str) -> Dict[str, Any]:
        url = 'https://maps.googleapis.com/maps/api/directions/json'
        params = {
            'origin': origin,
            'destination': destination,
            'mode': mode,
            'departure_time': 'now',  # Enables traffic-aware ETA
            'key': self.settings.google_maps_api_key
        }

        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            data = response.json()

        if data.get('status') != 'OK':
            raise ValueError(f"Google Directions API returned status: {data.get('status')}")

        leg = data['routes'][0]['legs'][0]
        distance_meters = float(leg['distance']['value'])
        
        # Get normal duration vs traffic duration
        duration_seconds = float(leg['duration']['value'])
        duration_in_traffic_seconds = float(leg.get('duration_in_traffic', {}).get('value', duration_seconds))

        # Calculate speed in km/h
        speed_kmh = (distance_meters / 1000.0) / (duration_in_traffic_seconds / 3600.0) if duration_in_traffic_seconds > 0 else 30.0

        # Calculate congestion ratios
        congestion_index = 0.0
        if duration_in_traffic_seconds > duration_seconds:
            congestion_index = (duration_in_traffic_seconds - duration_seconds) / duration_seconds
            congestion_index = min(congestion_index, 1.0)

        # Extract path coordinates overview
        polyline = data['routes'][0]['overview_polyline']['points']

        return {
            'distance_m': distance_meters,
            'duration_s': duration_in_traffic_seconds,
            'normal_duration_s': duration_seconds,
            'polyline': polyline,
            'traffic': {
                'traffic_density': round(congestion_index * 0.8, 2),  # density ratio
                'average_speed': round(speed_kmh, 1),
                'road_congestion': round(congestion_index, 2)
            }
        }

    def _generate_mock_route(self, origin: str, destination: str, mode: str) -> Dict[str, Any]:
        """Generate static, mathematically computed mock route parameters between coordinate strings."""
        try:
            o_lat, o_lon = map(float, origin.split(','))
            d_lat, d_lon = map(float, destination.split(','))
        except Exception:
            # Fallback coordinates if parsing fails
            o_lat, o_lon = 37.7749, -122.4194
            d_lat, d_lon = 37.7849, -122.4094

        # Manhattan distance approximation in meters
        lat_dist_m = abs(o_lat - d_lat) * 111000
        lon_dist_m = abs(o_lon - d_lon) * 88000
        distance_m = lat_dist_m + lon_dist_m

        # Speeds depending on mode
        speed_map = {
            'driving': 12.0,   # ~43 km/h
            'walking': 1.4,    # ~5 km/h
            'cycling': 4.5     # ~16 km/h
        }
        speed_mps = speed_map.get(mode.lower(), 10.0)
        normal_duration = distance_m / speed_mps

        # Add mock traffic congestion for driving
        congestion = 0.0
        if mode.lower() == 'driving':
            # Traffic congestion depends on current hour (rush hour spikes)
            hour = time.localtime().tm_hour
            if hour in range(8, 10) or hour in range(17, 19):
                congestion = 0.45
            elif hour in range(12, 14):
                congestion = 0.20
            else:
                congestion = 0.05

        duration_with_traffic = normal_duration * (1.0 + congestion)
        speed_kmh = (distance_m / 1000.0) / (duration_with_traffic / 3600.0)

        # Generate a simple mock polyline (encoded straight line coordinates)
        # For simplicity, we return a short mock polyline string
        polyline = '_p~iF~ps|U_ulLnnqC_qdGqzbI'

        return {
            'distance_m': round(distance_m, 1),
            'duration_s': round(duration_with_traffic, 1),
            'normal_duration_s': round(normal_duration, 1),
            'polyline': polyline,
            'traffic': {
                'traffic_density': round(congestion * 0.8, 2),
                'average_speed': round(speed_kmh, 1),
                'road_congestion': round(congestion, 2)
            }
        }


traffic_service = TrafficService()
