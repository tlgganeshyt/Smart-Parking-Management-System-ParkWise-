import asyncio
import sys

if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

TEST_ZONE_ID = 'test_zone_99'
TEST_LOT_ID = 'test_lot_99'
TEST_SLOT_ID = 'test_slot_99'


def test_parking_lifecycle_and_allocation():
    """Test full integration lifecycle: Zones, Lots, Slots, and Allocation Transactions."""

    # Pre-test cleanup to ensure idempotency
    client.delete(f'/api/v1/parking/slots/{TEST_SLOT_ID}')
    client.delete(f'/api/v1/parking/lots/{TEST_LOT_ID}')
    client.delete(f'/api/v1/parking/zones/{TEST_ZONE_ID}')

    # 1. Create Zone
    zone_payload = {
        'id': TEST_ZONE_ID,
        'name': 'Test Zone Name',
        'city': 'Test City',
        'region': 'IN',
        'geofence': None,
        'priority_level': 2,
        'average_price': 5.0,
        'notes': 'Testing zones CRUD'
    }
    response = client.post('/api/v1/parking/zones', json=zone_payload)
    assert response.status_code == 201
    data = response.json()
    assert data['id'] == TEST_ZONE_ID
    assert data['name'] == 'Test Zone Name'

    # 2. Get Zone
    response = client.get(f'/api/v1/parking/zones/{TEST_ZONE_ID}')
    assert response.status_code == 200
    assert response.json()['name'] == 'Test Zone Name'

    # 3. Create Lot under newly created Zone
    lot_payload = {
        'id': TEST_LOT_ID,
        'name': 'Test Lot Name',
        'address': '123 Test St',
        'latitude': 19.0760,
        'longitude': 72.8777,
        'capacity': 10,
        'parking_zone_id': TEST_ZONE_ID,
        'parking_type': 'surface',
        'price_per_hour': 4.0
    }
    response = client.post('/api/v1/parking/lots', json=lot_payload)
    assert response.status_code == 201
    assert response.json()['id'] == TEST_LOT_ID

    # 4. Create Slot under Lot
    slot_payload = {
        'id': TEST_SLOT_ID,
        'lot_id': TEST_LOT_ID,
        'slot_code': 'X-1',
        'slot_type': 'regular',
        'is_occupied': False,
        'is_reserved': False,
        'is_ev_enabled': False,
        'is_accessible': False
    }
    response = client.post('/api/v1/parking/slots', json=slot_payload)
    assert response.status_code == 201
    assert response.json()['id'] == TEST_SLOT_ID
    assert response.json()['is_occupied'] is False

    # 5. Allocate Slot
    allocation_payload = {
        'slot_id': TEST_SLOT_ID,
        'user_id': 'test_user_1',
        'license_plate': 'XYZ-999'
    }
    response = client.post('/api/v1/parking/allocations', json=allocation_payload)
    assert response.status_code == 201
    alloc_data = response.json()
    assert alloc_data['slot_id'] == TEST_SLOT_ID
    assert alloc_data['status'] == 'active'
    alloc_id = alloc_data['id']

    # 6. Verify Slot is now Occupied
    response = client.get(f'/api/v1/parking/slots/{TEST_SLOT_ID}')
    assert response.status_code == 200
    assert response.json()['is_occupied'] is True

    # 7. Try to double-allocate the slot (expect 409 Conflict)
    response = client.post('/api/v1/parking/allocations', json=allocation_payload)
    assert response.status_code == 409
    assert 'occupied or reserved' in response.json()['detail']

    # 8. Release Slot Allocation
    response = client.post(f'/api/v1/parking/allocations/{alloc_id}/release')
    assert response.status_code == 200
    assert response.json()['status'] == 'completed'
    assert response.json()['released_at'] is not None

    # 9. Verify Slot is now Vacant again
    response = client.get(f'/api/v1/parking/slots/{TEST_SLOT_ID}')
    assert response.status_code == 200
    assert response.json()['is_occupied'] is False

    # 10. Clean up test records (Cascade Soft Delete)
    response = client.delete(f'/api/v1/parking/slots/{TEST_SLOT_ID}')
    assert response.status_code == 200
    assert response.json()['is_active'] is False

    response = client.delete(f'/api/v1/parking/lots/{TEST_LOT_ID}')
    assert response.status_code == 200
    assert response.json()['is_active'] is False

    response = client.delete(f'/api/v1/parking/zones/{TEST_ZONE_ID}')
    assert response.status_code == 200
    assert response.json()['is_active'] is False
