"""
Listing 4.2: BFS Reachability Verification
From Capstone Project Report - Smart Parking Management System
"""

from collections import deque


def bfs(graph: dict, start: str, destination: str):
    queue = deque([[start]])
    visited = {start}
    while queue:
        path = queue.popleft()
        node = path[-1]
        if node == destination:
            return path
        for neighbor in graph.get(node, []):
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(path + [neighbor])
    return None


def verify_reachability_detailed(graph: dict, start: str, destination: str) -> dict:
    """
    Performs BFS with telemetry for UI visualization (queue state, visited nodes).
    Matches Figure 4.8: BFS Reachability Verification.
    """
    queue = deque([[start]])
    visited = [start]
    explored_history = []

    while queue:
        path = queue.popleft()
        current = path[-1]
        queue_snapshot = [" -> ".join(p) for p in list(queue)]
        explored_history.append({
            "current": current,
            "path": path,
            "queue_state": queue_snapshot,
            "visited_count": len(visited)
        })

        if current == destination:
            return {
                "reachable": True,
                "start": start,
                "destination": destination,
                "path": path,
                "visited_nodes": visited,
                "visited_count": len(visited),
                "steps": explored_history,
                "status": "Reachable"
            }

        for neighbor in graph.get(current, []):
            if neighbor not in visited:
                visited.append(neighbor)
                queue.append(path + [neighbor])

    return {
        "reachable": False,
        "start": start,
        "destination": destination,
        "path": None,
        "visited_nodes": visited,
        "visited_count": len(visited),
        "steps": explored_history,
        "status": "Unreachable"
    }
