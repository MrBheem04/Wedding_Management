from app import app, db, Decoration
with app.app_context():
    decoration = Decoration.query.filter_by(name='Majestic Dreams').first()
    if decoration:
        decoration.image = 'https://res.cloudinary.com/djjbplhl2/image/upload/v1769764436/118280-royal-indian-wedding-theme-weddingsby-bhawnacharan-327466412-1253767488547011-534458522900088162-n_ipnnkv.webp'
        db.session.commit()
        print('Successfully updated database for Majestic Dreams')
    else:
        print('Decoration not found')
