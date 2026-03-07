from app import app, db, Hall
with app.app_context():
    hall = Hall.query.filter(Hall.name.like('Rudra%')).first()
    if hall:
        hall.image = 'https://res.cloudinary.com/djjbplhl2/image/upload/v1769517069/the-grand-ballroom-banquet_ung6gx.jpg'
        db.session.commit()
        print('Successfully updated database')
    else:
        print('Hall not found')
