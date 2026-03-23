from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app, session
from flask_login import login_required, current_user
from models import db, Appointment, Doctor, MedicalHistory, Prescription, Patient, MedicalReport
import os
from werkzeug.utils import secure_filename

patient_bp = Blueprint('patient', __name__)

@patient_bp.route('/dashboard')
@login_required
def dashboard():
    if not isinstance(current_user, Patient):
        flash('Access denied.', 'danger')
        return redirect(url_for('index'))
        
    appointments = Appointment.query.filter_by(patient_id=current_user.id).order_by(Appointment.date.desc()).all()
    history = MedicalHistory.query.filter_by(patient_id=current_user.id).order_by(MedicalHistory.date.desc()).all()
    
    import datetime
    today = datetime.date.today()
    alerts = []
    
    for appt in appointments:
        if appt.status == 'Approved':
            days_elapsed = (today - appt.date).days
            # Don't show alerts for future appointments or same day unless prescribed
            if days_elapsed >= 0:
                for rx in appt.prescriptions:
                    if rx.duration is None:
                        rx.duration = 7
                        
                    if getattr(rx, 'status', 'Prescribed') == 'Prescribed':
                        alerts.append({
                            'id': rx.id,
                            'type': 'prescribed',
                            'medicine': rx.medicine_name,
                            'duration': rx.duration,
                            'prescribed_date': appt.date,
                            'dosage': rx.dosage,
                            'timing': rx.timing
                        })
                    elif getattr(rx, 'status', 'Prescribed') == 'Active':
                        if getattr(rx, 'start_date', None):
                            rx_days = (today - rx.start_date).days
                        else:
                            rx_days = 0
                            
                        if rx_days < rx.duration:
                            alerts.append({
                                'id': rx.id,
                                'type': 'active',
                                'medicine': rx.medicine_name,
                                'day': rx_days + 1,
                                'duration': rx.duration,
                                'prescribed_date': appt.date,
                                'dosage': rx.dosage,
                                'timing': rx.timing
                            })
                        else:
                            alerts.append({
                                'id': rx.id,
                                'type': 'finished',
                                'medicine': rx.medicine_name,
                                'duration': rx.duration,
                                'prescribed_date': appt.date,
                                'dosage': rx.dosage,
                                'timing': rx.timing
                            })
    
    from models import MedicalReport, VitalSign, Order
    reports = MedicalReport.query.filter_by(patient_id=current_user.id).order_by(MedicalReport.upload_date.desc()).limit(5).all()
    vitals = VitalSign.query.filter_by(patient_id=current_user.id).order_by(VitalSign.date.desc()).limit(7).all()
    recent_order = Order.query.filter_by(patient_id=current_user.id).order_by(Order.date.desc()).first()
    
    return render_template('patient_dashboard.html', appointments=appointments, history=history, reports=reports, alerts=alerts, vitals=vitals, recent_order=recent_order)

@patient_bp.route('/prescriptions/start/<int:rx_id>')
@login_required
def start_prescription(rx_id):
    if not isinstance(current_user, Patient):
        return redirect(url_for('index'))
        
    rx = Prescription.query.get_or_404(rx_id)
    if rx.appointment.patient_id != current_user.id:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('patient.dashboard'))
        
    import datetime
    rx.status = 'Active'
    rx.start_date = datetime.date.today()
    db.session.commit()
    flash(f'Medication course for {rx.medicine_name} has started.', 'success')
    return redirect(url_for('patient.dashboard'))

@patient_bp.route('/prescriptions/complete/<int:rx_id>')
@login_required
def complete_prescription(rx_id):
    if not isinstance(current_user, Patient):
        return redirect(url_for('index'))
        
    rx = Prescription.query.get_or_404(rx_id)
    if rx.appointment.patient_id != current_user.id:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('patient.dashboard'))
        
    rx.status = 'Completed'
    
    from models import MedicalHistory
    history_note = MedicalHistory(
        patient_id=current_user.id,
        diagnosis=f'Completed {rx.duration}-day course of {rx.medicine_name}',
        notes=f'Dosage: {rx.dosage}, Timing: {rx.timing}. Prescriber: Dr. {rx.appointment.doctor.name}'
    )
    db.session.add(history_note)
    db.session.commit()
    
    flash(f'{rx.medicine_name} course completed and saved to Medical History.', 'success')
    return redirect(url_for('patient.dashboard'))

