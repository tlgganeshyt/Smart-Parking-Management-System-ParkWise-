"""
Knowledge-Based Decision Engine
Evaluates vehicle parameters, user preferences, and slot attributes to determine suitability.
Classifies slots into:
- Suitable
- Partially Suitable
- Not Suitable
"""

from app.ai_engine.knowledge_base import VEHICLE_PROFILES


def evaluate_slot_compatibility(slot: dict, vehicle: dict, preferences: dict) -> dict:
    """
    Evaluates physical and operational compatibility between a vehicle and a parking slot.
    """
    v_type = vehicle.get("vehicle_type", "Car")
    v_len = float(vehicle.get("vehicle_length", 4.5))
    v_width = float(vehicle.get("vehicle_width", 1.8))
    v_electric = bool(vehicle.get("is_electric", False))
    requires_ev = preferences.get("ev_charging_required", v_electric)
    requires_accessible = preferences.get("accessible_parking", False)

    s_len = float(slot.get("slot_length", 4.8))
    s_width = float(slot.get("slot_width", 2.4))
    s_has_ev = bool(slot.get("is_electric_charging", False) or "EV" in slot.get("slot_type", ""))
    s_has_access = bool(slot.get("is_accessible", False) or "Accessible" in slot.get("slot_type", ""))

    reasons = []

    # 1. Dimension Check (Safety clearance: slot length and width must accommodate vehicle)
    dim_compatible = (s_len >= v_len) and (s_width >= v_width)
    if not dim_compatible:
        reasons.append(f"Insufficient slot dimensions ({s_len}x{s_width}m < vehicle {v_len}x{v_width}m)")

    # 2. EV Requirement Check
    ev_compatible = True
    if requires_ev and not s_has_ev:
        ev_compatible = False
        reasons.append("Missing required EV charging port")

    # 3. Accessibility Check
    access_compatible = True
    if requires_accessible and not s_has_access:
        access_compatible = False
        reasons.append("Missing required accessibility provisions")

    # Determine Decision State
    is_fully_compatible = dim_compatible and ev_compatible and access_compatible

    if is_fully_compatible:
        decision_state = "Suitable"
    elif dim_compatible and (not ev_compatible or not access_compatible):
        decision_state = "Partially Suitable"
    else:
        decision_state = "Not Suitable"

    return {
        "vehicle_compatible": is_fully_compatible,
        "dimension_compatible": dim_compatible,
        "ev_compatible": ev_compatible,
        "access_compatible": access_compatible,
        "decision_state": decision_state,
        "reasons": reasons,
    }
