from app import app, db
import sqlalchemy

with app.app_context():
    try:
        inspector = sqlalchemy.inspect(db.engine)
        columns = [c['name'] for c in inspector.get_columns('hall')]
        print(f"Columns in 'hall' table: {columns}")
        if 'average_rating' in columns:
            print("'average_rating' exists.")
        else:
            print("'average_rating' is MISSING.")
    except Exception as e:
        print(f"Error inspecting table: {e}")
