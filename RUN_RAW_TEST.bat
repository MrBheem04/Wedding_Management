@echo off
setlocal
echo ===================================================
echo     ULTRA RAW TEST - IS PYTHON WORKING?
echo ===================================================
echo.
echo [1/2] Attempting to run raw Python server...
echo (If this works, a browser page will open)
echo.
start "" http://127.0.0.1:9999
python ULTRA_RAW_TEST.py
echo.
echo If you see an error like "'python' is not recognized", 
echo it means Python is not installed or not in your PATH.
echo.
pause
