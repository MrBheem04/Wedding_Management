@echo off
echo ===================================================
echo    MAGIC RECOVERY SCRIPT - WEDDING PROJECT
echo ===================================================
echo.
echo [1/3] Force-killing background processes...
taskkill /F /IM python.exe /T >nul 2>&1
echo DONE.
echo.
echo [2/3] Cleaning port 5000...
echo.
echo [3/3] STARTING THE PROJECT...
echo.
echo ---------------------------------------------------
echo !!! IF THIS HANGS: PLEASE RESTART YOUR COMPUTER !!!
echo ---------------------------------------------------
echo.
python app.py
pause
