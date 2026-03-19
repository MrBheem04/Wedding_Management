@echo off
echo ===================================================
echo   WEDDING PROJECT - ULTIMATE DIAGNOSTIC
echo ===================================================
echo.
echo [1/2] RUNNING RAW NETWORK TEST (No Flask)
echo Click http://127.0.0.1:9999 when it starts.
echo Press Ctrl+C in that window when done, then come back here.
python NETWORK_TEST.py
echo.
echo [2/2] RUNNING MINIMAL FLASK TEST (Port 9000)
echo Click http://127.0.0.1:9000 when it starts.
python MINIMAL_FLASK.py
pause
