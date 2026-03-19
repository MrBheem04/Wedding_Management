from flask import Blueprint, render_template
from wedding_v2.models import Hall, Vendor, Catering, Decoration

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    halls = Hall.query.filter_by(approved=True).limit(6).all()
    vendors = Vendor.query.filter_by(approved=True).limit(6).all()
    return render_template('index.html', halls=halls, vendors=vendors)
