import re

def analyze_symptoms(symptoms_text):
    symptoms_text = symptoms_text.lower()
    
    # Keyword weights for different specialties
    specialties = {
        "Cardiologist": {"heart": 3, "chest": 2, "palpitation": 3, "blood pressure": 2, "breathless": 2, "angina": 3},
        "Dermatologist": {"skin": 2, "rash": 3, "itch": 2, "acne": 2, "pimples": 2, "hair fall": 2, "eczema": 3},
        "Orthopedic": {"bone": 2, "fracture": 3, "joint": 2, "arthritis": 3, "back pain": 2, "muscle": 1, "knee": 2},
        "Ophthalmologist": {"eye": 2, "vision": 3, "blindness": 3, "blur": 2, "cataract": 3, "glaucoma": 3},
        "Neurologist": {"headache": 1, "migraine": 3, "seizure": 3, "dizziness": 2, "numbness": 2, "brain": 3},
        "Gastroenterologist": {"stomach": 2, "pain": 1, "digestion": 2, "acidity": 2, "ulcer": 3, "vomiting": 2, "nausea": 2},
        "Psychiatrist": {"depress": 3, "anxious": 3, "anxiety": 3, "stress": 2, "mental": 2, "suicide": 3, "hallucination": 3},
        "Pediatrician": {"child": 3, "baby": 3, "kid": 3, "infant": 3},
        "Gynecologist": {"pregnancy": 3, "period": 2, "menstruation": 3, "uterus": 3, "women": 1},
        "ENT Specialist": {"ear": 2, "nose": 2, "throat": 2, "sinus": 3, "cough": 1, "cold": 1, "hearing": 3}
    }
    
    scores = {spec: 0 for spec in specialties}
    
    for spec, keywords in specialties.items():
        for kw, weight in keywords.items():
            if re.search(r'\b' + re.escape(kw) + r'\b', symptoms_text) or kw in symptoms_text:
                scores[spec] += weight
                
    # Find the max score
    best_spec = max(scores, key=lambda k: scores[k])
    if scores[best_spec] == 0:
        return "General Physician"
    return best_spec
