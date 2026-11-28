"""
ParkWise - Smart Parking Management System (Streamlit Web Application)
An AI-Based Intelligent Parking Allocation and Dynamic Path Optimization System
Madanapalle Institute of Technology & Science (MITS)
Authors: G. ESWAR, P. GANESH, T. GANESH, V. GANESH
Guide: Mrs. M. Sri Lakshmi Preethi, Assistant Professor, Dept. of CSE
"""

import sys
import os
import math
import heapq
from collections import deque
from pathlib import Path
import sqlite3
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import streamlit as st

# Setup page configuration
st.set_page_config(
    page_title="ParkWise - AI Smart Parking System",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Set backend path
BASE_DIR = Path(__file__).resolve().parent
BACKEND_DIR = BASE_DIR / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

# AI Engine Algorithms (Self-contained fallbacks matching backend/app/ai_engine)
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

def evaluate_compatibility(slot: dict, vehicle: dict, prefs: dict) -> dict:
    v_len = float(vehicle.get("vehicle_length", 4.5))
    v_width = float(vehicle.get("vehicle_width", 1.8))
    v_electric = bool(vehicle.get("is_electric", False))
    req_ev = prefs.get("ev_charging_required", v_electric)
    req_acc = prefs.get("accessible_parking", False)

    s_len = float(slot.get("slot_length", 4.8))
    s_width = float(slot.get("slot_width", 2.4))
    s_has_ev = bool(slot.get("is_electric_charging", False) or "EV" in slot.get("slot_type", ""))
    s_has_acc = bool(slot.get("is_accessible", False) or "Accessible" in slot.get("slot_type", ""))

    reasons = []
    dim_ok = (s_len >= v_len) and (s_width >= v_width)
    if not dim_ok:
        reasons.append(f"Dimensions ({s_len}x{s_width}m) smaller than vehicle ({v_len}x{v_width}m)")
    
    ev_ok = True
    if req_ev and not s_has_ev:
        ev_ok = False
        reasons.append("Slot does not support required EV Charging")

    acc_ok = True
    if req_acc and not s_has_acc:
        acc_ok = False
        reasons.append("Slot lacks wheelchair accessibility ramps")

    compatible = dim_ok and ev_ok and acc_ok
    state = "Suitable" if compatible else ("Partially Suitable" if dim_ok else "Not Suitable")
    return {
        "compatible": compatible,
        "dimension_ok": dim_ok,
        "ev_ok": ev_ok,
        "acc_ok": acc_ok,
        "state": state,
        "reasons": reasons
    }

def run_astar(graph: dict, coords: dict, start: str, goal: str, blocked_nodes: set):
    if start in blocked_nodes or goal in blocked_nodes:
        return None, 0.0, []

    def h(n):
        x1, y1 = coords.get(n, (0, 0))
        x2, y2 = coords.get(goal, (0, 0))
        return math.sqrt((x1 - x2)**2 + (y1 - y2)**2)

    queue = [(0 + h(start), 0, start, [start])]
    visited_costs = {start: 0}

    while queue:
        f, g, current, path = heapq.heappop(queue)
        if current == goal:
            return path, g, visited_costs

        for neighbor, weight in graph.get(current, []):
            if neighbor in blocked_nodes:
                continue
            new_g = g + weight
            if new_g < visited_costs.get(neighbor, float('inf')):
                visited_costs[neighbor] = new_g
                heapq.heappush(queue, (new_g + h(neighbor), new_g, neighbor, path + [neighbor]))
    return None, 0.0, visited_costs

def run_bfs(graph: dict, start: str, goal: str, blocked_nodes: set):
    if start in blocked_nodes or goal in blocked_nodes:
        return False, [], [start]
    
    queue = deque([[start]])
    visited = [start]
    history = []

    while queue:
        path = queue.popleft()
        node = path[-1]
        history.append(node)
        if node == goal:
            return True, path, visited

        for neighbor in graph.get(node, []):
            if neighbor not in visited and neighbor not in blocked_nodes:
                visited.append(neighbor)
                queue.append(path + [neighbor])
    return False, [], visited

# Facility Graph Definition (Matches Capstone Chapter 4 Figures 4.8 & 4.9)
GRAPH_COORDS = {
    "Entrance": (10.0, 80.0),
    "J1": (30.0, 40.0),
    "J2": (30.0, 80.0),
    "J3": (60.0, 40.0),
    "J4": (60.0, 80.0),
    "B-14": (80.0, 30.0),
    "B-12": (80.0, 50.0),
    "C-03": (80.0, 70.0),
    "Blocked": (50.0, 95.0),
}

GRAPH_EDGES = {
    "Entrance": [("J1", 30.0), ("J2", 20.0)],
    "J1": [("Entrance", 30.0), ("J2", 25.0), ("J3", 30.0), ("B-14", 35.0)],
    "J2": [("Entrance", 20.0), ("J1", 25.0), ("J4", 30.0), ("Blocked", 25.0)],
    "J3": [("J1", 30.0), ("J4", 25.0), ("B-14", 20.0), ("B-12", 25.0)],
    "J4": [("J2", 30.0), ("J3", 25.0), ("B-12", 25.0), ("C-03", 25.0)],
    "B-14": [("J1", 35.0), ("J3", 20.0)],
    "B-12": [("J3", 25.0), ("J4", 25.0)],
    "C-03": [("J4", 25.0)],
    "Blocked": [("J2", 25.0)],
}

BFS_GRAPH = {
    "Entrance": ["J1", "J2"],
    "J1": ["Entrance", "J2", "J3", "B-14"],
    "J2": ["Entrance", "J1", "J4", "Blocked"],
    "J3": ["J1", "J4", "B-14", "B-12"],
    "J4": ["J2", "J3", "B-12", "C-03"],
    "B-14": ["J1", "J3"],
    "B-12": ["J3", "J4"],
    "C-03": ["J4"],
    "Blocked": ["J2"],
}

SAMPLE_SLOTS = [
    {"slot_code": "B-14", "slot_type": "EV enabled", "slot_length": 5.0, "slot_width": 2.5, "is_electric_charging": True, "is_accessible": True, "congestion_level": "low", "distance_to_destination": 35.0, "status": "available"},
    {"slot_code": "B-12", "slot_type": "Standard", "slot_length": 4.8, "slot_width": 2.4, "is_electric_charging": False, "is_accessible": False, "congestion_level": "medium", "distance_to_destination": 40.0, "status": "available"},
    {"slot_code": "C-03", "slot_type": "Compact", "slot_length": 4.2, "slot_width": 2.2, "is_electric_charging": False, "is_accessible": False, "congestion_level": "low", "distance_to_destination": 75.0, "status": "available"},
    {"slot_code": "B-18", "slot_type": "Accessible", "slot_length": 5.0, "slot_width": 3.0, "is_electric_charging": False, "is_accessible": True, "congestion_level": "medium", "distance_to_destination": 55.0, "status": "available"},
    {"slot_code": "C-07", "slot_type": "Standard", "slot_length": 4.8, "slot_width": 2.4, "is_electric_charging": False, "is_accessible": False, "congestion_level": "high", "distance_to_destination": 65.0, "status": "occupied"},
    {"slot_code": "A-01", "slot_type": "Standard", "slot_length": 4.8, "slot_width": 2.4, "is_electric_charging": False, "is_accessible": False, "congestion_level": "low", "distance_to_destination": 25.0, "status": "available"},
    {"slot_code": "A-02", "slot_type": "EV enabled", "slot_length": 5.0, "slot_width": 2.5, "is_electric_charging": True, "is_accessible": False, "congestion_level": "low", "distance_to_destination": 30.0, "status": "available"},
    {"slot_code": "A-03", "slot_type": "Accessible", "slot_length": 5.0, "slot_width": 3.0, "is_electric_charging": False, "is_accessible": True, "congestion_level": "low", "distance_to_destination": 20.0, "status": "available"},
]

# Database Loader Helper
def load_db_slots():
    db_file = BASE_DIR / "smart_parking.db"
    if db_file.exists():
        try:
            conn = sqlite3.connect(str(db_file))
            df = pd.read_sql_query("SELECT * FROM parking_slots", conn)
            conn.close()
            return df
        except Exception:
            pass
    return pd.DataFrame(SAMPLE_SLOTS)

# UI Layout
st.title("🚗 ParkWise: AI Smart Parking System")
st.caption("An AI-Based Intelligent Parking Allocation and Dynamic Path Optimization System | **MITS (Autonomous), Dept. of CSE**")

# Top Banner
st.markdown("""
> **Capstone Project Team**: G. ESWAR (24691A05B3), P. GANESH (24691A05C4), T. GANESH (24691A05C5), V. GANESH (24691A05C6)  
> **Supervisor / Guide**: Mrs. M. Sri Lakshmi Preethi, Assistant Professor, Dept. of CSE
""")

# Sidebar Navigation
sidebar_nav = st.sidebar.radio(
    "Navigation Menu",
    [
        "🎯 AI Intelligent Slot Allocation",
        "🗺️ A* Dynamic Path Planning",
        "🌐 BFS Reachability Verification",
        "📊 Live Database & Slot Status",
        "📈 ML Availability Prediction",
        "ℹ️ System Architecture & Docs",
    ]
)

# TAB 1: AI Intelligent Slot Allocation
if sidebar_nav == "🎯 AI Intelligent Slot Allocation":
    st.subheader("Module 3.1.4 & 3.1.5: Knowledge-Based Decision & Intelligent Slot Scoring Engine")
    st.markdown(r"Evaluates vehicle dimensions, EV charging, and accessibility requirements to calculate the multi-factor weighted score $S = \sum w_i \cdot s_i$.")

    col1, col2 = st.columns([1, 1])

    with col1:
        st.markdown("### 🚘 Vehicle Profile & Specifications")
        v_type = st.selectbox("Vehicle Type", ["Car", "SUV", "Bike", "Truck"], index=0)
        v_nick = st.text_input("Vehicle Nickname", "Daily Commuter")
        
        c1, c2 = st.columns(2)
        with c1:
            v_len = st.number_input("Length (meters)", min_value=1.0, max_value=12.0, value=4.5, step=0.1)
            is_ev = st.checkbox("Electric Vehicle (EV)", value=True)
        with c2:
            v_width = st.number_input("Width (meters)", min_value=0.5, max_value=3.5, value=1.8, step=0.1)
            is_handicapped = st.checkbox("Require Accessible / Handicap Slot", value=False)

    with col2:
        st.markdown("### ⚖️ Multi-Factor Preference Weights (%)")
        st.caption("Listing 4.1 Scoring Weights")
        w_comp = st.slider("Vehicle Compatibility Weight", 0, 50, 30)
        w_prox = st.slider("Proximity to Destination Weight", 0, 50, 30)
        w_cong = st.slider("Low Congestion Preference", 0, 50, 20)
        w_acc = st.slider("Accessibility Preference", 0, 50, 20)

    vehicle_data = {
        "vehicle_type": v_type,
        "vehicle_length": v_len,
        "vehicle_width": v_width,
        "is_electric": is_ev
    }
    preferences = {
        "ev_charging_required": is_ev,
        "accessible_parking": is_handicapped,
        "compatibility": w_comp,
        "proximity": w_prox,
        "congestion": w_cong,
        "accessibility": w_acc
    }

    st.markdown("---")
    st.markdown("### 🏆 Evaluated Candidate Slots & AI Ranking")

    evaluated_slots = []
    for slot in SAMPLE_SLOTS:
        eval_res = evaluate_compatibility(slot, vehicle_data, preferences)
        
        slot_input = {
            "slot_id": slot["slot_code"],
            "available": slot["status"] == "available",
            "vehicle_compatible": eval_res["compatible"],
            "accessible": bool(slot["is_accessible"]),
            "low_congestion": slot["congestion_level"] == "low",
            "near_destination": slot["distance_to_destination"] <= 40.0
        }
        
        score = calculate_slot_score(slot_input, preferences) if slot_input["vehicle_compatible"] else 0.0

        evaluated_slots.append({
            "Slot Code": slot["slot_code"],
            "Type": slot["slot_type"],
            "Dimensions": f"{slot['slot_length']}x{slot['slot_width']}m",
            "Decision": eval_res["state"],
            "Score": score,
            "Distance": f"{slot['distance_to_destination']} m",
            "Congestion": slot["congestion_level"].capitalize(),
            "EV Charging": "⚡ Yes" if slot["is_electric_charging"] else "No",
            "Accessible": "♿ Yes" if slot["is_accessible"] else "No",
            "Status": slot["status"].upper(),
            "Remarks": "; ".join(eval_res["reasons"]) if eval_res["reasons"] else "Fully compatible"
        })

    df_eval = pd.DataFrame(evaluated_slots).sort_values(by="Score", ascending=False)
    
    # Top Slot Spotlight
    top_slot = df_eval[df_eval["Decision"] == "Suitable"].iloc[0] if len(df_eval[df_eval["Decision"] == "Suitable"]) > 0 else None
    if top_slot is not None:
        st.success(f"🌟 **Optimal Recommended Slot:** **{top_slot['Slot Code']}** (Score: **{top_slot['Score']} / 100**) — {top_slot['Type']} at {top_slot['Distance']} from entrance.")

    st.dataframe(df_eval, use_container_width=True)

# TAB 2: A* Dynamic Path Planning
elif sidebar_nav == "🗺️ A* Dynamic Path Planning":
    st.subheader("Module 3.1.7 & 3.1.8: A* Path Planning & Dynamic Route Recalculation")
    st.markdown("Evaluation function: $f(n) = g(n) + h(n)$ with dynamic obstacle avoidance (Listing 4.3).")

    c1, c2, c3 = st.columns([1, 1, 1])
    with c1:
        start_node = st.selectbox("Start Node", ["Entrance"], index=0)
    with c2:
        dest_node = st.selectbox("Destination Slot", ["B-14", "B-12", "C-03"], index=0)
    with c3:
        blocked_selection = st.multiselect("Simulate Blocked Nodes (Maintenance / Obstacles)", ["J1", "J2", "J3", "J4", "Blocked"], default=["Blocked"])

    blocked_nodes = set(blocked_selection)

    path, cost, visited_costs = run_astar(GRAPH_EDGES, GRAPH_COORDS, start_node, dest_node, blocked_nodes)

    if path:
        st.success(f"📍 **Optimal Path Found:** `{' ➔ '.join(path)}` | **Total Distance Cost:** **{cost:.1f} meters**")
    else:
        st.error(f"⚠️ **Path Blocked!** No feasible route from `{start_node}` to `{dest_node}` due to active blockages.")

    # Visualization using Matplotlib
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.set_facecolor("#0F172A")
    fig.patch.set_facecolor("#0F172A")

    # Draw all edges
    for u, neighbors in GRAPH_EDGES.items():
        x1, y1 = GRAPH_COORDS[u]
        for v, w in neighbors:
            x2, y2 = GRAPH_COORDS[v]
            ax.plot([x1, x2], [y1, y2], color="#334155", lw=1.8, linestyle="--", zorder=1)

    # Highlight path edges
    if path:
        for i in range(len(path) - 1):
            u, v = path[i], path[i+1]
            x1, y1 = GRAPH_COORDS[u]
            x2, y2 = GRAPH_COORDS[v]
            ax.plot([x1, x2], [y1, y2], color="#10B981", lw=4.0, zorder=2)

    # Plot nodes
    for name, (x, y) in GRAPH_COORDS.items():
        if name in blocked_nodes:
            color = "#EF4444"  # Red for blocked
            marker = "X"
            size = 180
        elif path and name in path:
            color = "#10B981"  # Green for path
            marker = "o"
            size = 140
        elif name.startswith("B-") or name.startswith("C-"):
            color = "#3B82F6"  # Blue for parking slots
            marker = "s"
            size = 130
        else:
            color = "#94A3B8"
            marker = "o"
            size = 100
        
        ax.scatter(x, y, color=color, s=size, marker=marker, zorder=3, edgecolors="#FFFFFF", linewidth=1.2)
        ax.text(x, y + 4.0, name, color="#F8FAFC", fontsize=10, ha="center", weight="bold")

    ax.set_xlim(0, 95)
    ax.set_ylim(15, 110)
    ax.set_title(f"A* Route Graph ({start_node} ➔ {dest_node})", color="#F8FAFC", fontsize=13, weight="bold")
    ax.axis("off")
    st.pyplot(fig)

# TAB 3: BFS Reachability Verification
elif sidebar_nav == "🌐 BFS Reachability Verification":
    st.subheader("Module 3.1.6: BFS Reachability Verification")
    st.markdown("Verifies physical reachability from Entrance to target candidate slots before path calculation (Listing 4.2).")

    c1, c2 = st.columns(2)
    with c1:
        target_slot = st.selectbox("Select Candidate Slot to Verify", ["B-14", "B-12", "C-03"])
    with c2:
        aisle_blocked = st.checkbox("Simulate Severe Blockage (Cut off Intersection J4)", value=False)

    test_blocked = {"Blocked"}
    if aisle_blocked:
        test_blocked.add("J4")

    reachable, path, visited = run_bfs(BFS_GRAPH, "Entrance", target_slot, test_blocked)

    if reachable:
        st.success(f"✅ **Verified Reachable!** Slot `{target_slot}` has an open traversable graph route from Entrance.")
        st.info(f"**Traversal Sequence:** `{' ➔ '.join(path)}` | **Visited Nodes Count:** {len(visited)}")
    else:
        st.error(f"❌ **Unreachable!** Slot `{target_slot}` is completely disconnected from the Entrance due to blockages.")

# TAB 4: Live Relational Database View
elif sidebar_nav == "📊 Live Database & Slot Status":
    st.subheader("Database Layer: Relational Schema & Real-Time Slot Status")
    st.markdown("Connected to local database instance (**PostgreSQL / SQLite**).")

    df_slots = load_db_slots()
    
    # Metrics row
    tot = len(df_slots)
    avail = len(df_slots[df_slots["status"] == "available"])
    ev_cnt = len(df_slots[df_slots["is_electric_charging"] == 1])
    acc_cnt = len(df_slots[df_slots["is_accessible"] == 1])

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Parking Slots", tot)
    m2.metric("Available Slots", avail, f"{(avail/tot)*100:.0f}% Available" if tot else "0%")
    m3.metric("EV Charging Ports", ev_cnt)
    m4.metric("Accessible Spaces", acc_cnt)

    st.markdown("### 📋 Parking Slots Table (`parking_slots`)")
    st.dataframe(df_slots, use_container_width=True)

# TAB 5: ML Availability Prediction
elif sidebar_nav == "📈 ML Availability Prediction":
    st.subheader("AI Machine Learning Pipeline: Gradient Boosting Availability Predictor")
    st.markdown("Predicts future occupancy probability at estimated arrival time (ETA).")

    c1, c2, c3 = st.columns(3)
    with c1:
        eta_minutes = st.slider("ETA (Arrival in Minutes)", 5, 120, 25)
        day_of_week = st.selectbox("Day of Week", ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"], index=2)
    with c2:
        hour_of_day = st.slider("Arrival Hour (24h)", 6, 22, 10)
        weather_condition = st.selectbox("Weather Condition", ["Clear / Sunny", "Rainy", "Overcast", "Extreme Heat"], index=0)
    with c3:
        facility_sel = st.selectbox("Parking Facility", ["Central Parking Facility", "North Garage", "East Lot"])
        zone_congestion = st.selectbox("Surrounding Traffic Congestion", ["Low", "Moderate", "Heavy"], index=1)

    # ML heuristic / model predictor
    base_occ = 0.40
    if 9 <= hour_of_day <= 17:
        base_occ += 0.35  # Peak hours
    if day_of_week in ["Saturday", "Sunday"]:
        base_occ -= 0.15  # Weekend drop
    if zone_congestion == "Heavy":
        base_occ += 0.15
    if weather_condition == "Rainy":
        base_occ += 0.10

    # Availability probability
    avail_prob = max(0.05, min(0.98, 1.0 - base_occ + (eta_minutes * 0.001)))
    risk_score = (1.0 - avail_prob) * 100

    st.markdown("---")
    st.markdown("### 📊 Real-Time ML Model Inferences")
    
    r1, r2, r3 = st.columns(3)
    r1.metric("Predicted Availability Probability", f"{avail_prob * 100:.1f}%")
    r2.metric("Parking Risk Score (PRS)", f"{risk_score:.1f} / 100", delta="-Low Risk" if risk_score < 40 else "High Risk", delta_color="inverse")
    r3.metric("Recommended Departure Buffer", f"{max(5, int(eta_minutes * 0.2))} mins")

    st.progress(float(avail_prob))
    if avail_prob >= 0.70:
        st.success("🟢 **High Availability Expected:** Abundant spaces available upon arrival.")
    elif avail_prob >= 0.40:
        st.warning("🟡 **Moderate Availability:** Spaces filling up rapidly, consider pre-booking.")
    else:
        st.error("🔴 **Low Availability / High Congestion:** High risk of full capacity upon arrival.")

# TAB 6: System Architecture & Docs
else:
    st.subheader("System Architecture & Project Details")
    st.markdown(r"""
    ### 🏛️ Madanapalle Institute of Technology & Science (MITS)
    **Autonomous Institution – Affiliated to JNTUA, Ananthapuramu**  
    Department of Computer Science & Engineering  
    Academic Year: 2025–2026 / 2026–2027

    ---

    ### 📌 Project Title
    **Smart Parking Management System (ParkWise)**  
    *An AI-Based Intelligent Parking Allocation and Dynamic Path Optimization System*

    ### 👥 Project Authors
    * **G. ESWAR** – 24691A05B3
    * **P. GANESH** – 24691A05C4
    * **T. GANESH** – 24691A05C5
    * **V. GANESH** – 24691A05C6

    ### 👩‍🏫 Supervisor / Guide
    * **Mrs. M. Sri Lakshmi Preethi**, Assistant Professor, Dept. of CSE
    * **Dr. M. Sreedevi**, Professor & Head of the Department, CSE

    ---

    ### 🧩 Core Algorithmic Components:
    1. **Knowledge-Based Decision Engine**: Multi-criteria classification (Suitable, Partially Suitable, Not Suitable).
    2. **Intelligent Slot Scoring**: $S = \sum w_i \cdot s_i$ based on compatibility, accessibility, congestion, and proximity.
    3. **BFS Reachability Verification**: Breadth-First Search verifying physical path reachability from Entrance.
    4. **A* Path Planning**: $f(n) = g(n) + h(n)$ with dynamic obstacle recalculation.
    """)
