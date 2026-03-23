from app import app
from models import db, bcrypt, Doctor, Patient, MedicalStore, Medicine, StoreInventory
import random

def seed_database():
    with app.app_context():
        print("Clearing old demo data if it exists...")

        # Find and wipe existing demo elements
        old_stores = MedicalStore.query.filter(MedicalStore.email.like('%@demo.com')).all()
        for s in old_stores:
            StoreInventory.query.filter_by(store_id=s.id).delete()
            db.session.delete(s)
            
        Doctor.query.filter(Doctor.email.like('%@demo.com')).delete()
        Patient.query.filter(Patient.email.like('%@demo.com')).delete()
        db.session.commit()
        
        # 1. Dummy Patients
        demo_patient_email = "patient@demo.com"
        if not Patient.query.filter_by(email=demo_patient_email).first():
            hashed_pw = bcrypt.generate_password_hash("password123").decode('utf-8')
            demo_patient = Patient(name="Demo Patient", email=demo_patient_email, password_hash=hashed_pw)
            db.session.add(demo_patient)
            print("Added Demo Patient")
            
        # 2. Doctors
        doctors_data = [
            {"name": "Dr. Rajesh Mehta", "spec": "Cardiologist", "city": "Mumbai", "exp": 16, "rank": "Alpha", "email": "rajesh.m@demo.com"},
            {"name": "Dr. Priya Sharma", "spec": "Neurologist", "city": "Delhi", "exp": 12, "rank": "Alpha", "email": "priya.s@demo.com"},
            {"name": "Dr. Amit Patel", "spec": "Pediatrician", "city": "Pune", "exp": 8, "rank": "Beta", "email": "amit.p@demo.com"},
            {"name": "Dr. Sneha Reddy", "spec": "Dermatologist", "city": "Bangalore", "exp": 6, "rank": "Beta", "email": "sneha.r@demo.com"},
            {"name": "Dr. Vikram Singh", "spec": "Orthopedics", "city": "Hyderabad", "exp": 4, "rank": "Gamma", "email": "vikram.s@demo.com"},
            {"name": "Dr. Anjali Desai", "spec": "General Physician", "city": "Mumbai", "exp": 10, "rank": "Beta", "email": "anjali.d@demo.com"},
            {"name": "Dr. Rahul Verma", "spec": "Psychiatrist", "city": "Delhi", "exp": 3, "rank": "Gamma", "email": "rahul.v@demo.com"},
            {"name": "Dr. Kavita Iyer", "spec": "ENT Specialist", "city": "Pune", "exp": 20, "rank": "Alpha", "email": "kavita.i@demo.com"},
            {"name": "Dr. Sanjay Gupta", "spec": "Gynecologist", "city": "Bangalore", "exp": 7, "rank": "Beta", "email": "sanjay.g@demo.com"},
            {"name": "Dr. Neha Joshi", "spec": "Oncologist", "city": "Hyderabad", "exp": 18, "rank": "Alpha", "email": "neha.j@demo.com"}
        ]
        
        for d in doctors_data:
            if not Doctor.query.filter_by(email=d['email']).first():
                hashed_pw = bcrypt.generate_password_hash("password123").decode('utf-8')
                doc = Doctor(
                    name=d['name'],
                    specialization=d['spec'],
                    city=d['city'],
                    experience=d['exp'],
                    email=d['email'],
                    password_hash=hashed_pw,
                    medical_license=f"LIC-{random.randint(10000, 99999)}",
                    is_verified=True,
                    rank=d['rank']
                )
                db.session.add(doc)
                print(f"Added Doctor: {d['name']}")

        # 3. Medical Stores
        stores_data = [
            {"name": "Apollo Pharmacy", "city": "Mumbai", "address": "Andheri West", "phone": "9876543210", "email": "mumbai@demo.com"},
            {"name": "Wellness Forever", "city": "Pune", "address": "Koregaon Park", "phone": "9876543211", "email": "pune@demo.com"},
            {"name": "MedPlus", "city": "Delhi", "address": "Connaught Place", "phone": "9876543212", "email": "delhi@demo.com"},
            {"name": "Netmeds Store", "city": "Bangalore", "address": "Indiranagar", "phone": "9876543213", "email": "bangalore@demo.com"},
            {"name": "Sanjeevani Medico", "city": "Hyderabad", "address": "Banjara Hills", "phone": "9876543214", "email": "hyderabad@demo.com"}
        ]

        store_objects = []
        for s in stores_data:
            existing_store = MedicalStore.query.filter_by(email=s['email']).first()
            if not existing_store:
                hashed_pw = bcrypt.generate_password_hash("password123").decode('utf-8')
                store = MedicalStore(
                    name=s['name'],
                    email=s['email'],
                    password_hash=hashed_pw,
                    address=s['address'],
                    city=s['city'],
                    phone=s['phone'],
                    license_number=f"PHXRX-{random.randint(10000, 99999)}",
                    is_verified=True
                )
                db.session.add(store)
                store_objects.append(store)
                print(f"Added Store: {s['name']}")
            else:
                store_objects.append(existing_store)

        # 4. Medicines
        medicines_data = [
            {"name": "Amoxicillin 500mg", "desc": "Antibiotic used to treat a number of bacterial infections.", "price": 12.99},
            {"name": "Lisinopril 10mg", "desc": "Used to treat high blood pressure, heart failure, and after heart attacks.", "price": 8.49},
            {"name": "Metformin 500mg", "desc": "First-line medication for the treatment of type 2 diabetes.", "price": 5.99},
            {"name": "Albuterol Inhaler", "desc": "Used to treat asthma and COPD.", "price": 25.00},
            {"name": "Omeprazole 20mg", "desc": "Proton pump inhibitor used to treat GERD and peptic ulcer disease.", "price": 15.50},
            {"name": "Atorvastatin 40mg", "desc": "Statin medication used to prevent cardiovascular disease.", "price": 18.25},
            {"name": "Sertraline 50mg", "desc": "Antidepressant of the selective serotonin reuptake inhibitor class.", "price": 14.75},
            {"name": "Azithromycin 250mg", "desc": "Antibiotic used for the treatment of a number of bacterial infections.", "price": 22.00},
            {"name": "Ibuprofen 400mg", "desc": "Nonsteroidal anti-inflammatory drug used for treating pain, fever, and inflammation.", "price": 6.99},
            {"name": "Loratadine 10mg", "desc": "Antihistamine used to treat allergies.", "price": 9.50}
        ]

        med_objects = []
        for m in medicines_data:
            existing_med = Medicine.query.filter_by(name=m['name']).first()
            if not existing_med:
                med = Medicine(
                    name=m['name'],
                    description=m['desc'],
                    price=m['price'],
                    stock=random.randint(50, 500)
                )
                db.session.add(med)
                med_objects.append(med)
                print(f"Added Medicine: {m['name']}")
            else:
                med_objects.append(existing_med)
                
        # Flush so we have IDs
        db.session.flush()

        # 5. Store Inventory
        # Assign 4-8 random medicines to each store
        for store in store_objects:
            # Check if store already has inventory
            if StoreInventory.query.filter_by(store_id=store.id).first() is None:
                num_meds = random.randint(4, 8)
                selected_meds = random.sample(med_objects, num_meds)
                for med in selected_meds:
                    # Slight price variation per store
                    price_variance = med.price * random.uniform(0.9, 1.1)
                    inv = StoreInventory(
                        store_id=store.id,
                        medicine_id=med.id,
                        price=round(price_variance, 2),
                        stock=random.randint(10, 100)
                    )
                    db.session.add(inv)
                print(f"Added inventory for {store.name}")

        db.session.commit()
        print("Demo data seeded successfully! All accounts use password: 'password123'")

if __name__ == '__main__':
    seed_database()
