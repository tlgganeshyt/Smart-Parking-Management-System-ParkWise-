@echo off
title ParkWise - Streamlit Web Application
echo ======================================================================
echo PARKWISE - STREAMLIT WEB APPLICATION
echo Madanapalle Institute of Technology & Science (MITS)
echo ======================================================================
echo.
cd /d "%~dp0"
python -m streamlit run streamlit_app.py
pause
