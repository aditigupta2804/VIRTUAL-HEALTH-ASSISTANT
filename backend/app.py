from flask import Flask, request, jsonify
from flask_cors import CORS
from database import db, init_db
from models import User, HealthRecord, Clinic
import os
import joblib
import json

def create_app():
    app = Flask(_name_)
    CORS(app)

    # Database config
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv(
        'DATABASE_URL',
        'postgresql+psycopg2://healthuser:healthpass@localhost:5432/healthdb'
    )
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    init_db(app)

    # Load ML model once
    model_path = os.path.join(os.getcwd(), 'model.joblib')
    model = joblib.load(model_path)

    # Load guidance JSON
    with open('guidance.json') as f:
        guidance = json.load(f)

    @app.route('/predict', methods=['POST'])
    def predict():
        data = request.json
        symptoms = data.get('symptoms', '')
        # For demonstration, skipping complex triage logic.
        prediction = model.predict([symptoms])[0]
        confidence = max(model.predict_proba([symptoms])[0])

        advice = guidance.get(prediction, "Please consult your local health center.")
        
        # Get nearest clinics for demo (all clinics here)
        clinics = Clinic.query.limit(5).all()
        clinics_data = [{
            "name": c.name,
            "phone": c.phone,
            "lat": c.latitude,
            "lng": c.longitude,
            "hours": c.hours
        } for c in clinics]

        response = {
            "disease": prediction,
            "confidence": confidence,
            "advice": advice,
            "clinics": clinics_data
        }
        return jsonify(response)

    @app.route('/clinics', methods=['GET'])
    def get_clinics():
        clinics = Clinic.query.all()
        clinics_data = [{
            "id": c.id,
            "name": c.name,
            "phone": c.phone,
            "lat": c.latitude,
            "lng": c.longitude,
            "hours": c.hours
        } for c in clinics]
        return jsonify(clinics_data)

    # Add more routes here: user registration, login, health records, etc.

    return app

if _name_ == '_main_':
    app = create_app()
    app.run(host='0.0.0.0', debug=True)