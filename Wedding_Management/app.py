from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import os
import random
from datetime import datetime

# --- Cryptography Imports ---
from Crypto.PublicKey import RSA
from Crypto.Cipher import PKCS1_v1_5
import base64

# Initialize app and database
app = Flask(__name__)
app.config['SECRET_KEY'] = 'supersecretkey'
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:Bheem%406727@localhost:3306/wedding_event_management'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max upload setup

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.init_app(app)

# Ensure upload directories exist
os.makedirs(os.path.join(app.root_path, app.config['UPLOAD_FOLDER'], 'halls'), exist_ok=True)
os.makedirs(os.path.join(app.root_path, app.config['UPLOAD_FOLDER'], 'users'), exist_ok=True)
os.makedirs(os.path.join(app.root_path, app.config['UPLOAD_FOLDER'], 'decorations'), exist_ok=True)

# Generate RSA Key Pair for E2EE Login
rsa_key = RSA.generate(2048)
app.config['RSA_PRIVATE_KEY'] = rsa_key
app.config['RSA_PUBLIC_KEY'] = rsa_key.publickey().export_key().decode('utf-8')

# ----------------- MODELS -----------------

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), nullable=False) # 'admin', 'owner', 'customer'
    profile_image = db.Column(db.String(200), default='default.png')
    halls = db.relationship('Hall', backref='owner', lazy=True)
    bookings = db.relationship('Booking', backref='customer', lazy=True)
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
    bookings = db.relationship('Booking', backref='hall', lazy=True)

class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    hall_id = db.Column(db.Integer, db.ForeignKey('hall.id'), nullable=False)
    booking_date = db.Column(db.String(50), nullable=False)
    status = db.Column(db.String(20), default='Pending') # Pending, Confirmed, Cancelled
    catering_id = db.Column(db.Integer, db.ForeignKey('catering.id'), nullable=True)
    decoration_id = db.Column(db.Integer, db.ForeignKey('decoration.id'), nullable=True)

    @property
    def formatted_date(self):
        try:
            d = datetime.strptime(self.booking_date, '%Y-%m-%d')
            return d.strftime('%d %b, %Y')
        except ValueError:
            return self.booking_date

