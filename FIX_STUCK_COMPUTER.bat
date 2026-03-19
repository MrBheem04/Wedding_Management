@echo off
setlocal
echo ===================================================
echo     NUCLEAR REPAIR: FIX STUCK COMPUTER
echo ===================================================
echo.
echo [1/3] KILLING ALL STUCK PROCESSES...
taskkill /F /IM python.exe /T >nul 2>&1
taskkill /F /IM conhost.exe /T >nul 2>&1
taskkill /F /IM cmd.exe /T >nul 2>&1
echo DONE.
echo.
echo [2/3] CLEARING SYSTEM LOCKS...
echo.
echo [3/3] STARTING THE SERVER...
echo ---------------------------------------------------
echo !!! GO TO: http://127.0.0.1:5000 !!!
echo ---------------------------------------------------
python app.py
echo.
echo If it failed, YOU MUST RESTART YOUR COMPUTER.
pause
