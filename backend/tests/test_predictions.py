from datetime import datetime
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

VALID_PREDICTION_REQUEST = {
    'lot_id': 'lot_101',
    'zone_id': 'zone_downtown_01',
    'parking_info': {
        'parking_type': 'garage',
        'parking_zone': 'downtown_core',
        'city': 'San Francisco',
        'latitude': 37.7932,
        'longitude': -122.3966,
        'capacity': 420,
        'parking_cost': 6.5,
        'covered_parking': True,
        'ev_charging': False,
        'security_rating': 4.5,
        'accessibility': True
    },
    'traffic_info': {
        'traffic_density': 0.5,
        'average_speed': 35.0,
        'road_congestion': 0.4
    },
    'weather_info': {
        'temperature': 18.0,
        'humidity': 65.0,
        'rainfall': 0.0,
        'wind_speed': 12.0,
        'weather_condition': 'clear'
    },
    'event_info': {
        'nearby_event': False,
        'event_type': 'none',
        'expected_crowd': 0,
        'event_distance': 5.0
    },
    'user_context': {
        'eta': 15.0,
        'distance': 4.5,
        'walking_distance': 0.2,
        'preferred_distance': 1.0,
        'preferred_cost': 8.0,
        'vehicle_type': 'sedan',
        'ev_vehicle': False
    },
    'temporal_info': {
        'timestamp': '2026-07-18T13:30:00Z',
        'hour': 13,
        'minute': 30,
        'day': 18,
        'week': 29,
        'month': 7,
        'season': 'summer',
        'weekend': True,
        'holiday': False,
        'peak_hour': False
    }
}


def test_get_model_metadata():
    """Test retrieving active model metadata."""
    response = client.get('/api/v1/predictions/metadata')
    assert response.status_code == 200
    data = response.json()
    assert 'best_model' in data
    assert 'target' in data
    assert data['target'] == 'availability_probability'
    assert 'validation_metrics' in data
    assert 'feature_count' in data
    assert data['feature_count'] == 87


def test_prediction_success():
    """Test generating a single parking lot prediction successfully."""
    response = client.post('/api/v1/predictions', json=VALID_PREDICTION_REQUEST)
    assert response.status_code == 200
    data = response.json()
    assert 'request_id' in data
    assert data['lot_id'] == 'lot_101'
    assert data['zone_id'] == 'zone_downtown_01'
    assert 'parking_probability_score' in data
    assert 0.0 <= data['parking_probability_score'] <= 1.0
    assert 'parking_risk_score' in data
    assert data['parking_risk_score'] in ['low', 'medium', 'high', 'very high', 'critical']
    assert 'prediction_confidence' in data
    assert data['prediction_confidence'] in ['High', 'Medium', 'Low', 'Very Low']
    assert 'confidence_value' in data
    assert 0.0 <= data['confidence_value'] <= 1.0
    assert 'score_basis' in data
    assert 'traffic' in data['score_basis']
    assert 'weather' in data['score_basis']
    assert 'occupancy' in data['score_basis']
    assert 'model_version' in data
    assert 'generated_at' in data


def test_prediction_validation_failure():
    """Test prediction fails when input parameters are invalid."""
    # Test with invalid parking_type
    bad_request = dict(VALID_PREDICTION_REQUEST)
    bad_request['parking_info'] = dict(bad_request['parking_info'])
    bad_request['parking_info']['parking_type'] = 'airplane_hangar'

    response = client.post('/api/v1/predictions', json=bad_request)
    assert response.status_code == 422
    assert 'parking_type' in response.text

    # Test with missing field
    incomplete_request = dict(VALID_PREDICTION_REQUEST)
    incomplete_request.pop('traffic_info')
    response = client.post('/api/v1/predictions', json=incomplete_request)
    assert response.status_code == 422
