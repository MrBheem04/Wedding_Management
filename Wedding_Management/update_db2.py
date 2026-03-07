from app import app, db, Hall
with app.app_context():
    hall = Hall.query.filter(Hall.name.like('Kailash%')).first()
    if hall:
        hall.image = 'https://res.cloudinary.com/djjbplhl2/image/upload/v1769592003/canon-eos-5d-mark-ii048_15_207877-1553838126_klcclj.webp'
        db.session.commit()
        print('Successfully updated database')
    else:
        print('Hall not found')
