@echo off
echo Starting ShadowGuard System...
echo.

start "Backend" cmd /k "cd /d %~dp0 && python -m uvicorn backend.main_simple:app --reload --port 8000"
timeout /t 3 /nobreak >nul

start "Agent" cmd /k "cd /d %~dp0agent && python agent.py"
timeout /t 2 /nobreak >nul

start "Frontend" cmd /k "cd /d %~dp0shadowguard-main\shadowguard-main && npm run dev"

echo.
echo All services started!
echo Backend: http://localhost:8000
echo Frontend: http://localhost:5173
echo.
pause
