from app import create_app, db
from app.models import State, District, Mandal, Hall
import os

# Overwrite SQLALCHEMY_DATABASE_URI for this script
os.environ['DATABASE_URL'] = 'sqlite:///instance/temp_seed.db'

app = create_app()
with app.app_context():
    db.create_all()
    from seed_locations import seed_locations
    seed_locations()
    
    # Check count
    s_count = State.query.count()
    d_count = District.query.count()
    print(f"SUCCESS: Seeded {s_count} states and {d_count} districts into temp_seed.db")
