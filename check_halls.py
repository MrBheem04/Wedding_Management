from app import create_app
from app.models import Hall

app = create_app()
with app.app_context():
    halls = Hall.query.limit(10).all()
    for h in halls:
        print(f"{h.name} | {h.location}")
