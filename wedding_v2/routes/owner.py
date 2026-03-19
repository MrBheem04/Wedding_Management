from flask import Blueprint, render_template
owner_bp = Blueprint('owner', __name__, url_prefix='/owner')
@owner_bp.route('/dashboard')
def dashboard():
    return render_template('owner/dashboard.html')
