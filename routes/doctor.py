from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models import db, Appointment, Prescription, Doctor, Patient

doctor_bp = Blueprint('doctor', __name__)

@doctor_bp.route('/dashboard')
@login_required
def dashboard():
    if not isinstance(current_user, Doctor):
        flash('Access denied.', 'danger')
        return redirect(url_for('index'))
        
    appointments = Appointment.query.filter_by(doctor_id=current_user.id).order_by(Appointment.date, Appointment.time).all()
    today_appointments = [a for a in appointments if a.date.strftime('%Y-%m-%d') == db.func.current_date()]
    
    # Analytics Data
    status_counts = {'Pending': 0, 'Approved': 0, 'Rejected': 0}
    for a in appointments:
        if a.status in status_counts:
            status_counts[a.status] += 1
            
    # Last 7 days trend
    import datetime
    today = datetime.date.today()
    dates = [(today - datetime.timedelta(days=i)) for i in range(6, -1, -1)]
    date_labels = [d.strftime('%b %d') for d in dates]
    trend_data = [0] * 7
    for a in appointments:
        if a.date in dates:
            idx = dates.index(a.date)
            trend_data[idx] += 1
            
    # Reviews
    from models import Review
    reviews = Review.query.filter_by(doctor_id=current_user.id).all()
    avg_rating = sum(r.rating for r in reviews) / len(reviews) if reviews else 0.0
    
    return render_template('doctor_dashboard.html', 
                           appointments=appointments, 
                           today_appointments=today_appointments,
                           status_counts=status_counts,
                           date_labels=date_labels,
                           trend_data=trend_data,
                           reviews=reviews,
                           avg_rating=round(float(avg_rating), 1))

@doctor_bp.route('/appointment/<int:appointment_id>/<action>')
@login_required
def manage_appointment(appointment_id, action):
    if not isinstance(current_user, Doctor):
        return redirect(url_for('index'))
        
    appointment = Appointment.query.get_or_404(appointment_id)
    if appointment.doctor_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('doctor.dashboard'))
        
    if action in ['Approved', 'Rejected']:
        appointment.status = action
        db.session.commit()
        flash(f'Appointment {action.lower()} successfully.', 'success')
        
    return redirect(url_for('doctor.dashboard'))

@doctor_bp.route('/prescribe/<int:appointment_id>', methods=['GET', 'POST'])
@login_required
def prescribe(appointment_id):
    if not isinstance(current_user, Doctor):
        return redirect(url_for('index'))
        
    appointment = Appointment.query.get_or_404(appointment_id)
    if request.method == 'POST':
        medicine_name = request.form.get('medicine_name')
        dosage = request.form.get('dosage')
        timing = request.form.get('timing')
        duration = request.form.get('duration', 7, type=int)
        
        rx = Prescription(appointment_id=appointment.id, medicine_name=medicine_name, dosage=dosage, timing=timing, duration=duration)
        db.session.add(rx)
        db.session.commit()
        flash('Prescription added.', 'success')
        return redirect(url_for('doctor.dashboard'))
        
    return render_template('doctor_prescribe.html', appointment=appointment)

@doctor_bp.route('/messages/<int:patient_id>', methods=['GET', 'POST'])
@login_required
def messages(patient_id):
    if not isinstance(current_user, Doctor):
        return redirect(url_for('index'))
        
    from models import Message
    patient = Patient.query.get_or_404(patient_id)
    
    if request.method == 'POST':
        content = request.form.get('content')
        if content:
            msg = Message(sender_type='doctor', sender_id=current_user.id,
                          receiver_type='patient', receiver_id=patient.id, content=content)
            db.session.add(msg)
            db.session.commit()
            return redirect(url_for('doctor.messages', patient_id=patient.id))
            
    msgs = Message.query.filter(
        db.or_(
            db.and_(Message.sender_type=='doctor', Message.sender_id==current_user.id, Message.receiver_type=='patient', Message.receiver_id==patient.id),
            db.and_(Message.sender_type=='patient', Message.sender_id==patient.id, Message.receiver_type=='doctor', Message.receiver_id==current_user.id)
        )
    ).order_by(Message.timestamp).all()
    
    return render_template('messages.html', contact=patient, messages=msgs, user_type='doctor')

@doctor_bp.route('/patient/<int:patient_id>')
@login_required
def patient_profile(patient_id):
    if not isinstance(current_user, Doctor):
        return redirect(url_for('index'))
        
    from models import MedicalHistory, VitalSign, MedicalReport
    patient = Patient.query.get_or_404(patient_id)
    
    # Optional security: Check if doctor has an appointment with the patient
    # has_appointment = Appointment.query.filter_by(doctor_id=current_user.id, patient_id=patient.id).first()
    # if not has_appointment:
    #     flash("Access denied. You don't have an active consultation with this patient.", "warning")
    #     return redirect(url_for('doctor.dashboard'))
        
    history = MedicalHistory.query.filter_by(patient_id=patient.id).order_by(MedicalHistory.date.desc()).all()
    vitals = VitalSign.query.filter_by(patient_id=patient.id).order_by(VitalSign.date.desc()).all()
    reports = MedicalReport.query.filter_by(patient_id=patient.id).order_by(MedicalReport.upload_date.desc()).all()
    
    return render_template('doctor_patient_profile.html', patient=patient, history=history, vitals=vitals, reports=reports)


