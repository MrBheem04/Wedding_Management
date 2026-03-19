from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from flask_login import login_user, logout_user, current_user, login_required
from werkzeug.security import generate_password_hash, check_password_hash
from wedding_v2.models import db, User
from Crypto.Cipher import PKCS1_v1_5
import base64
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
