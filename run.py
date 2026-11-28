"""
ParkWise - Smart Parking Management System
Root execution proxy pointing to ParkSense-AI/run.py
"""
import os
import sys
import subprocess
from pathlib import Path

if __name__ == "__main__":
    parksense_dir = Path(__file__).resolve().parent / "ParkSense-AI"
    if not parksense_dir.exists():
        print(f"Error: {parksense_dir} does not exist.")
        sys.exit(1)
    
    os.chdir(parksense_dir)
    sys.path.insert(0, str(parksense_dir / "backend"))
    
    import uvicorn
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
