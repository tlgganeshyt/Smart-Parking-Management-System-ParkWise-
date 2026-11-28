"""
ParkWise - Smart Parking Management System
One-click execution script for Academic Project Demonstration.
Madanapalle Institute of Technology & Science (MITS)
"""

import os
import sys
from pathlib import Path

# Add backend directory to Python path
backend_dir = Path(__file__).resolve().parent / "backend"
sys.path.insert(0, str(backend_dir))

import uvicorn

if __name__ == "__main__":
    print("=" * 70)
    print("PARKWISE - SMART PARKING MANAGEMENT SYSTEM")
    print("An AI-Based Intelligent Parking Allocation and Dynamic Path Optimization System")
    print("Madanapalle Institute of Technology & Science (MITS)")
    print("Submitted By: G. ESWAR, P. GANESH, T. GANESH, V. GANESH")
    print("Under Guidance of: Mrs. M. Sri Lakshmi Preethi, Assistant Professor, CSE")
    print("=" * 70)
    print("\nStarting Unified Server (Backend REST APIs + React Frontend)...")
    print("Access Application at: http://127.0.0.1:8000")
    print("API Documentation at:  http://127.0.0.1:8000/docs")
    print("Listing 4.4 Endpoint:  http://127.0.0.1:8000/recommendations\n")

    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=False)
