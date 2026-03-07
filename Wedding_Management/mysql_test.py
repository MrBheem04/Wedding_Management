from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text

app = Flask(__name__)

# 1. Flask Database Configuration
# Replace <my_mysql_password> with your actual MySQL root password
# We are using 'pymysql' as the database driver for MySQL
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:<my_mysql_password>@localhost:3306/wedding_event_management'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# 2. Connection Test Code
def test_connection():
    """Test the database connection and return True if successful."""
    with app.app_context():
        try:
            with db.engine.connect() as connection:
                # Run a simple query to verify the connection
                result = connection.execute(text("SELECT DATABASE()"))
                db_name = result.fetchone()[0]
                print(f"✅ Successfully connected to MySQL database: {db_name}")
                return True
        except Exception as e:
            print(f"❌ Failed to connect to MySQL. Error: {e}")
            return False

# 3. Example Table Query
def example_query():
    """Demonstrate a raw SQL query and ORM query using SQLAlchemy."""
    with app.app_context():
        try:
            with db.engine.connect() as connection:
                # Raw SQL query example: Show all tables in the database
                result = connection.execute(text("SHOW TABLES"))
                tables = [row[0] for row in result.fetchall()]
                print(f"📋 Tables in database: {tables if tables else 'No tables found (Database is empty)'}")
                
                # Optional: If you had a users table, you would query it like this:
                # result = connection.execute(text("SELECT * FROM User LIMIT 5"))
                # for row in result:
                #    print(row)
        except Exception as e:
            print(f"❌ Error querying database: {e}")

if __name__ == '__main__':
    print("Testing MySQL Connection...")
    if test_connection():
        print("\nRunning Example Query...")
        example_query()
