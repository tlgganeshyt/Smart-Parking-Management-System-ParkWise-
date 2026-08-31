import asyncio
import sys
import uuid

if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_auth_and_personalization_flow():
    """Verify registration, login, profile updates, and personalization pipelines."""
    # 1. Register a new user
    uid = uuid.uuid4().hex[:6]
    email = f'auth_test_{uid}@example.com'
    password = 'secretpassword'
    reg_payload = {
        'email': email,
        'password': password,
        'full_name': 'Auth Tester'
    }
    response = client.post('/api/v1/auth/register', json=reg_payload)
    assert response.status_code == 201
    data = response.json()
    assert data['email'] == email
    assert 'id' in data
    assert data['preference']['preferred_parking_type'] == 'garage'

    # 2. Duplicate registration should fail
    response_dup = client.post('/api/v1/auth/register', json=reg_payload)
    assert response_dup.status_code == 400

    # 3. Retrieve access token (OAuth2 flow)
    login_payload = {
        'username': email,
        'password': password
    }
    response_token = client.post('/api/v1/auth/token', data=login_payload)
    assert response_token.status_code == 200
    token_data = response_token.json()
    assert 'access_token' in token_data
    token = token_data['access_token']

    headers = {'Authorization': f'Bearer {token}'}

    # 4. Access protected profile GET /users/me
    response_me = client.get('/api/v1/users/me', headers=headers)
    assert response_me.status_code == 200
    me_data = response_me.json()
    assert me_data['email'] == email

    # 5. Update user preferences
    pref_update_payload = {
        'preferred_parking_type': 'surface',
        'max_price': 5.5,
        'require_ev': True
    }
    response_pref = client.put('/api/v1/users/me/preferences', json=pref_update_payload, headers=headers)
    assert response_pref.status_code == 200
    pref_data = response_pref.json()
    assert pref_data['preferred_parking_type'] == 'surface'
    assert pref_data['max_price'] == 5.5
    assert pref_data['require_ev'] is True

    # 6. Query recommendations with personalized overlay automatically applied
    rec_payload = {
        'origin_lat': 37.7749,
        'origin_lon': -122.4194,
        'dest_lat': 37.8049,
        'dest_lon': -122.2708,
        'travel_mode': 'driving'
    }
    # With headers (eager loaded DB preferences require_ev = True)
    response_rec = client.post('/api/v1/parking/recommendations', json=rec_payload, headers=headers)
    assert response_rec.status_code == 200
    rec_data = response_rec.json()
    assert 'recommendations' in rec_data

    # 7. Favorites collection integration (add & delete)
    if len(rec_data['recommendations']) > 0:
        lot_id = rec_data['recommendations'][0]['lot_id']

        # Add to favorites
        response_add_fav = client.post(f'/api/v1/users/me/favorites/{lot_id}', headers=headers)
        assert response_add_fav.status_code == 200
        fav_list = response_add_fav.json()
        assert any(f['id'] == lot_id for f in fav_list)

        # Get favorites list
        response_get_fav = client.get('/api/v1/users/me/favorites', headers=headers)
        assert response_get_fav.status_code == 200
        assert any(f['id'] == lot_id for f in response_get_fav.json())

        # Remove from favorites
        response_del_fav = client.delete(f"/api/v1/users/me/favorites/{lot_id}", headers=headers)
        assert response_del_fav.status_code == 200
        assert not any(f['id'] == lot_id for f in response_del_fav.json())
