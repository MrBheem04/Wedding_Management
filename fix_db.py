from app import app, db
from sqlalchemy import text
import traceback

with app.app_context():
    try:
        # Check current columns
        result = db.session.execute(text("SHOW COLUMNS FROM vendor_review"))
        columns = [row[0] for row in result]
        print(f"Current columns in vendor_review: {columns}")
        
        if 'status' not in columns:
            print("Adding 'status' column...")
            db.session.execute(text("ALTER TABLE vendor_review ADD COLUMN status VARCHAR(20) DEFAULT 'Pending'"))
            db.session.commit()
            print("Column added.")
            
            # Verify again
            result = db.session.execute(text("SHOW COLUMNS FROM vendor_review"))
            columns = [row[0] for row in result]
            print(f"Verified columns: {columns}")
        else:
            print("'status' column already exists.")

    except Exception as e:
        print(f"Error modifying database: {e}")
        traceback.print_exc()
