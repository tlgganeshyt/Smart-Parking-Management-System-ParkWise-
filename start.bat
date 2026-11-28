@echo off
title ParkWise - Smart Parking Management System
echo ======================================================================
echo PARKWISE - SMART PARKING MANAGEMENT SYSTEM
echo Madanapalle Institute of Technology & Science (MITS)
echo ======================================================================
echo.
cd /d "%~dp0ParkSense-AI"
echo Starting application on http://127.0.0.1:8000 ...
echo.
python run.py
pause
