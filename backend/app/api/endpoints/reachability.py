from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai_engine.bfs_reachability import verify_reachability_detailed
from app.database.session import get_db
from app.models.graph import ParkingEdge, ParkingNode

router = APIRouter()


class BFSRequest(BaseModel):
    facility_id: int = 1
    start_node: str = 'Entrance'
    destination_node: str = 'B-14'
    blocked_nodes: list[str] | None = None
    blocked_edges: list[list[str]] | None = None


@router.post('/')
async def verify_reachability(req: BFSRequest, db: AsyncSession = Depends(get_db)):
    nodes_res = await db.execute(select(ParkingNode).where(ParkingNode.facility_id == req.facility_id))
    nodes = nodes_res.scalars().all()
    node_id_to_code = {n.id: n.node_code for n in nodes}
    db_blocked_nodes = {n.node_code for n in nodes if n.is_blocked}

    active_blocked_nodes = set(req.blocked_nodes or []).union(db_blocked_nodes)

    edges_res = await db.execute(select(ParkingEdge).where(ParkingEdge.facility_id == req.facility_id))
    edges = edges_res.scalars().all()

    req_blocked_edges = set((e[0], e[1]) for e in (req.blocked_edges or []))

    graph = {}
    for e in edges:
        u = node_id_to_code.get(e.from_node_id)
        v = node_id_to_code.get(e.to_node_id)
        if not u or not v:
            continue
        if u in active_blocked_nodes or v in active_blocked_nodes:
            continue
        if not e.is_available or (u, v) in req_blocked_edges or (v, u) in req_blocked_edges:
            continue

        if u not in graph:
            graph[u] = []
        graph[u].append(v)

    result = verify_reachability_detailed(graph, req.start_node, req.destination_node)
    result['nodes'] = [{'id': n.id, 'code': n.node_code, 'type': n.node_type, 'x': n.x_coordinate, 'y': n.y_coordinate, 'is_blocked': n.node_code in active_blocked_nodes} for n in nodes]
    return result
