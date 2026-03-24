"""
Smart Wedding - Main Entry Point
Run with: python run.py
"""
import os
import sys
import traceback
from datetime import datetime

# --- BOOT LOGGING ---
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
LOG_FILE = os.path.join(BASE_DIR, "RUN_LOG.txt")

def log(msg):
    line = f"[{datetime.now()}] {msg}\n"
    with open(LOG_FILE, "a") as f:
        f.write(line)
    print(line.strip())

with open(LOG_FILE, "w") as f:
    f.write(f"=== RUN.PY STARTUP {datetime.now()} ===\n")

log("Loading modular app package...")

try:
    from wedding_v2 import create_app, db
    from wedding_v2.models import User, Hall, Catering, Decoration, State, District
    from werkzeug.security import generate_password_hash
    log("App package loaded OK.")
except Exception as e:
    log(f"FATAL IMPORT ERROR: {e}")
    log(traceback.format_exc())
    sys.exit(1)

app = create_app()

# ------------------------------------------------------------------
# Database Setup & Seeding
# ------------------------------------------------------------------
def seed_states():
    indian_states = [
        "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh",
        "Goa", "Gujarat", "Haryana", "Himachal Pradesh", "Jharkhand", "Karnataka",
        "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya", "Mizoram",
        "Nagaland", "Odisha", "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu",
        "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand", "West Bengal",
        "Delhi", "Jammu and Kashmir", "Chandigarh", "Puducherry"
    ]
    for name in indian_states:
        if not State.query.filter_by(name=name).first():
            db.session.add(State(name=name))
    db.session.commit()

def setup_db():
    with app.app_context():
        db.create_all()
        log("Database tables created.")
        seed_states()
        if User.query.count() == 0:
            hashed = generate_password_hash('admin123', method='pbkdf2:sha256')
            admin = User(name='Admin', email='admin@example.com', password=hashed, role='admin')
            cust_pw = generate_password_hash('customer123', method='pbkdf2:sha256')
            customer = User(name='Demo Customer', email='customer@example.com', password=cust_pw, role='customer')
            owner_pw = generate_password_hash('owner123', method='pbkdf2:sha256')
            owner = User(name='Hall Owner', email='owner@example.com', password=owner_pw, role='owner')
            db.session.add_all([admin, customer, owner])
            db.session.commit()
            log("Default users created: admin@example.com / admin123")

            h1 = Hall(owner_id=owner.id,
                      name='Rudra Banquet Hall & Outdoor Catering',
                      location='Andheri West, Mumbai',
                      price=150000.0, capacity=1000,
                      description='Luxurious grand ballroom and event space.',
                      image='https://res.cloudinary.com/djjbplhl2/image/upload/v1769517069/the-grand-ballroom-banquet_ung6gx.jpg',
                      approved=True)
            db.session.add(h1)

            c1 = Catering(name='Silver Package', menu_type='veg', price=450.0,
                          description='A delightful vegetarian spread.',
                          features="Welcome Drink\nMain Course\nDesserts",
                          image='https://images.unsplash.com/photo-1548943487-a2e4e43b4852?w=800&q=80')
            db.session.add(c1)

            d1 = Decoration(name='Essential Elegance', subtitle='Beautiful basics', price=75000.0,
                            image='https://res.cloudinary.com/djjbplhl2/image/upload/v1769763940/Sindhu-Nikhilesh-Wedding-Banner_xo74jb.jpg',
                            features="Stage backdrop\nFloral arrangements", is_popular=False)
            db.session.add(d1)
            db.session.commit()
            log("Sample hall, catering, decoration seeded.")

# ------------------------------------------------------------------
# Startup
# ------------------------------------------------------------------
if __name__ == '__main__':
    try:
        setup_db()
        port = 5001
        log(f"Starting Flask on http://127.0.0.1:{port}")
        app.run(debug=True, port=port, host='127.0.0.1')
    except Exception as e:
        log(f"CRITICAL STARTUP ERROR: {e}")
        log(traceback.format_exc())
