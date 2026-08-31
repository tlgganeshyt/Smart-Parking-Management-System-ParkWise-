from fastapi import APIRouter, Query

from app.services.traffic_service import traffic_service
from app.services.weather_service import weather_service

router = APIRouter()


@router.get('/weather', summary='Proxy and cache current weather metrics')
async def get_weather(
    lat: float = Query(..., description='Latitude coordinate'),
    lon: float = Query(..., description='Longitude coordinate')
) -> dict:
    """Retrieve weather data for coordinates (uses cached entries if within TTL)."""
    return await weather_service.get_current_weather(lat, lon)


@router.get('/traffic', summary='Proxy and cache routing and traffic metrics')
async def get_traffic(
    origin: str = Query(..., description='Origin coordinate pair (lat,lon)'),
    destination: str = Query(..., description='Destination coordinate pair (lat,lon)'),
    mode: str = Query('driving', description="Travel mode ('driving', 'walking', 'cycling')")
) -> dict:
    """Retrieve directions, ETAs, and traffic metrics from origin to destination."""
    return await traffic_service.get_route_and_traffic(origin, destination, mode)
