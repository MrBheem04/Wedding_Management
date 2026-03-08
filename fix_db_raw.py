import pymysql

try:
    connection = pymysql.connect(
        host='localhost',
        user='root',
        password='Bheem@6727',
        database='smartwedding'
    )

    with connection.cursor() as cursor:
        print("Checking if column exists...")
        cursor.execute("SHOW COLUMNS FROM vendor_review LIKE 'status'")
        result = cursor.fetchone()
        
        if not result:
            print("Status column not found. Adding it now...")
            cursor.execute("ALTER TABLE vendor_review ADD COLUMN status VARCHAR(20) DEFAULT 'Pending'")
            connection.commit()
            print("Successfully added status column.")
        else:
            print("Status column already exists.")

except Exception as e:
    print(f"Database error: {e}")
finally:
    if 'connection' in locals() and connection.open:
        connection.close()
