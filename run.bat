@echo off
echo ============================================================
echo   MindCare AI - Mental Health Awareness & Suicide Prevention
echo ============================================================
echo.

REM Use the shared venv from the parent project
set VENV_PYTHON=..\venv\Scripts\python.exe
set VENV_STREAMLIT=..\venv\Scripts\streamlit.exe

echo [1/2] Starting Flask backend on http://localhost:5001 ...
start "MindCare Flask Server" cmd /k "%VENV_PYTHON% app.py"

timeout /t 3 /nobreak >nul

echo [2/2] Starting Streamlit frontend on http://localhost:8501 ...
start "MindCare Streamlit" cmd /k "%VENV_STREAMLIT% run streamlit_app.py --server.port 8501"

echo.
echo ============================================================
echo   Flask  (HTML UI):  http://localhost:5001
echo   Streamlit UI:      http://localhost:8501
echo ============================================================
echo.
start "" "http://localhost:5001"
pause
