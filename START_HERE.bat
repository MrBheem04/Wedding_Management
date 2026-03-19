@echo off
setlocal
echo ===================================================
echo     SMART WEDDING - ONE-CLICK STARTUP
echo ===================================================
echo.
echo [1/3] Force-closing old sessions...
taskkill /F /IM python.exe /T >nul 2>&1
echo DONE.
echo.
echo [2/3] Checking environment...
python --version
pip install flask flask_sqlalchemy flask_login
echo.
echo [3/3] STARTING THE PROJECT...
echo ---------------------------------------------------
echo !!! GO TO: http://127.0.0.1:5000 !!!
echo ---------------------------------------------------
echo.
python app.py
pause
