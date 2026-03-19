from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.models import db, User, Hall, Booking, Catering, Decoration, Vendor, Notification

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.route('/')
@login_required
def dashboard():
    if current_user.role != 'admin':
        return redirect(url_for('main.index'))
    stats = {
        'customers': User.query.filter_by(role='customer').count(),
        'owners': User.query.filter_by(role='owner').count(),
        'halls': Hall.query.count(),
        'bookings': Booking.query.count()
    }
    customers = User.query.filter_by(role='customer').order_by(User.id.desc()).limit(10).all()
    owners = User.query.filter_by(role='owner').order_by(User.id.desc()).limit(10).all()
    bookings = Booking.query.order_by(Booking.id.desc()).limit(10).all()
    
    hall_booking_counts = db.session.query(
        Hall.name, db.func.count(Booking.id)
    ).outerjoin(Booking, Hall.id == Booking.hall_id).group_by(Hall.id).order_by(db.func.count(Booking.id).desc()).limit(5).all()
    
    chart_labels = [h[0] for h in hall_booking_counts]
    chart_data = [h[1] for h in hall_booking_counts]

    catering_booking_counts = db.session.query(
        Catering.name, db.func.count(Booking.id)
    ).outerjoin(Booking, Catering.id == Booking.catering_id).group_by(Catering.id).order_by(db.func.count(Booking.id).desc()).limit(5).all()
    
    catering_chart_labels = [c[0] for c in catering_booking_counts]
    catering_chart_data = [c[1] for c in catering_booking_counts]

    decoration_booking_counts = db.session.query(
        Decoration.name, db.func.count(Booking.id)
    ).outerjoin(Booking, Decoration.id == Booking.decoration_id).group_by(Decoration.id).order_by(db.func.count(Booking.id).desc()).limit(5).all()
    
    decoration_chart_labels = [d[0] for d in decoration_booking_counts]
    decoration_chart_data = [d[1] for d in decoration_booking_counts]
    
    return render_template('admin/dashboard.html', stats=stats, customers=customers, owners=owners, bookings=bookings, chart_labels=chart_labels, chart_data=chart_data, catering_chart_labels=catering_chart_labels, catering_chart_data=catering_chart_data, decoration_chart_labels=decoration_chart_labels, decoration_chart_data=decoration_chart_data)

@admin_bp.route('/customers')
@login_required
def manage_customers():
    if current_user.role != 'admin': return redirect(url_for('main.index'))
    customers = User.query.filter_by(role='customer').all()
    return render_template('admin/customers.html', customers=customers)

@admin_bp.route('/hall-owners')
@login_required
def manage_hall_owners():
    if current_user.role != 'admin': return redirect(url_for('main.index'))
    owners = User.query.filter_by(role='owner').all()
    return render_template('admin/hall-owners.html', owners=owners)

@admin_bp.route('/approve-halls')
@login_required
def approve_halls():
    if current_user.role != 'admin': return redirect(url_for('main.index'))
    pending_halls = Hall.query.filter_by(approved=False).all()
    return render_template('admin/approve-halls.html', halls=pending_halls)

@admin_bp.route('/approve-hall/<int:hall_id>')
@login_required
def approve_hall_action(hall_id):
    if current_user.role != 'admin': return redirect(url_for('main.index'))
    hall = Hall.query.get_or_404(hall_id)
    hall.approved = True
    notif = Notification(
        user_id=hall.owner_id,
        message=f"Your hall '{hall.name}' has been approved by the admin and is now visible to customers!",
        link=url_for('owner.my_halls')
    )
    db.session.add(notif)
    db.session.commit()
    flash(f'Hall {hall.name} approved!', 'success')
    return redirect(url_for('admin.approve_halls'))

@admin_bp.route('/vendors')
@login_required
def manage_vendors():
    if current_user.role != 'admin': return redirect(url_for('main.index'))
    vendors = Vendor.query.order_by(Vendor.id.desc()).all()
    return render_template('admin/vendors.html', vendors=vendors)

@admin_bp.route('/vendor/<int:vendor_id>/approve', methods=['POST'])
@login_required
def approve_vendor(vendor_id):
    if current_user.role != 'admin': return redirect(url_for('main.index'))
    vendor = Vendor.query.get_or_404(vendor_id)
    vendor.approved = not vendor.approved
    db.session.commit()
    status = 'approved' if vendor.approved else 'revoked'
    flash(f'Vendor {vendor.name} has been {status}.', 'success')
    return redirect(url_for('admin.manage_vendors'))

@admin_bp.route('/review/<string:review_type>/<int:review_id>/<string:action>')
@login_required
def review_action(review_type, review_id, action):
    if current_user.role != 'admin': return redirect(url_for('main.index'))
    from app.models import Review
    review = Review.query.get_or_404(review_id)
    if action == 'approve':
        review.status = 'Approved'
        db.session.commit()
        flash('Review approved.', 'success')
    elif action == 'delete':
        db.session.delete(review)
        db.session.commit()
        flash('Review deleted.', 'info')
    return redirect(url_for('admin.moderate_reviews'))

@admin_bp.route('/moderate-reviews')
@login_required
def moderate_reviews():
    if current_user.role != 'admin': return redirect(url_for('main.index'))
    from app.models import Review
    hall_reviews = Review.query.filter_by(entity_type='hall').all()
    vendor_reviews = Review.query.filter_by(entity_type='vendor').all()
    catering_reviews = Review.query.filter_by(entity_type='catering').all()
    decoration_reviews = Review.query.filter_by(entity_type='decoration').all()
    return render_template('admin/moderate-reviews.html',
                           hall_reviews=hall_reviews,
                           vendor_reviews=vendor_reviews,
                           catering_reviews=catering_reviews,
                           decoration_reviews=decoration_reviews)
