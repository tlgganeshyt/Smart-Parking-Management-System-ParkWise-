"""
ParkSense AI - Database Inspector CLI (Root Shortcut)
"""
from pathlib import Path
import subprocess
import sys

script_path = Path(__file__).resolve().parent / "ParkSense-AI" / "scripts" / "show_database.py"
if script_path.exists():
    sys.path.insert(0, str(script_path.parent))
    from show_database import show_database
    show_database()
else:
    print(f"Error: {script_path} not found.")
