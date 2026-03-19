import os

def delete_unwanted():
    files = [
        'app.py',
        'check_seeding.py',
        'cleanup.py',
        'db_check_districts.py',
        'db_test.py',
        'debug.txt',
        'delete_unwanted.py',
        'direct_sqlite_check.py',
        'extract_headers.py',
        'final_cleanup.py',
        'force_cleanup.bat',
        'headers.txt',
        'hello_flask.py',
        'init_db.py',
        'test_run.bat',
        'trace.log',
        'trace_5005.log',
        'trace_final.log',
        'verify_app.py',
        'out.txt',
        'verification.txt'
    ]
    
    for f in files:
        if os.path.exists(f):
            try:
                os.remove(f)
                print(f"Deleted {f}")
            except Exception as e:
                print(f"Failed to delete {f}: {e}")
        else:
            print(f"Not found: {f}")

if __name__ == '__main__':
    delete_unwanted()
