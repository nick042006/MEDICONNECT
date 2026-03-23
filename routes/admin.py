from flask import Blueprint, render_template, redirect, url_for, flash, request, session
from models import db, Doctor, MedicalStore

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        if request.form.get('password') == '12345':
            session['admin_logged_in'] = True
            flash('Admin access granted.', 'success')
            return redirect(url_for('admin.dashboard'))
        else:
            flash('Invalid admin password.', 'danger')
    return render_template('admin_login.html')

@admin_bp.route('/logout')
def logout():
    session.pop('admin_logged_in', None)
    flash('Admin logged out.', 'info')
    return redirect(url_for('index'))

@admin_bp.route('/')
def dashboard():
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin.login'))
        
    # Simple admin dashboard to verify doctors
    unverified_doctors = Doctor.query.filter_by(is_verified=False).all()
    verified_doctors = Doctor.query.filter_by(is_verified=True).all()
    
    unverified_stores = MedicalStore.query.filter_by(is_verified=False).all()
    verified_stores = MedicalStore.query.filter_by(is_verified=True).all()
    
    return render_template('admin_dashboard.html', 
        unverified=unverified_doctors, verified=verified_doctors,
        unverified_stores=unverified_stores, verified_stores=verified_stores)

@admin_bp.route('/verify_store/<int:store_id>', methods=['POST'])
def verify_store(store_id):
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin.login'))
        
    store = MedicalStore.query.get_or_404(store_id)
    if not store.is_verified:
        store.is_verified = True
        db.session.commit()
        flash(f'Medical Store "{store.name}" has been verified successfully.', 'success')
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/verify/<int:doctor_id>', methods=['POST'])
def verify_doctor(doctor_id):
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin.login'))
        
    doctor = Doctor.query.get_or_404(doctor_id)
    if not doctor.is_verified:
        doctor.is_verified = True
        db.session.commit()
        flash(f'Dr. {doctor.name} has been verified successfully.', 'success')
    return redirect(url_for('admin.dashboard'))

