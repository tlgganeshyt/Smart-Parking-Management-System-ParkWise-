import asyncio
import sys

if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from fastapi.testclient import TestClient

from app.main import app
from app.services.traffic_service import traffic_service
from app.services.weather_service import weather_service

client = TestClient(app)


def test_weather_proxy_and_caching():
    """Verify that current weather proxy resolves requests and implements cache TTL."""
    # Reset weather service cache
    weather_service._cache.clear()

    # 1. First fetch triggers a live/mock generator fetch
    response = client.get('/api/v1/external/weather?lat=19.0760&lon=72.8777')
    assert response.status_code == 200
    data = response.json()
    assert 'temperature' in data
    assert 'weather_condition' in data

    # Verify cache key exists
    rounded = weather_service._round_coords(19.0760, 72.8777)
    assert rounded in weather_service._cache

    # 2. Modify cached value directly to verify caching behaves as expected
    weather_service._cache[rounded] = (
        weather_service._cache[rounded][0],
        {
            'temperature': 99.9,
            'humidity': 10.0,
            'rainfall': 0.0,
            'wind_speed': 5.0,
            'weather_condition': 'clear'
        }
    )

    # 3. Second fetch must hit the cache and return our modified temp
    cached_response = client.get('/api/v1/external/weather?lat=19.0760&lon=72.8777')
    assert cached_response.status_code == 200
    assert cached_response.json()['temperature'] == 99.9


def test_traffic_proxy_and_caching():
    """Verify that routing/traffic proxy resolves requests and caches results."""
    # Reset traffic cache
    traffic_service._cache.clear()

    # 1. First fetch
    response = client.get('/api/v1/external/traffic?origin=19.0760,72.8777&destination=19.0860,72.8877&mode=driving')
    assert response.status_code == 200
    data = response.json()
    assert 'distance_m' in data
    assert 'traffic' in data

    # Verify cache key
    cache_key = ('19.0760,72.8777', '19.0860,72.8877', 'driving')
    assert cache_key in traffic_service._cache

    # 2. Modify cached value
    traffic_service._cache[cache_key] = (
        traffic_service._cache[cache_key][0],
        {
            'distance_m': 7777.7,
            'duration_s': 300,
            'normal_duration_s': 200,
            'polyline': 'abc',
            'traffic': {
                'traffic_density': 0.5,
                'average_speed': 35.0,
                'road_congestion': 0.5
            }
        }
    )

    # 3. Second fetch
    cached_response = client.get('/api/v1/external/traffic?origin=19.0760,72.8777&destination=19.0860,72.8877&mode=driving')
    assert cached_response.status_code == 200
    assert cached_response.json()['distance_m'] == 7777.7


def test_websocket_endpoints():
    """Verify that clients can establish a WebSocket connection and register subscriptions."""
    with client.websocket_connect('/api/v1/parking/ws') as websocket:
        # Subscribe
        websocket.send_json({'action': 'subscribe', 'lot_id': 'PK-TEST-1'})
        response = websocket.receive_json()
        assert response['status'] == 'subscribed'
        assert response['lot_id'] == 'PK-TEST-1'

        # Verify active connection is counted inside manager
        from app.api.endpoints.websocket import manager
        assert len(manager.active_connections) > 0
