from flask import Blueprint, render_template
customer_bp = Blueprint('customer', __name__, url_prefix='/customer')
@customer_bp.route('/dashboard')
def dashboard():
    return render_template('customer/dashboard.html')
