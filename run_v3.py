from wedding_v2 import create_app, db
from wedding_v2.models import User, Hall, Catering, Decoration, Vendor, Booking, State
from werkzeug.security import generate_password_hash

app = create_app()

def seed_indian_states():
    indian_states = ["Andhra Pradesh", "Telangana", "Maharashtra", "Karnataka", "Tamil Nadu", "Kerala"]
    with app.app_context():
        for state_name in indian_states:
            if not State.query.filter_by(name=state_name).first():
                db.session.add(State(name=state_name))
        db.session.commit()

def setup_db():
    with app.app_context():
        db.create_all()
        seed_indian_states()
        if User.query.count() == 0:
            admin = User(name='Admin', email='admin@example.com', password=generate_password_hash('admin123', method='pbkdf2:sha256'), role='admin')
            db.session.add(admin)
            db.session.commit()

if __name__ == '__main__':
    setup_db()
    print("Server starting on port 5007...")
    app.run(debug=True, port=5007)
