"""
AI Inference Engine & Decision Pipeline Architecture
Implements the 8-stage pipeline from Figure 4.1 of the Capstone Project Report:
1. User Input Collection (Vehicle Details, Parking Requirements, Preferences)
2. Preprocessing & Feature Extraction (Validate Data, Prepare for Decision Engine)
3. Knowledge-Based Decision Engine (Evaluate Requirements & Filter Eligible Slots)
4. Intelligent Slot Scoring (Rank Slots Based on Multiple Factors)
5. BFS Reachability Check (Verify Path to Recommended Slot)
6. A* Path Planning (Find Optimal Route to Slot)
7. Final Recommendation & Navigation (Display Slot, Route & Book Parking)
8. Update Database & Logs (Store Booking, History & Analytics)
"""

from app.ai_engine.astar_planner import astar_detailed
from app.ai_engine.bfs_reachability import verify_reachability_detailed
from app.ai_engine.decision_engine import evaluate_slot_compatibility
from app.ai_engine.slot_scoring import rank_parking_slots


def run_smart_parking_pipeline(
    vehicle: dict,
    preferences: dict,
    candidate_slots: list[dict],
    graph_topology: dict,
    node_coordinates: dict | None = None,
    blocked_edges: list | None = None,
    blocked_nodes: list | None = None,
    entrance_node: str = "Entrance",
) -> dict:
    """
    Executes the complete end-to-end intelligent recommendation and navigation pipeline.
    """
    # Stage 1 & 2: Preprocessing and feature verification
    norm_prefs = {
        "compatibility": float(preferences.get("compatibility", 30)),
        "accessibility": float(preferences.get("accessibility", 20)),
        "congestion": float(preferences.get("congestion", 20)),
        "proximity": float(preferences.get("proximity", 30)),
        "ev_charging_required": bool(preferences.get("ev_charging_required", False)),
        "accessible_parking": bool(preferences.get("accessible_parking", False)),
    }

    # Stage 3: Knowledge-Based Decision Engine evaluation
    processed_slots = []
    for s in candidate_slots:
        compat_result = evaluate_slot_compatibility(s, vehicle, norm_prefs)
        slot_copy = dict(s)
        slot_copy.update({
            "vehicle_compatible": compat_result["vehicle_compatible"],
            "decision_state": compat_result["decision_state"],
            "compatibility_reasons": compat_result["reasons"],
            "accessible": bool(s.get("is_accessible", False)),
            "low_congestion": s.get("congestion_level", "low") == "low",
            "near_destination": float(s.get("distance_to_destination", 50)) <= 60.0,
            "available": s.get("status", "available") == "available" and not s.get("is_occupied", False),
        })
        processed_slots.append(slot_copy)

    # Stage 4: Intelligent Slot Scoring
    ranked_candidates = rank_parking_slots(processed_slots, norm_prefs)

    # Prepare simple graph for BFS (dict of node: [neighbor, ...])
    bfs_graph = {}
    for node, edges in graph_topology.items():
        if blocked_nodes and node in blocked_nodes:
            continue
        valid_neighbors = []
        for neighbor, dist in edges:
            if blocked_nodes and neighbor in blocked_nodes:
                continue
            if blocked_edges and ((node, neighbor) in blocked_edges or (neighbor, node) in blocked_edges):
                continue
            valid_neighbors.append(neighbor)
        bfs_graph[node] = valid_neighbors

    # Stage 5 & 6: For top recommended slots, verify BFS Reachability & Compute A* Path
    enriched_recommendations = []
    for idx, slot in enumerate(ranked_candidates):
        target_node = slot.get("slot_code", f"Slot-{slot.get('id')}")

        # BFS Reachability check
        bfs_result = verify_reachability_detailed(bfs_graph, entrance_node, target_node)

        # A* Path Planning
        astar_result = astar_detailed(
            graph=graph_topology,
            start=entrance_node,
            goal=target_node,
            node_coords=node_coordinates,
            blocked_edges=blocked_edges,
            blocked_nodes=blocked_nodes,
        )

        badge = "Best match" if idx == 0 else f"Alternative {idx}"
        enriched_recommendations.append({
            **slot,
            "match_rank": idx + 1,
            "recommendation_badge": badge,
            "bfs_reachability": bfs_result,
            "astar_navigation": astar_result,
            "is_reachable": bfs_result["reachable"],
        })

    return {
        "total_evaluated": len(candidate_slots),
        "eligible_count": len(ranked_candidates),
        "top_recommendations": enriched_recommendations,
        "best_match": enriched_recommendations[0] if enriched_recommendations else None,
        "preferences_used": norm_prefs,
    }
