@echo off
echo Terminating any stuck Python processes...
taskkill /F /IM python.exe /T 2>nul
echo.
echo Renaming conflicting root files to .bak...
if exist app.py move /Y app.py app.py.bak
if exist check_seeding.py move /Y check_seeding.py check_seeding.py.bak
if exist cleanup.py move /Y cleanup.py cleanup.py.bak
if exist db_check_districts.py move /Y db_check_districts.py db_check_districts.py.bak
if exist db_test.py move /Y db_test.py db_test.py.bak
if exist debug.txt move /Y debug.txt debug.txt.bak
if exist delete_unwanted.py move /Y delete_unwanted.py delete_unwanted.py.bak
if exist direct_sqlite_check.py move /Y direct_sqlite_check.py direct_sqlite_check.py.bak
if exist extract_headers.py move /Y extract_headers.py extract_headers.py.bak
if exist final_cleanup.py move /Y final_cleanup.py final_cleanup.py.bak
if exist master_delete.py move /Y master_delete.py master_delete.py.bak
if exist run_diagnostics.py move /Y run_diagnostics.py run_diagnostics.py.bak
if exist test_server.py move /Y test_server.py test_server.py.bak
if exist verify_app.py move /Y verify_app.py verify_app.py.bak
if exist trace.log del /F /Q trace.log
if exist trace_5005.log del /F /Q trace_5005.log
if exist trace_final.log del /F /Q trace_final.log
echo.
echo Starting application on port 5007...
python run.py
pause
