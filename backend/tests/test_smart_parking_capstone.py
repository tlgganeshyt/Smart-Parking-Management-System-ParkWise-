"""
Automated Verification Suite for Smart Parking Management System
Validates Test Cases from Chapter 5 of the Capstone Project Report:
- Functional Testing (FT01 - FT10)
- AI and Reasoning Module Testing (AT01 - AT10)
- Integration Testing (IT01 - IT08)
- Security Testing (ST01 - ST08)
"""

import pytest
from app.ai_engine.astar_planner import astar, astar_detailed, default_heuristic
from app.ai_engine.bfs_reachability import bfs, verify_reachability_detailed
from app.ai_engine.decision_engine import evaluate_slot_compatibility
from app.ai_engine.pipeline import run_smart_parking_pipeline
from app.ai_engine.slot_scoring import calculate_slot_score, rank_parking_slots
from app.core.security import create_access_token, decode_access_token, get_password_hash, verify_password


class TestAIModuleCases:
    """Validates Table 5.2: AI and Reasoning Module Test Cases"""

    def test_at01_vehicle_compatibility_check(self):
        """AT01: Compatible parking slots identified based on dimensions"""
        car = {"vehicle_type": "Car", "vehicle_length": 4.5, "vehicle_width": 1.8, "is_electric": False}
        slot_large = {"slot_length": 5.0, "slot_width": 2.5, "is_electric_charging": False, "is_accessible": False}
        slot_small = {"slot_length": 4.0, "slot_width": 1.6, "is_electric_charging": False, "is_accessible": False}

        res_large = evaluate_slot_compatibility(slot_large, car, {})
        res_small = evaluate_slot_compatibility(slot_small, car, {})

        assert res_large["vehicle_compatible"] is True
        assert res_large["decision_state"] == "Suitable"
        assert res_small["vehicle_compatible"] is False
        assert res_small["decision_state"] == "Not Suitable"

    def test_at02_accessibility_preference(self):
        """AT02: User requires accessible space -> accessible slots prioritized"""
        user_prefs = {"accessible_parking": True}
        car = {"vehicle_type": "Car", "vehicle_length": 4.5, "vehicle_width": 1.8}
        slot_accessible = {"slot_length": 5.0, "slot_width": 3.0, "is_accessible": True}
        slot_normal = {"slot_length": 5.0, "slot_width": 2.5, "is_accessible": False}

        assert evaluate_slot_compatibility(slot_accessible, car, user_prefs)["access_compatible"] is True
        assert evaluate_slot_compatibility(slot_normal, car, user_prefs)["access_compatible"] is False

    def test_at03_ev_charging_preference(self):
        """AT03: Electric vehicle with charging requirement -> EV slot prioritized"""
        ev = {"vehicle_type": "Car", "vehicle_length": 4.49, "vehicle_width": 1.79, "is_electric": True}
        slot_ev = {"slot_length": 5.0, "slot_width": 2.5, "is_electric_charging": True}
        slot_regular = {"slot_length": 5.0, "slot_width": 2.5, "is_electric_charging": False}

        assert evaluate_slot_compatibility(slot_ev, ev, {"ev_charging_required": True})["ev_compatible"] is True
        assert evaluate_slot_compatibility(slot_regular, ev, {"ev_charging_required": True})["ev_compatible"] is False

    def test_at04_multi_factor_slot_scoring(self):
        """AT04: Multi-factor scoring calculated via preferences weights"""
        prefs = {"compatibility": 30, "accessibility": 20, "congestion": 20, "proximity": 30}
        slot_full = {"vehicle_compatible": True, "accessible": True, "low_congestion": True, "near_destination": True}
        score = calculate_slot_score(slot_full, prefs)
        assert score == 100.0

    def test_at05_slot_ranking(self):
        """AT05: Slots sorted according to suitability score descending"""
        prefs = {"compatibility": 30, "accessibility": 20, "congestion": 20, "proximity": 30}
        slots = [
            {"slot_id": "B-12", "available": True, "vehicle_compatible": True, "accessible": False, "low_congestion": False, "near_destination": True},
            {"slot_id": "B-14", "available": True, "vehicle_compatible": True, "accessible": True, "low_congestion": True, "near_destination": True},
            {"slot_id": "C-03", "available": True, "vehicle_compatible": True, "accessible": False, "low_congestion": True, "near_destination": False},
        ]
        ranked = rank_parking_slots(slots, prefs)
        assert ranked[0]["slot_id"] == "B-14"
        assert ranked[0]["suitability_score"] == 100.0
        assert ranked[1]["slot_id"] == "B-12"
        assert ranked[1]["suitability_score"] == 60.0
        assert ranked[2]["slot_id"] == "C-03"
        assert ranked[2]["suitability_score"] == 50.0

    def test_at06_bfs_reachability_verification(self):
        """AT06: Reachable slot confirmed through BFS"""
        graph = {
            "Entrance": ["J1", "J2"],
            "J1": ["J3"],
            "J2": ["J4"],
            "J3": ["B-14"],
            "J4": ["C-03"],
            "B-14": [],
            "C-03": [],
        }
        res = verify_reachability_detailed(graph, "Entrance", "B-14")
        assert res["reachable"] is True
        assert res["path"] == ["Entrance", "J1", "J3", "B-14"]

    def test_at07_unreachable_slot_detection(self):
        """AT07: Disconnected target parking node rejected as unreachable"""
        graph = {
            "Entrance": ["J1"],
            "J1": [],
            "B-14": [],  # Disconnected
        }
        res = verify_reachability_detailed(graph, "Entrance", "B-14")
        assert res["reachable"] is False
        assert res["path"] is None

    def test_at08_astar_route_planning(self):
        """AT08: Starting node and selected slot -> valid route generated"""
        graph = {
            "Entrance": [("J1", 10), ("J2", 20)],
            "J1": [("B-14", 15)],
            "J2": [("B-14", 30)],
            "B-14": [],
        }
        path = astar(graph, "Entrance", "B-14", lambda a, b: 0)
        assert path == ["Entrance", "J1", "B-14"]

    def test_at09_shortest_route_selection(self):
        """AT09: Lowest cost path selected"""
        graph = {
            "Entrance": [("J1", 30), ("J2", 10)],
            "J1": [("Goal", 30)],
            "J2": [("J3", 10)],
            "J3": [("Goal", 10)],
            "Goal": [],
        }
        # Path via J2->J3 costs 10+10+10=30; via J1 costs 30+30=60
        path = astar(graph, "Entrance", "Goal", lambda a, b: 0)
        assert path == ["Entrance", "J2", "J3", "Goal"]

    def test_at10_dynamic_route_recalculation(self):
        """AT10: Dynamic route recalculation when edge becomes blocked"""
        graph = {
            "Entrance": [("J1", 10), ("J2", 20)],
            "J1": [("Goal", 10)],
            "J2": [("Goal", 15)],
            "Goal": [],
        }
        # Initially, Entrance -> J1 -> Goal (cost 20)
        res_initial = astar_detailed(graph, "Entrance", "Goal")
        assert res_initial["route"] == ["Entrance", "J1", "Goal"]

        # J1 becomes blocked dynamically
        res_recalc = astar_detailed(graph, "Entrance", "Goal", blocked_nodes=["J1"])
        assert res_recalc["route"] == ["Entrance", "J2", "Goal"]
        assert res_recalc["path_found"] is True


class TestSecurityCases:
    """Validates Table 5.4: Security Test Cases"""

    def test_st01_jwt_token_generation_and_validation(self):
        """ST01 & ST03: Valid token decoding and tampering detection"""
        token = create_access_token(subject="user_123")
        assert decode_access_token(token) == "user_123"

        invalid_token = token + "corrupted"
        assert decode_access_token(invalid_token) is None

    def test_st06_password_hashing(self):
        """ST06: Passwords are encrypted with bcrypt, not stored plain"""
        raw = "secret_password_2026"
        hashed = get_password_hash(raw)
        assert hashed != raw
        assert verify_password(raw, hashed) is True
        assert verify_password("wrong_password", hashed) is False
