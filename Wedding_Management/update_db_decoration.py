from app import app, db, Decoration
with app.app_context():
    decoration = Decoration.query.filter_by(name='Essential Elegance').first()
    if decoration:
        decoration.image = 'https://res.cloudinary.com/djjbplhl2/image/upload/v1769763940/Sindhu-Nikhilesh-Wedding-Banner_xo74jb.jpg'
        db.session.commit()
        print('Successfully updated database')
    else:
        print('Decoration not found')
