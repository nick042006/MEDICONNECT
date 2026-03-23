from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import db, MedicalStore, StoreInventory, Medicine, Order, Patient, OrderItem

store_bp = Blueprint('store', __name__)

@store_bp.route('/dashboard')
@login_required
def dashboard():
    if not isinstance(current_user, MedicalStore):
        flash('Unauthorized access detected.', 'danger')
        return redirect(url_for('index'))
        
    # Get store orders
    orders = Order.query.filter_by(store_id=current_user.id).order_by(Order.date.desc()).all()
    pending_count = sum(1 for o in orders if o.status == 'Pending')
    
    return render_template('store_dashboard.html', orders=orders, pending_count=pending_count)

@store_bp.route('/inventory', methods=['GET', 'POST'])
@login_required
def inventory():
    if not isinstance(current_user, MedicalStore):
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('index'))
        
    if request.method == 'POST':
        medicine_id = request.form.get('medicine_id')
        price = float(request.form.get('price'))
        stock = int(request.form.get('stock'))
        
        # Check if already in inventory
        existing = StoreInventory.query.filter_by(store_id=current_user.id, medicine_id=medicine_id).first()
        if existing:
            existing.price = price
            existing.stock = stock
            flash('Inventory updated successfully.', 'success')
        else:
            new_inv = StoreInventory(store_id=current_user.id, medicine_id=medicine_id, price=price, stock=stock)
            db.session.add(new_inv)
            flash('Medicine added to your inventory.', 'success')
        db.session.commit()
        return redirect(url_for('store.inventory'))
        
    # Get current inventory
    inventories = StoreInventory.query.filter_by(store_id=current_user.id).all()
    
    # Get all globally available medicines to let them pick
    # Optimize by excluding ones they already have
    existing_med_ids = [inv.medicine_id for inv in inventories]
    available_medicines = Medicine.query.filter(~Medicine.id.in_(existing_med_ids) if existing_med_ids else True).all()
    
    return render_template('store_inventory.html', inventories=inventories, available_medicines=available_medicines)

@store_bp.route('/inventory/update/<int:inventory_id>', methods=['POST'])
@login_required
def update_inventory(inventory_id):
    if not isinstance(current_user, MedicalStore):
        return redirect(url_for('index'))
        
    inv = StoreInventory.query.get_or_404(inventory_id)
    if inv.store_id != current_user.id:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('store.inventory'))
        
    inv.price = float(request.form.get('price'))
    inv.stock = int(request.form.get('stock'))
    db.session.commit()
    flash(f'{inv.medicine.name} updated successfully.', 'success')
    return redirect(url_for('store.inventory'))

@store_bp.route('/order/update/<int:order_id>', methods=['POST'])
@login_required
def update_order_status(order_id):
    if not isinstance(current_user, MedicalStore):
        return redirect(url_for('index'))
        
    order = Order.query.get_or_404(order_id)
    if order.store_id != current_user.id:
        flash('Unauthorized action.', 'danger')
        
    new_status = request.form.get('status')
    if new_status in ['Pending', 'Processing', 'Out for Delivery', 'Delivered', 'Cancelled']:
        order.status = new_status
        db.session.commit()
        flash(f'Order #{order.id} status updated to {new_status}.', 'success')
        
    return redirect(url_for('store.dashboard'))

@store_bp.route('/profile/edit', methods=['POST'])
@login_required
def edit_profile():
    if not isinstance(current_user, MedicalStore):
        return redirect(url_for('index'))
    
    name = request.form.get('name')
    email = request.form.get('email')
    address = request.form.get('address')
    city = request.form.get('city')
    phone = request.form.get('phone')
    
    if name and email and address and city and phone:
        existing = MedicalStore.query.filter(MedicalStore.email == email, MedicalStore.id != current_user.id).first()
        if existing:
            flash('Error: Email address is already in use by another account.', 'danger')
        else:
            current_user.name = name
            current_user.email = email
            current_user.address = address
            current_user.city = city
            current_user.phone = phone
            db.session.commit()
            flash('Profile updated successfully!', 'success')
    else:
        flash('Invalid input provided. All fields are required.', 'warning')
        
    return redirect(url_for('store.dashboard'))

@store_bp.route('/profile/delete', methods=['POST'])
@login_required
def delete_profile():
    if not isinstance(current_user, MedicalStore):
        return redirect(url_for('index'))
        
    from models import StoreInventory, Order
    from flask_login import logout_user
    
    try:
        # Cascade logic for Medical Store
        # Unlink ongoing orders
        orders = Order.query.filter_by(store_id=current_user.id).all()
        for o in orders:
            o.store_id = None
            if o.status == 'Pending':
                o.status = 'Cancelled (Store Unavailable)'
                
        # Hard delete inventory mappings
        StoreInventory.query.filter_by(store_id=current_user.id).delete()
        
        # Hard delete the store
        db.session.delete(current_user)
        db.session.commit()
        
        logout_user()
        flash('Your store account and inventory have been permanently deleted.', 'info')
        return redirect(url_for('index'))
    except Exception as e:
        db.session.rollback()
        flash(f'An error occurred during account deletion: {str(e)}', 'danger')
        return redirect(url_for('store.dashboard'))
