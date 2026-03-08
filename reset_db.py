from app import app, db
import pymysql
from urllib.parse import quote_plus

with app.app_context():
    # Use raw connection to drop and recreate database or just drop all tables
    host = app.config['MYSQL_HOST']
    user = app.config['MYSQL_USER']
    password = app.config['MYSQL_PASSWORD']
    dbname = app.config['MYSQL_DB']
    
    try:
        connection = pymysql.connect(host=host, user=user, password=password)
        with connection.cursor() as cursor:
            cursor.execute(f"DROP DATABASE IF EXISTS {dbname}")
            cursor.execute(f"CREATE DATABASE {dbname}")
        connection.close()
        print(f"Database {dbname} reset successfully.")
        
        # Now use SQLAlchemy to create tables
        db.create_all()
        print("Tables created successfully via SQLAlchemy.")
        
        # Now run setup_db to seed data
        from app import setup_db
        setup_db()
        print("Data seeded successfully.")
        
    except Exception as e:
        print(f"Error resetting database: {e}")
