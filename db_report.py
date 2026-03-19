import sqlite3
import os

db_path = 'instance/smartwedding.db'
if not os.path.exists(db_path):
    print(f"DATABASE NOT FOUND at {db_path}")
else:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT count(*) FROM state")
        states = cursor.fetchone()[0]
        cursor.execute("SELECT count(*) FROM district")
        districts = cursor.fetchone()[0]
        print(f"REPORT: STATES={states}, DISTRICTS={districts}")
        
        cursor.execute("SELECT id, name FROM state LIMIT 5")
        print("SAMPLE_STATES:", cursor.fetchall())
        
        cursor.execute("SELECT state_id, count(*) FROM district GROUP BY state_id LIMIT 5")
        print("DISTRICT_COUNTS_BY_STATE:", cursor.fetchall())
    except Exception as e:
        print(f"ERROR: {e}")
    conn.close()
