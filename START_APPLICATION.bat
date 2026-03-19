@echo off
echo ===================================================
echo   WEDDING MANAGEMENT SYSTEM - AUTO REPAIR AND START
echo ===================================================
echo.
echo 1. Stopping stuck Python processes...
taskkill /F /IM python.exe /T 2>nul
echo.
echo 2. Renaming collision file (app.py -> app.py.backup)...
if exist app.py move app.py app.py.backup
echo.
echo 3. Starting the application on http://127.0.0.1:5007...
python run.py
echo.
echo If the app fails to start, please check the error above.
pause
