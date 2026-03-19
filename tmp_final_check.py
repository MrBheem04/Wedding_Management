from app import create_app, db
from app.models import State, District
app = create_app()
with app.app_context():
    states = State.query.all()
    districts = District.query.all()
    with open('tmp_final_check.txt', 'w') as f:
        f.write(f"States: {len(states)}\n")
        f.write(f"Districts: {len(districts)}\n")
        for s in states[:5]:
            d_count = District.query.filter_by(state_id=s.id).count()
            f.write(f"State {s.name} (ID {s.id}) has {d_count} districts\n")