@doctor_bp.route('/add_diagnosis/<int:patient_id>', methods=['POST'])
@login_required
def add_diagnosis(patient_id):
    if not isinstance(current_user, Doctor):
        return redirect(url_for('index'))
        
    from models import MedicalHistory
    patient = Patient.query.get_or_404(patient_id)
    
    diagnosis = request.form.get('diagnosis')
    notes = request.form.get('notes')
    
    if diagnosis:
        record = MedicalHistory(
            patient_id=patient.id,
            diagnosis=diagnosis,
            notes=notes
        )
        db.session.add(record)
        db.session.commit()
        flash('Consultation note and diagnosis recorded successfully.', 'success')
        
    return redirect(url_for('doctor.patient_profile', patient_id=patient.id))

import os
from werkzeug.utils import secure_filename
from flask import current_app

@doctor_bp.route('/update_profile_image', methods=['POST'])
@login_required
def update_profile_image():
    import datetime
    if not isinstance(current_user, Doctor):
        return redirect(url_for('index'))
        
    if 'profile_image' not in request.files:
        flash('No file part', 'danger')
        return redirect(url_for('doctor.dashboard'))
        
    file = request.files['profile_image']
    if file.filename == '':
        flash('No selected file', 'danger')
        return redirect(url_for('doctor.dashboard'))
        
    if file:
        # Simple validation
        filename = secure_filename(file.filename)
        # Create a unique filename using doctor ID
        ext = filename.rsplit('.', 1)[1].lower() if '.' in filename else 'jpg'
        new_filename = f"doctor_{current_user.id}_{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}.{ext}"
        
        # Ensure uploads dir exists
        upload_path = os.path.join(current_app.root_path, 'static', 'uploads', 'avatars')
        os.makedirs(upload_path, exist_ok=True)
        
        file.save(os.path.join(upload_path, new_filename))
        
        # Update DB
        current_user.profile_image = new_filename
        db.session.commit()
        
        flash('Profile image updated successfully!', 'success')
        
    return redirect(url_for('doctor.dashboard'))

@doctor_bp.route('/profile/edit', methods=['POST'])
@login_required
def edit_profile():
    if not isinstance(current_user, Doctor):
        return redirect(url_for('index'))
    
    name = request.form.get('name')
    email = request.form.get('email')
    specialization = request.form.get('specialization')
    city = request.form.get('city')
    experience = request.form.get('experience')
    medical_license = request.form.get('medical_license')
    
    if name and email and specialization and city and experience and medical_license:
        existing = Doctor.query.filter(Doctor.email == email, Doctor.id != current_user.id).first()
        if existing:
            flash('Error: Email address is already in use by another account.', 'danger')
        else:
            current_user.name = name
            current_user.email = email
            current_user.specialization = specialization
            current_user.city = city
            current_user.experience = int(experience)
            current_user.medical_license = medical_license
            
            # Simple Rank Logic Update
            exp = int(experience)
            if exp >= 10:
                current_user.rank = 'Alpha'
            elif exp >= 5:
                current_user.rank = 'Beta'
            else:
                current_user.rank = 'Gamma'
                
            db.session.commit()
            flash('Profile updated successfully!', 'success')
    else:
        flash('Invalid input provided. All fields are required.', 'warning')
        
    return redirect(url_for('doctor.dashboard'))

@doctor_bp.route('/profile/delete', methods=['POST'])
@login_required
def delete_profile():
    if not isinstance(current_user, Doctor):
        return redirect(url_for('index'))
        
    from models import Appointment, Prescription, Review, Message
    from flask_login import logout_user
    
    try:
        # Cascade logic for doctor
        for appt in current_user.appointments:
            Prescription.query.filter_by(appointment_id=appt.id).delete()
            db.session.delete(appt)
            
        Review.query.filter_by(doctor_id=current_user.id).delete()
        Message.query.filter((Message.sender_type == 'doctor') & (Message.sender_id == current_user.id) | 
                             (Message.receiver_type == 'doctor') & (Message.receiver_id == current_user.id)).delete()
        
        db.session.delete(current_user)
        db.session.commit()
        
        logout_user()
        flash('Your account and all associated data have been permanently deleted.', 'info')
        return redirect(url_for('index'))
    except Exception as e:
        db.session.rollback()
        flash(f'An error occurred during account deletion: {str(e)}', 'danger')
        return redirect(url_for('doctor.dashboard'))
