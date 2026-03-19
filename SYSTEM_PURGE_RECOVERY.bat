@echo off
echo ===================================================
echo   SYSTEM PURGE & EMERGENCY RECOVERY
echo ===================================================
echo.
echo [1/3] KILLING ALL PORT BLOCKERS...
echo (This may take a few seconds)
powershell -Command "Get-Process python -ErrorAction SilentlyContinue | Stop-Process -Force"
powershell -Command "Get-Process cmd -ErrorAction SilentlyContinue | Where-Object { $_.Id -ne $PID } | Stop-Process -Force"
echo.
echo [2/3] CLEARING NETWORK STACK...
netstat -ano | findstr :5000
echo.
echo [3/3] STARTING THE APP...
echo ---------------------------------------------------
echo IF THIS FAILS: RESTART YOUR COMPUTER IMMEDIATELY!
echo ---------------------------------------------------
python app.py
pause
