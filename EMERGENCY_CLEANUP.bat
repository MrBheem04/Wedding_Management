@echo off
echo ===================================================
echo   EMERGENCY SYSTEM CLEANUP & RECOVERY
echo ===================================================
echo.
echo [1/4] Forcefully killing ALL Python processes...
taskkill /F /IM python.exe /T
echo.
echo [2/4] Forcefully killing ALL IDE terminal processes...
taskkill /F /IM cmd.exe /T
taskkill /F /IM powershell.exe /T
echo.
echo [3/4] Clearing temporary files and lock files...
del /F /S /Q *.log
del /F /S /Q *.txt
echo.
echo [4/4] Attempting to start the monolithic app.py...
echo.
echo Please RESTART your computer if this script also hangs!
echo.
python app.py
pause
