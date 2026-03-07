from app import app, db, Hall
with app.app_context():
    hall = Hall.query.filter(Hall.name.like('Radhika%')).first()
    if hall:
        hall.image = 'https://res.cloudinary.com/djjbplhl2/image/upload/v1769597228/20251124SpinningLeafByWedgewoodWeddings23_dkaid7.avif'
        db.session.commit()
        print('Successfully updated database')
    else:
        print('Hall not found')
