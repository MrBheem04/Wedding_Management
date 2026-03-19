import os

files_to_delete = [
    'check_seeding.py', 'db_check_districts.py', 'db_test.py', 'debug.txt', 
    'delete_unwanted.py', 'direct_sqlite_check.py', 'extract_headers.py', 
    'headers.txt', 'hello_flask.py', 'init_db.py', 'trace.log', 
    'trace_5005.log', 'trace_final.log', 'test_run.bat', 'seed_check.txt',
    'verification.txt', 'verify_app.py', 'out.txt'
]

for f in files_to_delete:
    try:
        if os.path.exists(f):
            os.remove(f)
            print(f"Deleted {f}")
    except Exception as e:
        print(f"Error deleting {f}: {e}")
