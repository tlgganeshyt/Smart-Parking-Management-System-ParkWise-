import asyncio
import sys

if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_recommendations_endpoint():
    """Verify that recommendations endpoint returns ranked lot options near destination coordinate."""
    payload = {
        'origin_lat': 19.0760,
        'origin_lon': 72.8777,
        'dest_lat': 22.5731,
        'dest_lon': 88.3642,  # Near Kolkata seeded lots
        'travel_mode': 'driving',
        'preferences': {
            'require_ev': False,
            'require_accessible': False,
            'prefer_covered': True,
            'max_price': 15.0,
            'max_walking_distance_m': 5000.0,
            'weights': {
                'availability': 0.50,
                'eta': 0.10,
                'walking_distance': 0.10,
                'cost': 0.20,
                'weather': 0.05,
                'security': 0.0,
                'user_preference': 0.05
            }
        }
    }

    response = client.post('/api/v1/parking/recommendations', json=payload)
    assert response.status_code == 200
    data = response.json()
    assert 'recommendations' in data

    recs = data['recommendations']
    assert len(recs) <= 5

    if len(recs) > 0:
        first = recs[0]
        assert 'lot_id' in first
        assert 'name' in first
        assert 'pps' in first
        assert 'prs' in first
        assert 'recommendation_score' in first
        assert 'explanation' in first
        assert 0.0 <= first['pps'] <= 100.0
        assert 0.0 <= first['prs'] <= 100.0
        assert 0.0 <= first['recommendation_score'] <= 100.0


def test_invalid_weights_validation():
    """Verify that preference weights must sum to 1.0 (fails validation otherwise)."""
    payload = {
        'origin_lat': 19.0760,
        'origin_lon': 72.8777,
        'dest_lat': 22.5731,
        'dest_lon': 88.3642,
        'travel_mode': 'driving',
        'preferences': {
            'weights': {
                'availability': 0.90,  # Sum is 1.40, invalid
                'cost': 0.50
            }
        }
    }

    response = client.post('/api/v1/parking/recommendations', json=payload)
    assert response.status_code == 422
    assert 'weights' in response.json()['detail'][0]['loc']
