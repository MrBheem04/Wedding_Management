import os
import sys
import traceback
from datetime import datetime

# --- EMERGENCY LOGGING ---
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
LOG_FILE = os.path.join(BASE_DIR, "PERSISTENT_LOG.txt")

def log_error(msg):
    with open(LOG_FILE, "a") as f:
        f.write(f"[{datetime.now()}] {msg}\n")

try:
    with open(LOG_FILE, "w") as f:
        f.write(f"--- STARTUP AT {datetime.now()} ---\n")
    log_error("Loading imports...")
except Exception as e:
    print(f"FAILED TO WRITE LOG: {e}")

try:
    from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
    from flask_sqlalchemy import SQLAlchemy
    from flask_login import LoginManager, UserMixin, login_user, logout_user, current_user, login_required
    from werkzeug.security import generate_password_hash, check_password_hash
    from werkzeug.utils import secure_filename
    import base64
    import random
    import json
    log_error("Imports: OK.")
except ImportError as e:
    log_error(f"FATAL IMPORT ERROR: {e}")
    log_error("Please run: pip install flask flask_sqlalchemy flask_login pycryptodome")
    sys.exit(1)
except Exception as e:
    log_error(f"UNEXPECTED ERROR DURING IMPORT: {e}")
    log_error(traceback.format_exc())
    sys.exit(1)

# -- CONFIGURATION --
app = Flask(__name__)
app.config['SECRET_KEY'] = 'supersecretkey123'
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
INSTANCE_DIR = os.path.join(BASE_DIR, 'instance')
if not os.path.exists(INSTANCE_DIR):
    os.makedirs(INSTANCE_DIR)

app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{os.path.join(INSTANCE_DIR, "smartwedding.db")}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'static/uploads'

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

# --- MODELS ---

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), nullable=False) # 'admin', 'owner', 'customer', 'vendor'
    profile_image = db.Column(db.String(200), default='default.png')
    halls = db.relationship('Hall', backref='owner', lazy=True)
    bookings = db.relationship('Booking', backref='customer', lazy=True)
    events = db.relationship('Event', backref='customer', lazy=True)
    notifications = db.relationship('Notification', backref='user', lazy=True, order_by="desc(Notification.created_at)")

