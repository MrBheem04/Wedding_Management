import pymysql
import urllib.parse
import os

# Database Configuration (matches app.py)
MYSQL_HOST = 'localhost'
MYSQL_USER = 'root'
MYSQL_PASSWORD = 'Bheem@6727'
MYSQL_DB = 'smartwedding'

try:
    connection = pymysql.connect(
        host=MYSQL_HOST,
        user=MYSQL_USER,
        password=MYSQL_PASSWORD,
        database=MYSQL_DB
    )
    with connection.cursor() as cursor:
        tables = ['hall', 'catering', 'decoration', 'vendor']
        for table in tables:
            try:
                # Check if average_rating column exists
                cursor.execute(f"SHOW COLUMNS FROM {table} LIKE 'average_rating'")
                result = cursor.fetchone()
                if not result:
                    print(f"Adding average_rating to {table}...")
                    cursor.execute(f"ALTER TABLE {table} ADD COLUMN average_rating FLOAT DEFAULT 0.0")
                    print(f"Added successfully to {table}.")
                else:
                    print(f"average_rating already exists in {table}.")
            except Exception as e:
                print(f"Error updating table {table}: {e}")
    
    connection.commit()
    connection.close()
    print("Database schema update complete.")
except Exception as e:
    print(f"Connection error: {e}")
