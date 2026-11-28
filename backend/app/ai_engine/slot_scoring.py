"""
Listing 4.1: Intelligent Parking Slot Scoring
From Capstone Project Report - Smart Parking Management System
"""

def calculate_slot_score(slot: dict, preferences: dict) -> float:
    score = 0.0
    if slot.get("vehicle_compatible", False):
        score += preferences.get("compatibility", 30)
    if slot.get("accessible", False):
        score += preferences.get("accessibility", 20)
    if slot.get("low_congestion", False):
        score += preferences.get("congestion", 20)
    if slot.get("near_destination", False):
        score += preferences.get("proximity", 30)
    return score


def rank_parking_slots(slots: list[dict], preferences: dict) -> list[dict]:
    eligible_slots = [
        slot for slot in slots
        if slot.get("available", True) and slot.get("vehicle_compatible", False)
    ]
    
    # Calculate score and rank descending
    for slot in eligible_slots:
        slot["suitability_score"] = calculate_slot_score(slot, preferences)

    return sorted(
        eligible_slots,
        key=lambda slot: slot["suitability_score"],
        reverse=True
    )