class Notification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    message = db.Column(db.String(500), nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    link = db.Column(db.String(200), nullable=True)

class Hall(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    owner_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(200), nullable=True, default='Mumbai, Maharashtra')
    price = db.Column(db.Float, nullable=False)
    capacity = db.Column(db.Integer, nullable=False)
    description = db.Column(db.Text, nullable=False)
    image = db.Column(db.String(200), nullable=True)
    approved = db.Column(db.Boolean, default=False)
    average_rating = db.Column(db.Float, default=0.0)
    virtual_tour_url = db.Column(db.String(500), nullable=True)
    seating_arrangement_image = db.Column(db.String(200), nullable=True)
    contact_number = db.Column(db.String(20), nullable=True)
    email = db.Column(db.String(100), nullable=True)
    mandal_id = db.Column(db.Integer, db.ForeignKey('mandal.id'), nullable=True)
    bookings = db.relationship('Booking', backref='hall', lazy=True)
    reviews = db.relationship('HallReview', backref='hall', lazy=True)

class HallReview(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    hall_id = db.Column(db.Integer, db.ForeignKey('hall.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    rating = db.Column(db.Integer, nullable=False)
    comment = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(20), default='Pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user = db.relationship('User', backref='hall_reviews', lazy=True)

class State(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    districts = db.relationship('District', backref='state', lazy=True)

class District(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    state_id = db.Column(db.Integer, db.ForeignKey('state.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    mandals = db.relationship('Mandal', backref='district', lazy=True)

class Mandal(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    district_id = db.Column(db.Integer, db.ForeignKey('district.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    halls = db.relationship('Hall', backref='mandal', lazy=True)

class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    hall_id = db.Column(db.Integer, db.ForeignKey('hall.id'), nullable=False)
    booking_date = db.Column(db.String(50), nullable=False)
    status = db.Column(db.String(20), default='Pending')
    catering_id = db.Column(db.Integer, db.ForeignKey('catering.id'), nullable=True)
    decoration_id = db.Column(db.Integer, db.ForeignKey('decoration.id'), nullable=True)

class Catering(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    menu_type = db.Column(db.String(20), default='veg')
    price = db.Column(db.Float, nullable=False)
    description = db.Column(db.Text, nullable=True)
    features = db.Column(db.Text, nullable=True)
    image = db.Column(db.String(200), nullable=True)
    average_rating = db.Column(db.Float, default=0.0)

class Event(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(200), nullable=False)
    event_type = db.Column(db.String(50), nullable=False)
    date = db.Column(db.String(50), nullable=False)
    time = db.Column(db.String(50), nullable=True)
    location = db.Column(db.String(200), nullable=True)
    guest_count = db.Column(db.Integer, default=0)
    budget = db.Column(db.Float, default=0.0)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Decoration(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)
    image = db.Column(db.String(200), nullable=True)
    average_rating = db.Column(db.Float, default=0.0)

class Vendor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    owner_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    price = db.Column(db.Float, nullable=False)
    description = db.Column(db.Text, nullable=False)
    image = db.Column(db.String(200), nullable=True)
    approved = db.Column(db.Boolean, default=False)
    contact_number = db.Column(db.String(20), nullable=True)
    email = db.Column(db.String(100), nullable=True)
    reviews = db.relationship('VendorReview', backref='vendor', lazy=True)
    bookings = db.relationship('VendorBooking', backref='vendor', lazy=True)

class VendorReview(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    vendor_id = db.Column(db.Integer, db.ForeignKey('vendor.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    rating = db.Column(db.Integer, nullable=False)
    comment = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(20), default='Pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user = db.relationship('User', backref='vendor_reviews', lazy=True)

class VendorBooking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    vendor_id = db.Column(db.Integer, db.ForeignKey('vendor.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    booking_date = db.Column(db.String(50), nullable=False)
    status = db.Column(db.String(20), default='Confirmed')
    customer = db.relationship('User', backref='vendor_bookings', lazy=True)

# --- UTILS ---
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def format_currency_short(num):
    if not num: return "0"
    if num >= 100000: return f"{num/100000:.1f}L".replace('.0L', 'L')
    elif num >= 1000: return f"{num/1000:.0f}K"
    return f"{int(num):,}"

@app.template_filter('format_currency_short')
def format_currency_short_filter(num):
    return format_currency_short(num)

@app.context_processor
def inject_globals():
    return dict(format_currency_short=format_currency_short)

def redirect_dashboard(role):
    if role == 'admin': return redirect(url_for('admin_dashboard'))
    elif role == 'owner': return redirect(url_for('owner_dashboard'))
    elif role == 'vendor': return redirect(url_for('vendor_dashboard'))
    else: return redirect(url_for('customer_dashboard'))

# --- ROUTES ---

@app.route('/')
def index():
    halls = Hall.query.filter_by(approved=True).limit(6).all()
    vendors = Vendor.query.filter_by(approved=True).limit(6).all()
    return render_template('index.html', halls=halls, vendors=vendors)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated: return redirect_dashboard(current_user.role)
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect_dashboard(user.role)
        flash('Login failed. Check details.', 'danger')
    return render_template('auth/login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name, email, pwd, role = request.form.get('name'), request.form.get('email'), request.form.get('password'), request.form.get('role')
        if User.query.filter_by(email=email).first():
            flash('Email already exists.', 'danger')
            return redirect(url_for('register'))
        new_u = User(name=name, email=email, password=generate_password_hash(pwd, method='pbkdf2:sha256'), role=role)
        db.session.add(new_u)
        db.session.commit()
        flash('Registration successful!', 'success')
        return redirect(url_for('login'))
    return render_template('auth/register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

# --- DASHBOARDS ---

@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    if current_user.role != 'admin': return redirect(url_for('index'))
    return render_template('admin/dashboard.html')

@app.route('/owner/dashboard')
@login_required
def owner_dashboard():
    if current_user.role != 'owner': return redirect(url_for('index'))
    return render_template('owner/dashboard.html')

@app.route('/customer/dashboard')
@login_required
def customer_dashboard():
    if current_user.role != 'customer': return redirect(url_for('index'))
    return render_template('customer/dashboard.html')

@app.route('/vendor/dashboard')
@login_required
def vendor_dashboard():
    if current_user.role != 'vendor': return redirect(url_for('index'))
    return render_template('vendor/dashboard.html')

# --- DATA VIEW ROUTES ---

@app.route('/halls')
def view_halls():
    halls = Hall.query.filter_by(approved=True).all()
    return render_template('customer/halls.html', halls=halls)

@app.route('/hall/<int:hall_id>')
def hall_details(hall_id):
    hall = Hall.query.get_or_404(hall_id)
    return render_template('customer/hall-details.html', hall=hall)

@app.route('/vendors')
def view_vendors():
    cat = request.args.get('category')
    if cat:
        vendors = Vendor.query.filter_by(approved=True, category=cat).all()
    else:
        vendors = Vendor.query.filter_by(approved=True).all()
    return render_template('customer/vendors.html', vendors=vendors)

@app.route('/catering')
def generic_catering():
    return render_template('customer/catering.html')

@app.route('/decoration')
def generic_decoration():
    return render_template('customer/decoration.html')

@app.route('/my-events')
@login_required
def my_events():
    return render_template('customer/dashboard.html')

@app.route('/admin/vendors')
@login_required
def manage_vendors():
    if current_user.role != 'admin': return redirect(url_for('index'))
    vendors = Vendor.query.all()
    return render_template('admin/vendors.html', vendors=vendors)

if __name__ == '__main__':
    log_file = os.path.join(BASE_DIR, "PERSISTENT_LOG.txt")
    with open(log_file, "w") as f:
        f.write(f"--- STARTUP AT {datetime.now()} ---\n")
    
    def log(msg):
        print(msg)
        with open(log_file, "a") as f:
            f.write(f"[{datetime.now()}] {msg}\n")

    try:
        log("Initializing database...")
        with app.app_context():
            db.create_all()
            if not User.query.filter_by(role='admin').first():
                db.session.add(User(name='Admin', email='admin@example.com', password=generate_password_hash('admin123', method='pbkdf2:sha256'), role='admin'))
                db.session.commit()
                log("Default admin created.")
        
        log("Attempting to start Flask on http://127.0.0.1:5000")
        app.run(debug=True, port=5000, host='127.0.0.1')
    except Exception as e:
        log(f"CRITICAL ERROR DURING STARTUP: {e}")
        log(traceback.format_exc())
