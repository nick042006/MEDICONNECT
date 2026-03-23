from flask import Blueprint, jsonify, request
from models import db, Doctor
from utils import analyze_symptoms

api_bp = Blueprint('api', __name__)

@api_bp.route('/symptoms', methods=['POST'])
def check_symptoms():
    data = request.get_json()
    symptoms = data.get('symptoms', '').lower()
    city = data.get('city', '')
    
    # Advanced mock logic for symptom checking
    specialization = analyze_symptoms(symptoms)
        
    doctors = Doctor.query.filter(
        Doctor.city.ilike(f"%{city}%"),
        Doctor.specialization.ilike(f"%{specialization}%")
    ).all()
    
    # Sort by rank roughly (Alpha > Beta > Gamma)
    def rank_val(r):
        if r == 'Alpha': return 3
        if r == 'Beta': return 2
        return 1
        
    doctors.sort(key=lambda d: rank_val(d.rank), reverse=True)
    
    results = [{
        'id': d.id,
        'name': d.name,
        'specialization': d.specialization,
        'experience': d.experience,
        'rank': d.rank
    } for d in doctors]
    
    return jsonify({
        'suggested_specialization': specialization,
        'doctors': results
    })
