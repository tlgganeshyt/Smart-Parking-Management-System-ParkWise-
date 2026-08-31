import asyncio
import sys

if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_digital_twin_endpoints():
    """Verify that the digital twin statistics and hierarchy endpoints return valid responses."""
    
    # Test Stats endpoint
    stats_response = client.get('/api/v1/parking/digital-twin/stats')
    assert stats_response.status_code == 200
    stats_data = stats_response.json()
    
    assert "total_states" in stats_data
    assert "total_cities" in stats_data
    assert "total_facilities" in stats_data
    assert "total_slots" in stats_data
    assert "occupied_slots" in stats_data
    assert "available_slots" in stats_data
    assert "average_occupancy" in stats_data
    assert "todays_predictions" in stats_data
    assert "todays_recommendations" in stats_data
    assert "system_health" in stats_data
    
    # Test Hierarchy endpoint
    hierarchy_response = client.get('/api/v1/parking/digital-twin/hierarchy')
    assert hierarchy_response.status_code == 200
    hierarchy_data = hierarchy_response.json()
    
    # Check hierarchy nesting structure (State -> City -> Zone -> Lots)
    assert isinstance(hierarchy_data, dict)
    if len(hierarchy_data) > 0:
        first_state = list(hierarchy_data.keys())[0]
        assert isinstance(hierarchy_data[first_state], dict)
        
        cities_obj = hierarchy_data[first_state]
        if len(cities_obj) > 0:
            first_city = list(cities_obj.keys())[0]
            assert isinstance(cities_obj[first_city], dict)
            
            zones_obj = cities_obj[first_city]
            if len(zones_obj) > 0:
                first_zone = list(zones_obj.keys())[0]
                assert isinstance(zones_obj[first_zone], list)
                
                lots_list = zones_obj[first_zone]
                if len(lots_list) > 0:
                    first_lot = lots_list[0]
                    assert "id" in first_lot
                    assert "name" in first_lot
                    assert "latitude" in first_lot
                    assert "longitude" in first_lot
                    assert "price_per_hour" in first_lot
