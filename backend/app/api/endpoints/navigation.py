from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai_engine.astar_planner import astar_detailed
from app.database.session import get_db
from app.models.graph import ParkingEdge, ParkingNode

router = APIRouter()


class NavigationRequest(BaseModel):
    facility_id: int = 1
    start_node: str = 'Entrance'
    destination_node: str = 'B-14'
    simulate_blocked_edge: list[str] | None = None  # e.g. ["J1", "J3"]
    simulate_blocked_node: str | None = None        # e.g. "J3"


@router.post('/')
async def calculate_navigation_route(req: NavigationRequest, db: AsyncSession = Depends(get_db)):
    nodes_res = await db.execute(select(ParkingNode).where(ParkingNode.facility_id == req.facility_id))
    nodes = nodes_res.scalars().all()
    node_id_to_code = {n.id: n.node_code for n in nodes}
    node_coords = {n.node_code: (n.x_coordinate, n.y_coordinate) for n in nodes}
    db_blocked_nodes = [n.node_code for n in nodes if n.is_blocked]

    blocked_nodes = list(db_blocked_nodes)
    if req.simulate_blocked_node:
        blocked_nodes.append(req.simulate_blocked_node)

    edges_res = await db.execute(select(ParkingEdge).where(ParkingEdge.facility_id == req.facility_id))
    edges = edges_res.scalars().all()

    graph = {}
    blocked_edges = []
    for e in edges:
        u = node_id_to_code.get(e.from_node_id)
        v = node_id_to_code.get(e.to_node_id)
        if not u or not v:
            continue
        if u not in graph:
            graph[u] = []
        graph[u].append((v, e.distance_cost))
        if not e.is_available:
            blocked_edges.append((u, v))

    if req.simulate_blocked_edge and len(req.simulate_blocked_edge) == 2:
        blocked_edges.append((req.simulate_blocked_edge[0], req.simulate_blocked_edge[1]))

    # Compute optimal/recalculated route using A*
    result = astar_detailed(
        graph=graph,
        start=req.start_node,
        goal=req.destination_node,
        node_coords=node_coords,
        blocked_edges=blocked_edges,
        blocked_nodes=blocked_nodes,
    )

    result['start'] = req.start_node
    result['destination'] = req.destination_node
    result['simulated_obstacle'] = req.simulate_blocked_node or (f'{req.simulate_blocked_edge[0]}-{req.simulate_blocked_edge[1]}' if req.simulate_blocked_edge else None)
    result['is_dynamically_recalculated'] = bool(req.simulate_blocked_edge or req.simulate_blocked_node)
    result['all_nodes'] = [
        {
            'code': n.node_code,
            'type': n.node_type,
            'x': n.x_coordinate,
            'y': n.y_coordinate,
            'is_blocked': n.node_code in blocked_nodes,
        }
        for n in nodes
    ]

    return result
