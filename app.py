from flask import Flask, render_template, redirect, url_for
from config import Config
from models import db, bcrypt, login_manager
from routes.auth import auth_bp
from routes.patient import patient_bp
from routes.doctor import doctor_bp
from routes.store import store_bp
from routes.api import api_bp
from routes.admin import admin_bp

app = Flask(__name__)
app.config.from_object(Config)

# Initialize extensions
db.init_app(app)
bcrypt.init_app(app)
login_manager.init_app(app)
login_manager.login_view = 'auth.login'
login_manager.login_message_category = 'info'

# Register blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(patient_bp, url_prefix='/patient')
app.register_blueprint(doctor_bp, url_prefix='/doctor')
app.register_blueprint(store_bp, url_prefix='/store')
app.register_blueprint(api_bp, url_prefix='/api')
app.register_blueprint(admin_bp, url_prefix='/admin')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/symptom-checker')
def symptom_checker():
    return render_template('symptom_checker.html')

@app.route('/doctors')
def browse_doctors():
    from models import Doctor, Review
    doctors = Doctor.query.filter_by(is_verified=True).all()
    
    doc_data = []
    rank_scores = {'Alpha': 3, 'Beta': 2, 'Gamma': 1}
    
    for doc in doctors:
        reviews = Review.query.filter_by(doctor_id=doc.id).all()
        if reviews:
            avg_rating = sum([r.rating for r in reviews]) / len(reviews)
            review_count = len(reviews)
        else:
            avg_rating = 0
            review_count = 0
            
        doc_data.append({
            'doctor': doc,
            'avg_rating': round(avg_rating, 1),
            'review_count': review_count,
            'rank_score': rank_scores.get(doc.rank, 0)
        })
        
    doc_data.sort(key=lambda x: (x['rank_score'], x['avg_rating']), reverse=True)
    
    return render_template('browse_doctors.html', doctors_data=doc_data)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5000)
