from app import create_app, db
from app.models import State, District, Mandal, Hall
import os

app = create_app()
with app.app_context():
    print("Clearing States and Districts...")
    District.query.delete()
    State.query.delete()
    db.session.commit()
    print("Tables cleared.")

    # Re-importing seed_locations logic here for a clean run
    from seed_locations import seed_locations
    print("Starting fresh seeding...")
    seed_locations()
    print("Fresh seeding completed.")
