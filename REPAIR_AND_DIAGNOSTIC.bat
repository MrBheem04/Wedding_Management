@echo off
echo ===================================================
echo   WEDDING PROJECT - HARD RESET & REPAIR
echo ===================================================
echo.
echo [1/3] Reinstalling missing libraries...
python -m pip install flask flask_sqlalchemy flask_login pycryptodome --upgrade
echo.
echo [2/3] Running Basic Health Check...
python TEST_1_HELLO.py
echo.
echo [3/3] Running Import Check...
python TEST_2_IMPORT.py
echo.
echo ===================================================
echo IF ALL STEPS SAY "OK", THEN RUN: python app.py
echo ===================================================
pause