@patient_bp.route('/add_vitals', methods=['POST'])
@login_required
def add_vitals():
    if not isinstance(current_user, Patient):
        return redirect(url_for('index'))
        
    blood_pressure = request.form.get('blood_pressure')
    heart_rate = request.form.get('heart_rate')
    weight = request.form.get('weight')
    
    from models import VitalSign
    vital = VitalSign(
        patient_id=current_user.id,
        blood_pressure=blood_pressure,
        heart_rate=int(heart_rate) if heart_rate else None,
        weight=float(weight) if weight else None
    )
    db.session.add(vital)
    db.session.commit()
    flash('Daily vitals successfully logged.', 'success')
    return redirect(url_for('patient.dashboard'))

@patient_bp.route('/book', methods=['GET', 'POST'])
@login_required
def book_appointment():
    if not isinstance(current_user, Patient):
        return redirect(url_for('index'))
        
    if request.method == 'POST':
        doctor_id = request.form.get('doctor_id')
        date = request.form.get('date')
        time = request.form.get('time')
        
        appointment = Appointment(patient_id=current_user.id, doctor_id=doctor_id, date=date, time=time)
        db.session.add(appointment)
        db.session.commit()
        flash('Appointment booked successfully. Awaiting doctor approval.', 'success')
        return redirect(url_for('patient.dashboard'))
        
    doctors = Doctor.query.all()
    return render_template('book_appointment.html', doctors=doctors)

@patient_bp.route('/appointment/<int:appointment_id>/cancel')
@login_required
def cancel_appointment(appointment_id):
    if not isinstance(current_user, Patient):
        return redirect(url_for('index'))
        
    appointment = Appointment.query.get_or_404(appointment_id)
    if appointment.patient_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('patient.dashboard'))
        
    if appointment.status == 'Pending':
        db.session.delete(appointment)
        db.session.commit()
        flash('Appointment cancelled successfully.', 'success')
    else:
        flash('Cannot cancel an appointment that has been approved or rejected. Contact the doctor.', 'warning')
        
    return redirect(url_for('patient.dashboard'))

@patient_bp.route('/history')
@login_required
def history():
    if not isinstance(current_user, Patient):
        return redirect(url_for('index'))
    # Optional detailed view
    appointments = Appointment.query.filter_by(patient_id=current_user.id).all()
    reports = MedicalReport.query.filter_by(patient_id=current_user.id).order_by(MedicalReport.upload_date.desc()).all()
    return render_template('medical_history.html', appointments=appointments, reports=reports)

@patient_bp.route('/upload_report', methods=['POST'])
@login_required
def upload_report():
    if not isinstance(current_user, Patient):
        return redirect(url_for('index'))
    
    file = request.files.get('report_file')
    title = request.form.get('title')
    
    if file and title:
        filename = secure_filename(file.filename)
        upload_folder = os.path.join('static', 'uploads', 'reports')
        os.makedirs(upload_folder, exist_ok=True)
        file_path = os.path.join(upload_folder, filename)
        file.save(file_path)
        
        report = MedicalReport(patient_id=current_user.id, title=title, file_path=f"uploads/reports/{filename}")
        db.session.add(report)
        db.session.commit()
        flash('Report uploaded successfully.', 'success')
        
    return redirect(url_for('patient.history'))

