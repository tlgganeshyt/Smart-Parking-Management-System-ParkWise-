from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai_engine.pipeline import run_smart_parking_pipeline
from app.ai_engine.slot_scoring import rank_parking_slots
from app.database.session import get_db
from app.models.facility import ParkingFacility
from app.models.graph import ParkingEdge, ParkingNode
from app.models.slot import ParkingSlot
from app.models.vehicle import Vehicle

router = APIRouter()


class RecommendationRequest(BaseModel):
    facility_id: int | None = None
    vehicle_id: int | None = None
    vehicle_details: dict | None = None
    preferences: dict | None = None


@router.post('/')
async def get_smart_recommendations(req: RecommendationRequest, db: AsyncSession = Depends(get_db)):
    # 1. Resolve vehicle details
    vehicle = {
        'vehicle_type': 'Car',
        'vehicle_length': 4.49,
        'vehicle_width': 1.79,
        'vehicle_height': 1.54,
        'is_electric': True,
    }
    if req.vehicle_id:
        v_res = await db.execute(select(Vehicle).where(Vehicle.id == req.vehicle_id))
        v_obj = v_res.scalars().first()
        if v_obj:
            vehicle = {
                'vehicle_type': v_obj.vehicle_type,
                'vehicle_length': v_obj.vehicle_length,
                'vehicle_width': v_obj.vehicle_width,
                'vehicle_height': v_obj.vehicle_height,
                'is_electric': v_obj.is_electric,
                'vehicle_nickname': v_obj.vehicle_nickname,
            }
    elif req.vehicle_details:
        vehicle.update(req.vehicle_details)

    # 2. Resolve preferences
    preferences = {
        'compatibility': 30,
        'accessibility': 20,
        'congestion': 20,
        'proximity': 30,
        'ev_charging_required': vehicle.get('is_electric', False),
        'accessible_parking': False,
    }
    if req.preferences:
        preferences.update(req.preferences)

    # 3. Retrieve slots from database
    slot_query = select(ParkingSlot)
    if req.facility_id:
        slot_query = slot_query.where(ParkingSlot.facility_id == req.facility_id)
    slot_res = await db.execute(slot_query)
    slots = slot_res.scalars().all()

    slot_dicts = [
        {
            'id': s.id,
            'facility_id': s.facility_id,
            'slot_code': s.slot_code,
            'slot_type': s.slot_type,
            'slot_length': s.slot_length,
            'slot_width': s.slot_width,
            'is_electric_charging': s.is_electric_charging,
            'is_accessible': s.is_accessible,
            'is_occupied': s.is_occupied,
            'congestion_level': s.congestion_level,
            'distance_to_destination': s.distance_to_destination,
            'status': s.status,
            'available': (not s.is_occupied) and s.status == 'available',
        }
        for s in slots
    ]

    # 4. Retrieve Graph topology
    fac_id = req.facility_id or (slots[0].facility_id if slots else 1)
    nodes_res = await db.execute(select(ParkingNode).where(ParkingNode.facility_id == fac_id))
    nodes = nodes_res.scalars().all()
    node_id_to_code = {n.id: n.node_code for n in nodes}
    node_coords = {n.node_code: (n.x_coordinate, n.y_coordinate) for n in nodes}
    blocked_nodes = [n.node_code for n in nodes if n.is_blocked]

    edges_res = await db.execute(select(ParkingEdge).where(ParkingEdge.facility_id == fac_id))
    edges = edges_res.scalars().all()

    graph_topology = {}
    blocked_edges = []
    for e in edges:
        u = node_id_to_code.get(e.from_node_id)
        v = node_id_to_code.get(e.to_node_id)
        if not u or not v:
            continue
        if u not in graph_topology:
            graph_topology[u] = []
        graph_topology[u].append((v, e.distance_cost))
        if not e.is_available:
            blocked_edges.append((u, v))

    # Execute complete AI Pipeline (Figure 4.1)
    pipeline_result = run_smart_parking_pipeline(
        vehicle=vehicle,
        preferences=preferences,
        candidate_slots=slot_dicts,
        graph_topology=graph_topology,
        node_coordinates=node_coords,
        blocked_edges=blocked_edges,
        blocked_nodes=blocked_nodes,
        entrance_node='Entrance',
    )

    return pipeline_result


@router.get('/simple')
def get_recommendations_simple():
    """
    Exact implementation as in Listing 4.4 of Chapter 4 of the Capstone Project Report.
    """
    slots = [
        {
            'slot_id': 'B-14',
            'available': True,
            'vehicle_compatible': True,
            'accessible': True,
            'low_congestion': True,
            'near_destination': True,
        },
        {
            'slot_id': 'B-12',
            'available': True,
            'vehicle_compatible': True,
            'accessible': False,
            'low_congestion': False,
            'near_destination': True,
        },
        {
            'slot_id': 'C-03',
            'available': True,
            'vehicle_compatible': True,
            'accessible': False,
            'low_congestion': True,
            'near_destination': False,
        },
    ]
    preferences = {
        'compatibility': 30,
        'accessibility': 20,
        'congestion': 20,
        'proximity': 30,
    }
    recommendations = rank_parking_slots(slots, preferences)
    return {'recommendations': recommendations}
