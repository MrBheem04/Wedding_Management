import pymysql
import urllib.parse
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from Crypto.PublicKey import RSA
import sqlalchemy

app = Flask(__name__)
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'Bheem@6727'
app.config['MYSQL_DB'] = 'smartwedding'

encoded_password = urllib.parse.quote_plus(app.config['MYSQL_PASSWORD'])
app.config['SQLALCHEMY_DATABASE_URI'] = f"mysql+pymysql://{app.config['MYSQL_USER']}:{encoded_password}@{app.config['MYSQL_HOST']}/{app.config['MYSQL_DB']}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

with app.app_context():
    try:
        # Check connection
        db.session.execute(sqlalchemy.text("SELECT 1"))
        print("Database connection successful!")
        
        # Check table columns
        inspector = sqlalchemy.inspect(db.engine)
        if 'hall' in inspector.get_table_names():
            columns = [c['name'] for c in inspector.get_columns('hall')]
            print(f"Columns in 'hall': {columns}")
        else:
            print("'hall' table not found.")
            
    except Exception as e:
        print(f"Database error: {e}")
