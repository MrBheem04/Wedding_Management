from app import create_app, db
from app.models import State, District
app = create_app()
with app.app_context():
    states = State.query.all()
    districts = District.query.all()
    print(f"DEBUG_STATES_COUNT: {len(states)}")
    print(f"DEBUG_DISTRICTS_COUNT: {len(districts)}")
