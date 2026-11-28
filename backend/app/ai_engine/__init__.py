"""
AI Engine for Smart Parking Management System.
Includes:
- Knowledge-Based Decision Engine
- Intelligent Slot Scoring
- BFS Reachability Verification
- A* Path Planning & Dynamic Route Recalculation
- Complete 8-stage inference pipeline
"""

from app.ai_engine.knowledge_base import DEFAULT_PREFERENCES, VEHICLE_PROFILES
from app.ai_engine.decision_engine import evaluate_slot_compatibility
from app.ai_engine.slot_scoring import calculate_slot_score, rank_parking_slots
from app.ai_engine.bfs_reachability import bfs, verify_reachability_detailed
from app.ai_engine.astar_planner import astar, astar_detailed, default_heuristic
from app.ai_engine.pipeline import run_smart_parking_pipeline

__all__ = [
    'VEHICLE_PROFILES',
    'DEFAULT_PREFERENCES',
    'evaluate_slot_compatibility',
    'calculate_slot_score',
    'rank_parking_slots',
    'bfs',
    'verify_reachability_detailed',
    'astar',
    'astar_detailed',
    'default_heuristic',
    'run_smart_parking_pipeline',
]
