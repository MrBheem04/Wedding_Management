from flask import Blueprint, render_template
vendor_bp = Blueprint('vendor', __name__, url_prefix='/vendor')
@vendor_bp.route('/dashboard')
def dashboard():
    return render_template('vendor/dashboard.html')
