"""
Listing 4.3: A* Path Planning Algorithm and Dynamic Route Recalculation
From Capstone Project Report - Smart Parking Management System
Evaluation: f(n) = g(n) + h(n)
"""

import heapq
import math


def default_heuristic(node: str, goal: str, coords: dict | None = None) -> float:
    """Calculates Euclidean or Manhattan heuristic distance between two nodes."""
    if not coords or node not in coords or goal not in coords:
        return 0.0
    x1, y1 = coords[node]
    x2, y2 = coords[goal]
    return math.sqrt((x1 - x2) ** 2 + (y1 - y2) ** 2)


def astar(graph: dict, start: str, goal: str, heuristic):
    """
    Standard A* algorithm as specified in Listing 4.3 of the Capstone Report.
    """
    queue = [(0, start)]
    costs = {start: 0}
    previous = {}

    while queue:
        _, current = heapq.heappop(queue)
        if current == goal:
            path = [current]
            while current in previous:
                current = previous[current]
                path.append(current)
            return path[::-1]

        for neighbor, distance in graph.get(current, []):
            new_cost = costs[current] + distance
            if new_cost < costs.get(neighbor, float("inf")):
                costs[neighbor] = new_cost
                previous[neighbor] = current
                priority = new_cost + heuristic(neighbor, goal)
                heapq.heappush(queue, (priority, neighbor))
    return None


def astar_detailed(
    graph: dict,
    start: str,
    goal: str,
    heuristic=None,
    node_coords: dict | None = None,
    blocked_edges: list | None = None,
    blocked_nodes: list | None = None,
) -> dict:
    """
    Computes optimal path with f(n) = g(n) + h(n) breakdown and support for dynamic obstacles.
    Matches Figure 4.9 & 4.2.6: Dynamic Route Recalculation.
    """
    blocked_edges = blocked_edges or []
    blocked_nodes = set(blocked_nodes or [])

    if heuristic is None:
        heuristic = lambda n, g: default_heuristic(n, g, node_coords)

    # Filter out blocked nodes & edges dynamically
    active_graph = {}
    for node, edges in graph.items():
        if node in blocked_nodes:
            continue
        active_edges = []
        for neighbor, dist in edges:
            if neighbor in blocked_nodes:
                continue
            if (node, neighbor) in blocked_edges or (neighbor, node) in blocked_edges:
                continue
            active_edges.append((neighbor, dist))
        active_graph[node] = active_edges

    path = astar(active_graph, start, goal, heuristic)

    if not path:
        return {
            "path_found": False,
            "route": [],
            "path_cost_g": 0.0,
            "heuristic_h": 0.0,
            "total_f": 0.0,
            "status": "Blocked / No Path Found",
            "algorithm": "A* Search",
            "evaluation_formula": "f(n) = g(n) + h(n)",
        }

    # Calculate actual path costs
    total_g = 0.0
    for i in range(len(path) - 1):
        u, v = path[i], path[i + 1]
        for neighbor, dist in active_graph.get(u, []):
            if neighbor == v:
                total_g += dist
                break

    h_val = heuristic(path[0], goal) if len(path) > 0 else 0.0

    return {
        "path_found": True,
        "route": path,
        "path_cost_g": round(total_g, 2),
        "heuristic_h": round(h_val, 2),
        "total_f": round(total_g + h_val, 2),
        "status": "Available",
        "algorithm": "A* Search",
        "evaluation_formula": "f(n) = g(n) + h(n)",
        "waypoints_count": len(path),
    }