@patient_bp.route('/messages/<int:doctor_id>', methods=['GET', 'POST'])
@login_required
def messages(doctor_id):
    if not isinstance(current_user, Patient):
        return redirect(url_for('index'))
        
    from models import Message
    doctor = Doctor.query.get_or_404(doctor_id)
    
    if request.method == 'POST':
        content = request.form.get('content')
        if content:
            msg = Message(sender_type='patient', sender_id=current_user.id,
                          receiver_type='doctor', receiver_id=doctor.id, content=content)
            db.session.add(msg)
            db.session.commit()
            return redirect(url_for('patient.messages', doctor_id=doctor.id))
            
    msgs = Message.query.filter(
        db.or_(
            db.and_(Message.sender_type=='patient', Message.sender_id==current_user.id, Message.receiver_type=='doctor', Message.receiver_id==doctor.id),
            db.and_(Message.sender_type=='doctor', Message.sender_id==doctor.id, Message.receiver_type=='patient', Message.receiver_id==current_user.id)
        )
    ).order_by(Message.timestamp).all()
    
    return render_template('messages.html', contact=doctor, messages=msgs, user_type='patient')

@patient_bp.route('/review/<int:doctor_id>', methods=['POST'])
@login_required
def submit_review(doctor_id):
    if not isinstance(current_user, Patient):
        return redirect(url_for('index'))
        
    rating = request.form.get('rating')
    comment = request.form.get('comment')
    if rating:
        from models import Review
        # Verify they had an appointment
        appt = Appointment.query.filter_by(patient_id=current_user.id, doctor_id=doctor_id, status='Approved').first()
        if appt:
            review = Review(patient_id=current_user.id, doctor_id=doctor_id, rating=int(rating), comment=comment)
            db.session.add(review)
            db.session.commit()
            flash('Review submitted successfully! Thank you.', 'success')
        else:
            flash('You can only review doctors you have consulted.', 'danger')
            
    return redirect(url_for('patient.dashboard'))

@patient_bp.route('/stores')
@login_required
def stores():
    if not isinstance(current_user, Patient):
        return redirect(url_for('index'))
    from models import MedicalStore
    stores_list = MedicalStore.query.filter_by(is_verified=True).all()
    return render_template('store_selection.html', stores=stores_list)

@patient_bp.route('/shop/<int:store_id>')
@login_required
def shop(store_id):
    if not isinstance(current_user, Patient):
        return redirect(url_for('index'))
    
    from models import MedicalStore, StoreInventory
    store = MedicalStore.query.get_or_404(store_id)
    if not store.is_verified:
        flash('Store not available.', 'danger')
        return redirect(url_for('patient.stores'))
        
    inventories = StoreInventory.query.filter_by(store_id=store_id).all()
    
    if 'cart' not in session:
        session['cart'] = {}
        session['cart_store'] = store_id
        
    cart_count = sum(session['cart'].values()) if 'cart' in session else 0
    return render_template('shop.html', inventories=inventories, store=store, cart_count=cart_count)

@patient_bp.route('/shop/add/<int:store_id>/<int:medicine_id>', methods=['POST'])
@login_required
def add_to_cart(store_id, medicine_id):
    if not isinstance(current_user, Patient):
        return redirect(url_for('index'))
        
    # If starting a new cart or switching stores, reset the cart
    if 'cart' not in session or session.get('cart_store') != store_id:
        session['cart'] = {}
        session['cart_store'] = store_id
        flash('Switched stores. Cart was reset to accommodate the new store.', 'info')
        
    medicine_id_str = str(medicine_id)
    if medicine_id_str in session['cart']:
        session['cart'][medicine_id_str] += 1
    else:
        session['cart'][medicine_id_str] = 1
        
    session.modified = True
    flash('Medicine added to cart!', 'success')
    return redirect(url_for('patient.shop', store_id=store_id))

@patient_bp.route('/cart')
@login_required
def cart():
    if not isinstance(current_user, Patient):
        return redirect(url_for('index'))
        
    from models import StoreInventory, MedicalStore
    cart_items = []
    total_amount = 0.0
    store = None
    
    if 'cart' in session and session.get('cart_store'):
        store_id = session['cart_store']
        store = MedicalStore.query.get(store_id)
        
        if store:
            for med_id_str, quantity in session['cart'].items():
                inv = StoreInventory.query.filter_by(store_id=store_id, medicine_id=int(med_id_str)).first()
                if inv:
                    item_total = inv.price * quantity
                    total_amount += item_total
                    cart_items.append({
                        'inventory': inv,
                        'quantity': quantity,
                        'item_total': item_total
                    })
                
    return render_template('cart.html', cart_items=cart_items, total_amount=total_amount, store=store)

