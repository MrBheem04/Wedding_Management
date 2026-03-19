from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from flask_login import login_user, logout_user, current_user, login_required
from werkzeug.security import generate_password_hash, check_password_hash
from app.models import db, User
try:
    from Crypto.Cipher import PKCS1_v1_5
    import base64
    CRYPTO_AVAILABLE = True
except ImportError:
    CRYPTO_AVAILABLE = False
import random

auth_bp = Blueprint('auth', __name__)

def redirect_dashboard(role):
    if role == 'admin':
        return redirect(url_for('admin.dashboard'))
    elif role == 'owner':
        return redirect(url_for('owner.dashboard'))
    elif role == 'vendor':
        return redirect(url_for('vendor.dashboard'))
    else:
        return redirect(url_for('customer.dashboard'))

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    from flask import current_app
    if current_user.is_authenticated:
        return redirect_dashboard(current_user.role)
    
    if request.method == 'POST':
        email = request.form.get('email')
        encrypted_password = request.form.get('password')
        remember = True if request.form.get('remember') else False
        
        decrypted_password = encrypted_password
        try:
            if 'RSA_PRIVATE_KEY' in current_app.config and encrypted_password and len(encrypted_password) > 20:
                cipher = PKCS1_v1_5.new(current_app.config['RSA_PRIVATE_KEY'])
                decoded = base64.b64decode(encrypted_password)
                decrypted = cipher.decrypt(decoded, None)
                if decrypted is not None:
                    decrypted_password = decrypted.decode('utf-8')
        except Exception as e:
            print(f"Decryption error or fallback: {e}")

        user = User.query.filter_by(email=email).first()
        
        if user and check_password_hash(user.password, decrypted_password):
            login_user(user, remember=remember)
            flash('Logged in successfully!', 'success')
            return redirect_dashboard(user.role)
        else:
            flash('Login failed. Check your email and password.', 'danger')
            
    return render_template('auth/login.html', public_key=current_app.config.get('RSA_PUBLIC_KEY') or "")

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect_dashboard(current_user.role)
        
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        role = request.form.get('role')
        
        user = User.query.filter_by(email=email).first()
        if user:
            flash('Email address already exists', 'danger')
            return redirect(url_for('auth.register'))
            
        new_user = User(
            name=name,
            email=email,
            password=generate_password_hash(password, method='pbkdf2:sha256'),
            role=role
        )
        db.session.add(new_user)
        db.session.commit()
        
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('auth.login'))
        
    return render_template('auth/register.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('main.index'))

@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if current_user.is_authenticated:
        return redirect_dashboard(current_user.role)
        
    if request.method == 'POST':
        email = request.form.get('email')
        user = User.query.filter_by(email=email).first()
        if user:
            otp = str(random.randint(100000, 999999))
            session['reset_otp'] = otp
            session['reset_email'] = email
            print(f">>> [DEMO] Password Reset OTP for {email}: {otp}")
            flash('An OTP has been sent to your email address (check console for demo).', 'info')
            return redirect(url_for('auth.reset_verify'))
        else:
            flash('No account found with that email address.', 'danger')
            
    return render_template('auth/forgot-password.html')

@auth_bp.route('/reset-verify', methods=['GET', 'POST'])
def reset_verify():
    if current_user.is_authenticated:
        return redirect_dashboard(current_user.role)
    if 'reset_email' not in session:
        return redirect(url_for('auth.forgot_password'))
    if request.method == 'POST':
        entered_otp = request.form.get('otp')
        if entered_otp == session.get('reset_otp'):
            return redirect(url_for('auth.set_new_password'))
        else:
            flash('Invalid OTP code. Please try again.', 'danger')
    return render_template('auth/verify-otp.html', action='reset')

@auth_bp.route('/set-new-password', methods=['GET', 'POST'])
def set_new_password():
    if current_user.is_authenticated:
        return redirect_dashboard(current_user.role)
    email = session.get('reset_email')
    if not email or 'reset_otp' not in session:
        return redirect(url_for('auth.forgot_password'))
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
            session.pop('reset_otp', None)
            session.pop('reset_email', None)
            flash('Password reset successful! You can now log in.', 'success')
            return redirect(url_for('auth.login'))
    return render_template('auth/reset-password.html')