class Catering(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    menu_type = db.Column(db.String(20), default='veg') # 'veg' or 'non-veg'
    price = db.Column(db.Float, nullable=False)
    description = db.Column(db.Text, nullable=True)
    features = db.Column(db.Text, nullable=True)
    image = db.Column(db.String(200), nullable=True)
    bookings = db.relationship('Booking', backref='catering', lazy=True)

class Decoration(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    subtitle = db.Column(db.String(200), nullable=True)
    price = db.Column(db.Float, nullable=False)
    features = db.Column(db.Text, nullable=True) # Stored as clear text separated by newlines
    image = db.Column(db.String(200), nullable=True)
    is_popular = db.Column(db.Boolean, default=False)
    bookings = db.relationship('Booking', backref='decoration', lazy=True)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.context_processor
def inject_notifications():
    if current_user.is_authenticated:
        unread_count = Notification.query.filter_by(user_id=current_user.id, is_read=False).count()
        return dict(unread_notifications_count=unread_count)
    return dict(unread_notifications_count=0)

# ----------------- ROUTES -----------------

@app.route('/')
def index():
    return render_template('index.html')

# --- AUTH ROUTES ---
@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect_dashboard(current_user.role)
    
    if request.method == 'POST':
        email = request.form.get('email')
        encrypted_password = request.form.get('password')
        remember = True if request.form.get('remember') else False
        
        # Decrypt password
        try:
            cipher = PKCS1_v1_5.new(app.config['RSA_PRIVATE_KEY'])
            decrypted_password = cipher.decrypt(base64.b64decode(encrypted_password), None).decode('utf-8')
        except Exception as e:
            # Fallback for standard plaintext login if JS encryption fails or isn't used
            decrypted_password = encrypted_password

        user = User.query.filter_by(email=email).first()
        
        if user and check_password_hash(user.password, decrypted_password):
            login_user(user, remember=remember)
            flash('Logged in successfully!', 'success')
            return redirect_dashboard(user.role)
        else:
            flash('Login failed. Check your email and password.', 'danger')
            
    return render_template('auth/login.html', public_key=app.config['RSA_PUBLIC_KEY'])

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect_dashboard(current_user.role)
        
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        role = request.form.get('role')
        
        # Verify unique email
        user = User.query.filter_by(email=email).first()
        if user:
            flash('Email address already exists', 'danger')
            return redirect(url_for('register'))
            
        new_user = User(
            name=name,
            email=email,
            password=generate_password_hash(password, method='pbkdf2:sha256'),
            role=role
        )
        db.session.add(new_user)
        db.session.commit()
        
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
        
    return render_template('auth/register.html')

@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if current_user.is_authenticated:
        return redirect_dashboard(current_user.role)
        
    if request.method == 'POST':
        email = request.form.get('email')
        user = User.query.filter_by(email=email).first()
        if user:
            # Generate a 6-digit OTP
            otp = str(random.randint(100000, 999999))
            session['reset_otp'] = otp
            session['reset_email'] = email
            
            # TODO: In a real app, send this via email.
            print(f">>> [DEMO] Password Reset OTP for {email}: {otp}")
            flash('An OTP has been sent to your email address (check console for demo).', 'info')
            
            return redirect(url_for('reset_verify'))
        else:
            flash('No account found with that email address.', 'danger')
            
    return render_template('auth/forgot-password.html')

@app.route('/reset-verify', methods=['GET', 'POST'])
def reset_verify():
    if current_user.is_authenticated:
        return redirect_dashboard(current_user.role)
        
    if 'reset_email' not in session:
        return redirect(url_for('forgot_password'))
        
    if request.method == 'POST':
        entered_otp = request.form.get('otp')
        if entered_otp == session.get('reset_otp'):
            return redirect(url_for('set_new_password'))
        else:
            flash('Invalid OTP code. Please try again.', 'danger')
            
    return render_template('auth/verify-otp.html', action='reset')

@app.route('/set-new-password', methods=['GET', 'POST'])
def set_new_password():
    if current_user.is_authenticated:
        return redirect_dashboard(current_user.role)
        
    email = session.get('reset_email')
    if not email or 'reset_otp' not in session:
        return redirect(url_for('forgot_password'))
        
    if request.method == 'POST':
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        if password != confirm_password:
            flash('Passwords do not match.', 'danger')
            return render_template('auth/reset-password.html')
            
        user = User.query.filter_by(email=email).first()
        if user:
            user.password = generate_password_hash(password, method='pbkdf2:sha256')
            db.session.commit()
            
            # Clear session
            session.pop('reset_otp', None)
            session.pop('reset_email', None)
            
            flash('Password reset successful! You can now log in.', 'success')
            return redirect(url_for('login'))
            
    return render_template('auth/reset-password.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

def redirect_dashboard(role):
    if role == 'admin':
        return redirect(url_for('admin_dashboard'))
    elif role == 'owner':
        return redirect(url_for('owner_dashboard'))
    else:
        return redirect(url_for('customer_dashboard'))

# --- ADMIN ROUTES ---
@app.route('/admin')
@login_required
def admin_dashboard():
    if current_user.role != 'admin':
        return redirect(url_for('index'))
    stats = {
        'customers': User.query.filter_by(role='customer').count(),
        'owners': User.query.filter_by(role='owner').count(),
        'halls': Hall.query.count(),
        'bookings': Booking.query.count()
    }
    customers = User.query.filter_by(role='customer').order_by(User.id.desc()).limit(10).all()
    owners = User.query.filter_by(role='owner').order_by(User.id.desc()).limit(10).all()
    bookings = Booking.query.order_by(Booking.id.desc()).limit(10).all()
    
    # Chart Data: Most Booked Halls
    hall_booking_counts = db.session.query(
        Hall.name, db.func.count(Booking.id)
    ).outerjoin(Booking, Hall.id == Booking.hall_id).group_by(Hall.id).order_by(db.func.count(Booking.id).desc()).limit(5).all()
    
    chart_labels = [h[0] for h in hall_booking_counts]
    chart_data = [h[1] for h in hall_booking_counts]

    # Chart Data: Most Booked Catering
    catering_booking_counts = db.session.query(
        Catering.name, db.func.count(Booking.id)
    ).outerjoin(Booking, Catering.id == Booking.catering_id).group_by(Catering.id).order_by(db.func.count(Booking.id).desc()).limit(5).all()
    
    catering_chart_labels = [c[0] for c in catering_booking_counts]
    catering_chart_data = [c[1] for c in catering_booking_counts]

    # Chart Data: Most Booked Decoration
    decoration_booking_counts = db.session.query(
        Decoration.name, db.func.count(Booking.id)
    ).outerjoin(Booking, Decoration.id == Booking.decoration_id).group_by(Decoration.id).order_by(db.func.count(Booking.id).desc()).limit(5).all()
    
    decoration_chart_labels = [d[0] for d in decoration_booking_counts]
    decoration_chart_data = [d[1] for d in decoration_booking_counts]
    
    return render_template('admin/dashboard.html', stats=stats, customers=customers, owners=owners, bookings=bookings, chart_labels=chart_labels, chart_data=chart_data, catering_chart_labels=catering_chart_labels, catering_chart_data=catering_chart_data, decoration_chart_labels=decoration_chart_labels, decoration_chart_data=decoration_chart_data)

@app.route('/admin/customers')
@login_required
def manage_customers():
    if current_user.role != 'admin': return redirect(url_for('index'))
    customers = User.query.filter_by(role='customer').all()
    return render_template('admin/customers.html', customers=customers)

@app.route('/admin/hall-owners')
@login_required
def manage_hall_owners():
    if current_user.role != 'admin': return redirect(url_for('index'))
    owners = User.query.filter_by(role='owner').all()
    return render_template('admin/hall-owners.html', owners=owners)

@app.route('/admin/approve-halls')
@login_required
def approve_halls():
    if current_user.role != 'admin': return redirect(url_for('index'))
    pending_halls = Hall.query.filter_by(approved=False).all()
    return render_template('admin/approve-halls.html', halls=pending_halls)

@app.route('/admin/approve-hall/<int:hall_id>')
@login_required
def approve_hall_action(hall_id):
    if current_user.role != 'admin': return redirect(url_for('index'))
    hall = Hall.query.get_or_404(hall_id)
    hall.approved = True
    
    # Notify Owner
    notif = Notification(
        user_id=hall.owner_id,
        message=f"Your hall '{hall.name}' has been approved by the admin and is now visible to customers!",
        link=url_for('my_halls')
    )
    db.session.add(notif)
    
    db.session.commit()
    flash(f'Hall {hall.name} approved!', 'success')
    return redirect(url_for('approve_halls'))

@app.route('/admin/reject-hall/<int:hall_id>')
@login_required
def reject_hall_action(hall_id):
    if current_user.role != 'admin': return redirect(url_for('index'))
    owner_id = hall.owner_id
    hall_name = hall.name
    db.session.delete(hall)
    
    # Notify Owner
    notif = Notification(
        user_id=owner_id,
        message=f"Your hall '{hall_name}' has been rejected by the admin."
    )
    db.session.add(notif)
    
    db.session.commit()
    flash(f'Hall {hall.name} rejected and deleted!', 'info')
    return redirect(url_for('approve_halls'))

@app.route('/admin/halls')
@login_required
def admin_halls():
    if current_user.role != 'admin': return redirect(url_for('index'))
    halls = Hall.query.all()
    return render_template('admin/halls.html', halls=halls)

@app.route('/admin/delete-hall/<int:hall_id>', methods=['POST'])
@login_required
def delete_hall_action(hall_id):
    if current_user.role != 'admin': return redirect(url_for('index'))
    hall = Hall.query.get_or_404(hall_id)
    hall_name = hall.name
    owner_id = hall.owner_id
    
    # Delete associated bookings to avoid foreign key constraints violations
    Booking.query.filter_by(hall_id=hall_id).delete()
    
    db.session.delete(hall)
    
    # Notify Owner
    notif = Notification(
        user_id=owner_id,
        message=f"Your hall '{hall_name}' has been deleted by the admin."
    )
    db.session.add(notif)
    
    db.session.commit()
    flash(f"Hall '{hall_name}' has been deleted!", 'success')
    return redirect(url_for('admin_halls'))

@app.route('/admin/caterings')
@login_required
def admin_caterings():
    if current_user.role != 'admin': return redirect(url_for('index'))
    caterings = Catering.query.all()
    return render_template('admin/caterings.html', caterings=caterings)

@app.route('/admin/decorations')
@login_required
def admin_decorations():
    if current_user.role != 'admin': return redirect(url_for('index'))
    decorations = Decoration.query.all()
    return render_template('admin/decorations.html', decorations=decorations)

# --- OWNER ROUTES ---
@app.route('/owner')
@login_required
def owner_dashboard():
    if current_user.role != 'owner': return redirect(url_for('index'))
    halls = Hall.query.filter_by(owner_id=current_user.id).all()
    hall_ids = [h.id for h in halls]
    bookings = Booking.query.filter(Booking.hall_id.in_(hall_ids)).all() if hall_ids else []
    return render_template('owner/dashboard.html', halls=halls, bookings=bookings)

@app.route('/owner/add-hall', methods=['GET', 'POST'])
@login_required
def add_hall():
    if current_user.role != 'owner': return redirect(url_for('index'))
    if request.method == 'POST':
        name = request.form.get('name')
        price = request.form.get('price')
        capacity = request.form.get('capacity')
        description = request.form.get('description')
        
        image_file = request.files.get('image')
        filename = ''
        if image_file:
            filename = secure_filename(image_file.filename)
            filename = f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{filename}"
            image_file.save(os.path.join(app.root_path, app.config['UPLOAD_FOLDER'], 'halls', filename))
            
        new_hall = Hall(
            owner_id=current_user.id,
            name=name,
            price=price,
            capacity=capacity,
            description=description,
            image=filename,
            approved=False
        )
        db.session.add(new_hall)
        db.session.commit()
        flash('Hall submitted for admin approval.', 'success')
        return redirect(url_for('my_halls'))
        
    return render_template('owner/add-hall.html')

@app.route('/owner/my-halls')
@login_required
def my_halls():
    if current_user.role != 'owner': return redirect(url_for('index'))
    halls = Hall.query.filter_by(owner_id=current_user.id).all()
    return render_template('owner/my-halls.html', halls=halls)

# --- CUSTOMER ROUTES ---
@app.route('/customer')
@login_required
def customer_dashboard():
    if current_user.role != 'customer': return redirect(url_for('index'))
    return redirect(url_for('my_bookings'))

@app.route('/customer/halls')
@login_required
def view_halls():
    if current_user.role != 'customer': return redirect(url_for('index'))
    halls = Hall.query.filter_by(approved=True).all()
    return render_template('customer/halls.html', halls=halls)

@app.route('/customer/hall/<int:hall_id>', methods=['GET', 'POST'])
@login_required
def hall_details(hall_id):
    if current_user.role != 'customer': return redirect(url_for('index'))
    hall = Hall.query.get_or_404(hall_id)
    caterings = Catering.query.all()
    decorations = Decoration.query.all()
    
    selected_catering_id = session.get('selected_catering_id')
    selected_catering = None
    if selected_catering_id:
        selected_catering = Catering.query.get(selected_catering_id)
        
    selected_decoration_id = session.get('selected_decoration_id')
    selected_decoration = None
    if selected_decoration_id:
        selected_decoration = Decoration.query.get(selected_decoration_id)
    
    if request.method == 'POST':
        booking_date = request.form.get('booking_date')
        
        # We can pull catering_id from form or session
        catering_id = request.form.get('catering_id') or session.get('selected_catering_id')
        decoration_id = request.form.get('decoration_id') or session.get('selected_decoration_id')
        
        existing = Booking.query.filter_by(hall_id=hall_id, booking_date=booking_date).first()
        if existing and existing.status != 'Cancelled':
            flash('Hall is already booked on this date. Please select another date.', 'danger')
            return redirect(url_for('hall_details', hall_id=hall_id))
            
        new_booking = Booking(
            user_id=current_user.id,
            hall_id=hall_id,
            booking_date=booking_date,
            catering_id=catering_id if catering_id else None,
            decoration_id=decoration_id if decoration_id else None,
            status='Pending'
        )
        db.session.add(new_booking)
        
        # Notify Owner
        notif = Notification(
            user_id=hall.owner_id,
            message=f"A new booking ({booking_date}) has been placed for '{hall.name}' and is pending payment.",
            link=url_for('owner_dashboard')
        )
        db.session.add(notif)
        
        db.session.commit()
        
        # Clear transient selection from session
        session.pop('selected_catering_id', None)
        session.pop('selected_decoration_id', None)
        
        flash('Booking setup created! Proceeding to payment.', 'success')
        return redirect(url_for('payment_page', booking_id=new_booking.id))
        
    return render_template('customer/hall-details.html', hall=hall, caterings=caterings, decorations=decorations, selected_catering=selected_catering, selected_decoration=selected_decoration)

@app.route('/customer/catering')
@login_required
def generic_catering():
    if current_user.role != 'customer': return redirect(url_for('index'))
    caterings = Catering.query.all()
    return render_template('customer/catering.html', caterings=caterings)

@app.route('/customer/catering/select', methods=['POST'])
@login_required
def submit_catering_selection():
    if current_user.role != 'customer': return redirect(url_for('index'))
    
    hall_id = request.form.get('hall_id')
    catering_id = request.form.get('catering_id')
    
    if catering_id:
        session['selected_catering_id'] = int(catering_id)
        
    if hall_id:
        flash('Catering package selected!', 'success')
        return redirect(url_for('hall_details', hall_id=hall_id))
    
    flash('Catering package saved to your booking! Please select a venue to complete your reservation.', 'info')
    return redirect(url_for('view_halls'))

@app.route('/customer/decoration')
@login_required
def generic_decoration():
    if current_user.role != 'customer': return redirect(url_for('index'))
    decorations = Decoration.query.all()
    return render_template('customer/decoration.html', decorations=decorations)

@app.route('/customer/decoration/select', methods=['POST'])
@login_required
def submit_decoration_selection():
    if current_user.role != 'customer': return redirect(url_for('index'))
    
    hall_id = request.form.get('hall_id')
    decoration_id = request.form.get('decoration_id')
    
    if decoration_id:
        session['selected_decoration_id'] = int(decoration_id)
        
    if hall_id:
        flash('Decoration package selected!', 'success')
        return redirect(url_for('hall_details', hall_id=hall_id))
        
    flash('Decoration theme saved to your booking! Please select a venue to complete your reservation.', 'info')
    return redirect(url_for('view_halls'))

@app.route('/customer/payment/<int:booking_id>')
@login_required
def payment_page(booking_id):
    if current_user.role != 'customer': return redirect(url_for('index'))
    booking = Booking.query.filter_by(id=booking_id, user_id=current_user.id).first_or_404()
    
    # Calculate Total
    total_amount = booking.hall.price
    if booking.catering:
        total_amount += booking.catering.price * 200
    if booking.decoration:
        total_amount += booking.decoration.price
        
    return render_template('customer/payment.html', booking=booking, total_amount=total_amount)

@app.route('/customer/payment/process/<int:booking_id>', methods=['POST'])
@login_required
def process_payment(booking_id):
    if current_user.role != 'customer': return redirect(url_for('index'))
    booking = Booking.query.filter_by(id=booking_id, user_id=current_user.id).first_or_404()
    
    if booking.status == 'Pending':
        booking.status = 'Confirmed'
        
        # Notify Customer
        notif_cust = Notification(
            user_id=booking.user_id,
            message=f"Payment successful! Your booking for '{booking.hall.name}' on {booking.formatted_date} is now Confirmed.",
            link=url_for('booking_details', booking_id=booking.id)
        )
        db.session.add(notif_cust)
        
        # Notify Owner
        notif_owner = Notification(
            user_id=booking.hall.owner_id,
            message=f"Payment received! A booking for '{booking.hall.name}' on {booking.formatted_date} has been Confirmed.",
            link=url_for('owner_dashboard')
        )
        db.session.add(notif_owner)
        
        db.session.commit()
        flash('Payment successful! Your booking is now confirmed.', 'success')
        
    return redirect(url_for('booking_details', booking_id=booking.id))

@app.route('/notifications')
@login_required
def view_notifications():
    notifications = Notification.query.filter_by(user_id=current_user.id).order_by(Notification.created_at.desc()).all()
    return render_template('shared/notifications.html', notifications=notifications)

@app.route('/notifications/read/<int:notif_id>')
@login_required
def read_notification(notif_id):
    notif = Notification.query.filter_by(id=notif_id, user_id=current_user.id).first_or_404()
    notif.is_read = True
    db.session.commit()
    if notif.link:
        return redirect(notif.link)
    return redirect(url_for('view_notifications'))

@app.route('/notifications/read_all', methods=['POST'])
@login_required
def read_all_notifications():
    notifications = Notification.query.filter_by(user_id=current_user.id, is_read=False).all()
    for n in notifications:
        n.is_read = True
    db.session.commit()
    flash('All notifications marked as read', 'success')
    return redirect(url_for('view_notifications'))

def format_currency_short(num):
    if num >= 100000:
        return f"{num/100000:.1f}L".replace('.0L', 'L')
    elif num >= 1000:
        return f"{num/1000:.0f}K"
    return f"{int(num):,}"

@app.route('/customer/my-bookings')
@login_required
def my_bookings():
    if current_user.role != 'customer': return redirect(url_for('index'))
    bookings = Booking.query.filter_by(user_id=current_user.id).order_by(Booking.id.desc()).all()
    today = datetime.now().strftime('%Y-%m-%d')
    
    upcoming_count = 0
    completed_count = 0
    total_spent = 0
    
    for b in bookings:
        if b.status != 'Cancelled':
            if b.booking_date >= today:
                upcoming_count += 1
            else:
                completed_count += 1
                
            spent = b.hall.price
            if b.catering:
                spent += b.catering.price * 200 # Assume 200 guests default
            if b.decoration:
                spent += b.decoration.price
            total_spent += spent
                
    total_saved = total_spent * 0.05

    stats = {
        'upcoming': upcoming_count,
        'completed': completed_count,
        'spent': format_currency_short(total_spent),
        'saved': format_currency_short(total_saved)
    }

    return render_template('customer/dashboard.html', bookings=bookings, today=today, stats=stats)

@app.route('/customer/booking/<int:booking_id>')
@login_required
def booking_details(booking_id):
    if current_user.role != 'customer': return redirect(url_for('index'))
    booking = Booking.query.filter_by(id=booking_id, user_id=current_user.id).first_or_404()
    return render_template('customer/booking-details.html', booking=booking)

@app.route('/customer/booking/<int:booking_id>/cancel', methods=['POST'])
@login_required
def cancel_booking(booking_id):
    if current_user.role != 'customer': return redirect(url_for('index'))
    booking = Booking.query.filter_by(id=booking_id, user_id=current_user.id).first_or_404()
    
    if booking.status in ['Pending', 'Confirmed']:
        booking.status = 'Cancelled'
        db.session.commit()
        flash('Booking cancelled successfully.', 'success')
    else:
        flash('Booking cannot be cancelled.', 'danger')
        
    return redirect(url_for('my_bookings'))

@app.route('/customer/edit-profile', methods=['GET', 'POST'])
@login_required
def edit_profile():
    if current_user.role != 'customer': return redirect(url_for('index'))
    
    if request.method == 'POST':
        name = request.form.get('name')
        current_user.name = name
        
        image_file = request.files.get('profile_image')
        if image_file:
            filename = secure_filename(image_file.filename)
            filename = f"{current_user.id}_{datetime.now().strftime('%Y%m%d%H%M%S')}_{filename}"
            image_file.save(os.path.join(app.root_path, app.config['UPLOAD_FOLDER'], 'users', filename))
            current_user.profile_image = filename
            
        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('customer_dashboard'))
        
    return render_template('customer/edit-profile.html')

@app.route('/customer/support')
@login_required
def support_page():
    if current_user.role != 'customer': return redirect(url_for('index'))
    return render_template('customer/help-support.html')

def setup_db():
    with app.app_context():
        # Create all tables safely (won't overwrite if they exist)
        db.create_all()
        
        # Seed Admin if no users exist
        if not User.query.filter_by(email='admin@smartwedding.com').first():
            # Create user based on screenshots
            customer = User(name='Rahul Sharma', email='rahul.sharma@email.com', password=generate_password_hash('password123', method='pbkdf2:sha256'), role='customer', profile_image='rs_avatar.png')
            admin = User(name='Admin', email='admin@smartwedding.com', password=generate_password_hash('admin', method='pbkdf2:sha256'), role='admin')
            owner = User(name='Hall Owner', email='owner@smartwedding.com', password=generate_password_hash('owner', method='pbkdf2:sha256'), role='owner')
            db.session.add_all([customer, admin, owner])
            db.session.commit()
            
            # Seed Hall
            h1 = Hall(owner_id=owner.id, name='Rudra Banquet Hall & Outdoor Catering', location='Andheri West, Mumbai', price=150000.0, capacity=1000, description='Luxurious grand ballroom and event space.', image='https://res.cloudinary.com/djjbplhl2/image/upload/v1769517069/the-grand-ballroom-banquet_ung6gx.jpg', approved=True)
            h2 = Hall(owner_id=owner.id, name='Kailash Party Plot', location='Waghodia Road', price=80000.0, capacity=2000, description='Beautiful outdoor function venue for large events.', image='https://res.cloudinary.com/djjbplhl2/image/upload/v1769592003/canon-eos-5d-mark-ii048_15_207877-1553838126_klcclj.webp', approved=True)
            h3 = Hall(owner_id=owner.id, name='Radhika Bhuvan', location='City Center', price=120000.0, capacity=800, description='Popular banquet hall with elegant traditional architecture.', image='https://res.cloudinary.com/djjbplhl2/image/upload/v1769597228/20251124SpinningLeafByWedgewoodWeddings23_dkaid7.avif', approved=True)
            db.session.add_all([h1, h2, h3])
            db.session.commit()

            # Seed Catering
            # VEG
            c1 = Catering(name='Silver Package', menu_type='veg', price=450.0, description='A delightful vegetarian spread with essential dishes', features="Welcome Drink\n2 Main Course\nJeera Rice\n2 Desserts\n2 Starters\nDal Tadka\nNaan & Roti\nPapad & Pickle", image='https://images.unsplash.com/photo-1548943487-a2e4e43b4852?w=800&q=80')
            c2 = Catering(name='Gold Package', menu_type='veg', price=750.0, description='Premium vegetarian menu with a wide variety', features="2 Welcome Drinks\nLive Chaat Counter\nDal Makhani\nVariety of Breads\nIce Cream Counter\n4 Starters\n4 Main Course\nPulao & Biryani\n4 Desserts\nPaan Counter", image='https://images.unsplash.com/photo-1555243896-c709bfa0b564?w=800&q=80')
            c3 = Catering(name='Platinum Package', menu_type='veg', price=1200.0, description='Royal vegetarian feast with live counters', features="3 Welcome Drinks\nLive Chaat & Pasta Counter\nExotic Dal Options\nAssorted Breads\nLive Dessert Counter\nFruit & Salad Bar\n6 Starters\n6 Main Course\nMultiple Rice Varieties\n6 Desserts\nPremium Paan Counter", image='https://images.unsplash.com/photo-1555244162-803834f70033?w=800&q=80')
            # NON-VEG
            c4 = Catering(name='Silver Package', menu_type='non-veg', price=550.0, description='Classic non-vegetarian menu essentials', features="Welcome Drink\n2 Veg + 1 Non-Veg Main Course\nJeera Rice\n2 Desserts\n2 Veg + 2 Non-Veg Starters\nChicken Curry\nNaan & Roti", image='https://images.unsplash.com/photo-1548943487-a2e4e43b4852?w=800&q=80')
            c5 = Catering(name='Gold Package', menu_type='non-veg', price=950.0, description='Premium non-veg spread with variety', features="2 Welcome Drinks\nLive Kebab Counter\nMutton Curry\nVariety of Breads\nIce Cream Counter\n3 Veg + 3 Non-Veg Starters\n3 Veg + 2 Non-Veg Main\nChicken Biryani\n4 Desserts", image='https://images.unsplash.com/photo-1555243896-c709bfa0b564?w=800&q=80')
            c6 = Catering(name='Platinum Package', menu_type='non-veg', price=1500.0, description='Royal non-veg feast with live counters', features="3 Welcome Drinks\nLive Grill Counter\nMutton Biryani\nAssorted Breads\nLive Dessert Counter\n4 Veg + 3 Non-Veg Main\nPrawns & Fish Options\n6 Premium Desserts\nFruit & Salad Bar", image='https://images.unsplash.com/photo-1555244162-803834f70033?w=800&q=80')
            db.session.add_all([c1, c2, c3, c4, c5, c6])
            
            # Seed Decoration matching the screenshot
            d1 = Decoration(
                name='Essential Elegance', 
                subtitle='Beautiful basics for intimate celebrations',
                price=75000.0,
                image='https://res.cloudinary.com/djjbplhl2/image/upload/v1769763940/Sindhu-Nikhilesh-Wedding-Banner_xo74jb.jpg',
                features="Stage backdrop with drapes\nBasic floral arrangements\nEntrance gate decoration\n50 table centerpieces\nBasic lighting setup\nChair covers (white/cream)",
                is_popular=False
            )
            d2 = Decoration(
                name='Royal Romance', 
                subtitle='Premium décor for a grand celebration',
                price=175000.0,
                image='https://res.cloudinary.com/djjbplhl2/image/upload/v1769763940/Rajarajan-Vaishnavi-Confluence-Mahabalipuram-Reception-Indoor-Decor-Chola-theme-1536x880_lkea8e.jpg',
                features="Designer stage with mandap\nPremium floral arrangements\nElaborate entrance décor\n100 designer centerpieces\nProfessional lighting design\nPremium chair décor\nAisle decoration\nPhoto booth setup\nWelcome signage",
                is_popular=True
            )
            d3 = Decoration(
                name='Majestic Dreams', 
                subtitle='Luxurious theme-based transformation',
                price=350000.0,
                image='https://res.cloudinary.com/djjbplhl2/image/upload/v1769764436/118280-royal-indian-wedding-theme-weddingsby-bhawnacharan-327466412-1253767488547011-534458522900088162-n_ipnnkv.webp',
                features="Custom themed stage design\nExotic flower imports\nGrand entrance installation\n150+ luxury centerpieces\nCinematic lighting design\nDesigner furniture\nComplete venue transformation\nMultiple photo zones\nLED installations\nHanging installations\nDedicated décor manager",
                is_popular=False
            )
            db.session.add_all([d1, d2, d3])
            db.session.commit()

if __name__ == '__main__':
    setup_db()
    app.run(debug=True)
