import logging
import time
from typing import Any, Dict, Tuple

import httpx

from app.core.config import get_settings

logger = logging.getLogger('parksense.services.weather')


class WeatherService:
    """Service fetching real-time weather from OpenWeatherMap with TTL caching and mock fallbacks."""

    def __init__(self) -> None:
        self.settings = get_settings()
        # In-memory cache mapping: (lat_rounded, lon_rounded) -> (expiry_time, weather_dict)
        self._cache: Dict[Tuple[float, float], Tuple[float, Dict[str, Any]]] = {}

    def _round_coords(self, lat: float, lon: float) -> Tuple[float, float]:
        """Round coordinates to 3 decimal places (~110m grid) to consolidate cache entries."""
        return round(lat, 3), round(lon, 3)

    async def get_current_weather(self, lat: float, lon: float) -> Dict[str, Any]:
        """Fetch current weather for coordinates. Returns mock data if no API key configured."""
        rounded = self._round_coords(lat, lon)
        now = time.time()

        # Check cache
        if rounded in self._cache:
            expiry, cached_data = self._cache[rounded]
            if now < expiry:
                logger.debug(f'Weather cache hit for {rounded}')
                return cached_data
            else:
                del self._cache[rounded]

        # Fetch new data
        if not self.settings.openweathermap_api_key:
            # Fallback mock mode
            weather_data = self._generate_mock_weather(lat, lon)
            logger.info(f'OpenWeatherMap key missing. Using mock weather for {rounded}')
        else:
            try:
                weather_data = await self._fetch_live_weather(lat, lon)
            except Exception as e:
                logger.error(f'Failed to fetch live weather, falling back to mock: {e}')
                weather_data = self._generate_mock_weather(lat, lon)

        # Store in cache
        expiry = now + self.settings.weather_cache_ttl
        self._cache[rounded] = (expiry, weather_data)
        return weather_data

    async def _fetch_live_weather(self, lat: float, lon: float) -> Dict[str, Any]:
        url = 'https://api.openweathermap.org/data/2.5/weather'
        params = {
            'lat': lat,
            'lon': lon,
            'appid': self.settings.openweathermap_api_key,
            'units': 'metric'  # Celsius
        }

        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            data = response.json()

        # Parse rainfall (often missing from OpenWeatherMap response if not raining)
        rainfall = 0.0
        if 'rain' in data:
            rainfall = data['rain'].get('1h', data['rain'].get('3h', 0.0))

        # Map weather condition string to ML validation schema
        main_cond = data['weather'][0]['main'].lower() if data.get('weather') else 'clear'
        condition = 'clear'
        if 'rain' in main_cond or 'drizzle' in main_cond:
            condition = 'rainy'
        elif 'thunderstorm' in main_cond:
            condition = 'stormy'
        elif 'cloud' in main_cond:
            condition = 'cloudy'
        elif 'fog' in main_cond or 'mist' in main_cond or 'haze' in main_cond:
            condition = 'foggy'
        elif 'wind' in main_cond:
            condition = 'windy'

        return {
            'temperature': float(data['main']['temp']),
            'humidity': float(data['main']['humidity']),
            'rainfall': float(rainfall),
            'wind_speed': float(data['wind']['speed'] * 3.6),  # convert m/s to km/h
            'weather_condition': condition
        }

    def _generate_mock_weather(self, lat: float, lon: float) -> Dict[str, Any]:
        """Return stable, deterministic mock weather based on latitude and current hour."""
        current_hour = time.localtime().tm_hour
        # Stable variations based on coordinates
        base_temp = 18.0 + (lat % 5.0)
        temp_cycle = 4.0 * (1.0 - abs(14 - current_hour) / 12.0)  # Peak at 2 PM

        return {
            'temperature': round(base_temp + temp_cycle, 1),
            'humidity': 65.0,
            'rainfall': 0.0,
            'wind_speed': 12.5,
            'weather_condition': 'clear' if current_hour in range(6, 18) else 'cloudy'
        }


weather_service = WeatherService()
