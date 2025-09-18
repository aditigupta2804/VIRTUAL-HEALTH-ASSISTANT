import json
from app import create_app
from database import db
from models import Clinic

app = create_app()

def seed_clinics():
    with app.app_context():
        with open('clinics.json') as f:
            clinics = json.load(f)
            for c in clinics:
                existing = Clinic.query.filter_by(name=c['name']).first()
                if not existing:
                    clinic = Clinic(
                        name=c['name'],
                        phone=c['phone'],
                        latitude=c['lat'],
                        longitude=c['lng'],
                        hours=c['hours']
                    )
                    db.session.add(clinic)
            db.session.commit()
            print("Clinics seeded.")

if _name_ == "_main_":
    seed_clinics()