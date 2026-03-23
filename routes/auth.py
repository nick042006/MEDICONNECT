from flask import Blueprint, render_template, redirect, url_for, flash, request
from models import db, Doctor, Patient, MedicalStore, bcrypt
from flask_login import login_user, logout_user, login_required, current_user

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/dev_login')
def dev_login():
    user = Patient.query.first()
    if user:
        login_user(user)
    return redirect(url_for('patient.dashboard'))

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        role = request.form.get('role')
        
        user = None
        if role == 'doctor':
            user = Doctor.query.filter_by(email=email).first()
        elif role == 'patient':
            user = Patient.query.filter_by(email=email).first()
        elif role == 'store':
            user = MedicalStore.query.filter_by(email=email).first()
            
        if user and bcrypt.check_password_hash(user.password_hash, password):
            if role in ['doctor', 'store'] and not user.is_verified:
                flash('Your account is pending admin verification. Please wait until your details are reviewed.', 'warning')
                return redirect(url_for('auth.login'))
                
            login_user(user)
            flash(f'Logged in successfully as {role}!', 'success')
            return redirect(url_for(f'{role}.dashboard'))
        else:
            flash('Login Unsuccessful. Please check email and password', 'danger')
            
    return render_template('login.html')

@auth_bp.route('/register/doctor', methods=['GET', 'POST'])
def register_doctor():
    if request.method == 'POST':
        name = request.form.get('name')
        specialization = request.form.get('specialization')
        city = request.form.get('city')
        experience = request.form.get('experience')
        email = request.form.get('email')
        password = request.form.get('password')
        medical_license = request.form.get('medical_license')
        
        # Simple Rank Logic
        exp = int(experience)
        if exp >= 10:
            rank = 'Alpha'
        elif exp >= 5:
            rank = 'Beta'
        else:
            rank = 'Gamma'
            
        hashed_pw = bcrypt.generate_password_hash(password).decode('utf-8')
        doctor = Doctor(name=name, specialization=specialization, city=city, experience=exp, email=email, password_hash=hashed_pw, rank=rank, medical_license=medical_license, is_verified=False)
        db.session.add(doctor)
        db.session.commit()
        flash('Your account has been created! You can now log in.', 'success')
        return redirect(url_for('auth.login'))
        
    return render_template('register_doctor.html')

@auth_bp.route('/register/patient', methods=['GET', 'POST'])
def register_patient():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        
        hashed_pw = bcrypt.generate_password_hash(password).decode('utf-8')
        patient = Patient(name=name, email=email, password_hash=hashed_pw)
        db.session.add(patient)
        db.session.commit()
        flash('Your account has been created! You can now log in.', 'success')
        return redirect(url_for('auth.login'))
        
    return render_template('register_patient.html')

@auth_bp.route('/register/store', methods=['GET', 'POST'])
def register_store():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        address = request.form.get('address')
        city = request.form.get('city')
        phone = request.form.get('phone')
        license_number = request.form.get('license_number')
        
        hashed_pw = bcrypt.generate_password_hash(password).decode('utf-8')
        store = MedicalStore(
            name=name, email=email, password_hash=hashed_pw, 
            address=address, city=city, phone=phone, 
            license_number=license_number, is_verified=False
        )
        db.session.add(store)
        db.session.commit()
        flash('Medical Store registered successfully! Awaiting admin verification.', 'success')
        return redirect(url_for('auth.login'))
        
    return render_template('register_store.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))