@patient_bp.route('/cart/checkout', methods=['POST'])
@login_required
def checkout():
    if not isinstance(current_user, Patient):
        return redirect(url_for('index'))
        
    if 'cart' not in session or not session['cart'] or not session.get('cart_store'):
        flash('Your cart is empty.', 'warning')
        return redirect(url_for('patient.stores'))
        
    from models import StoreInventory, Order, OrderItem
    store_id = session['cart_store']
    
    total_amount = 0.0
    order_items = []
    
    for med_id_str, quantity in session['cart'].items():
        inv = StoreInventory.query.filter_by(store_id=store_id, medicine_id=int(med_id_str)).first()
        if inv:
            price = inv.price
            total_amount += price * quantity
            order_items.append((inv.medicine_id, quantity, price))
            
    if order_items:
        new_order = Order(patient_id=current_user.id, store_id=store_id, total_amount=total_amount)
        db.session.add(new_order)
        db.session.flush() # To get new_order.id
        
        for med_id, qty, price in order_items:
            new_item = OrderItem(order_id=new_order.id, medicine_id=med_id, quantity=qty, price_at_purchase=price)
            db.session.add(new_item)
            
        db.session.commit()
        session.pop('cart', None)
        session.pop('cart_store', None)
        flash('Order placed successfully!', 'success')
        return redirect(url_for('patient.orders'))
        
    return redirect(url_for('patient.stores'))

@patient_bp.route('/orders')
@login_required
def orders():
    if not isinstance(current_user, Patient):
        return redirect(url_for('index'))
        
    from models import Order
    past_orders = Order.query.filter_by(patient_id=current_user.id).order_by(Order.date.desc()).all()
    return render_template('orders.html', orders=past_orders)

@patient_bp.route('/profile/edit', methods=['POST'])
@login_required
def edit_profile():
    if not isinstance(current_user, Patient):
        return redirect(url_for('index'))
    
    name = request.form.get('name')
    email = request.form.get('email')
    
    if name and email:
        existing = Patient.query.filter(Patient.email == email, Patient.id != current_user.id).first()
        if existing:
            flash('Error: Email address is already in use by another account.', 'danger')
        else:
            current_user.name = name
            current_user.email = email
            db.session.commit()
            flash('Profile updated successfully!', 'success')
    else:
        flash('Invalid input provided.', 'warning')
        
    return redirect(url_for('patient.dashboard'))

@patient_bp.route('/profile/delete', methods=['POST'])
@login_required
def delete_profile():
    if not isinstance(current_user, Patient):
        return redirect(url_for('index'))
        
    from models import Order, OrderItem, Appointment, Prescription, MedicalHistory, VitalSign, MedicalReport, Review, Message
    from flask_login import logout_user
    
    try:
        # Cascade logic for patient
        orders = Order.query.filter_by(patient_id=current_user.id).all()
        for o in orders:
            OrderItem.query.filter_by(order_id=o.id).delete()
            db.session.delete(o)
            
        for appt in current_user.appointments:
            Prescription.query.filter_by(appointment_id=appt.id).delete()
            db.session.delete(appt)
            
        MedicalHistory.query.filter_by(patient_id=current_user.id).delete()
        VitalSign.query.filter_by(patient_id=current_user.id).delete()
        MedicalReport.query.filter_by(patient_id=current_user.id).delete()
        Review.query.filter_by(patient_id=current_user.id).delete()
        Message.query.filter((Message.sender_type == 'patient') & (Message.sender_id == current_user.id) | 
                             (Message.receiver_type == 'patient') & (Message.receiver_id == current_user.id)).delete()
        
        db.session.delete(current_user)
        db.session.commit()
        
        logout_user()
        flash('Your account and all associated data have been permanently deleted.', 'info')
        return redirect(url_for('index'))
    except Exception as e:
        db.session.rollback()
        flash(f'An error occurred during account deletion: {str(e)}', 'danger')
        return redirect(url_for('patient.dashboard'))

