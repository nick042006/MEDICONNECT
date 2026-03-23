from app import app, db
from models import Medicine

with app.app_context():
    db.create_all()
    
    # Check if medicines already exist
    if Medicine.query.count() == 0:
        medicines = [
            Medicine(name="Paracetamol 500mg", description="Pain reliever and a fever reducer.", price=5.0, stock=100, image_url="https://images.unsplash.com/photo-1584308666744-24d5c474f2ae?auto=format&fit=crop&q=80&w=400"),
            Medicine(name="Amoxicillin 250mg", description="Antibiotic used to treat a number of bacterial infections.", price=12.5, stock=50, image_url="https://images.unsplash.com/photo-1628771065518-0d82f1938462?auto=format&fit=crop&q=80&w=400"),
            Medicine(name="Ibuprofen 400mg", description="Nonsteroidal anti-inflammatory drug (NSAID).", price=8.0, stock=80, image_url="https://images.unsplash.com/photo-1471864190281-a93a3070b6de?auto=format&fit=crop&q=80&w=400"),
            Medicine(name="Vitamin C 1000mg", description="Dietary supplement for immune support.", price=15.0, stock=200, image_url="https://images.unsplash.com/photo-1577401239170-897942555fb3?auto=format&fit=crop&q=80&w=400"),
            Medicine(name="Cough Syrup 100ml", description="Temporarily relieves cough due to minor throat and bronchial irritation.", price=10.0, stock=60, image_url="https://images.unsplash.com/photo-1550572017-edb14068565f?auto=format&fit=crop&q=80&w=400"),
            Medicine(name="Band-Aids Pack", description="Adhesive bandages for minor cuts and scrapes.", price=3.5, stock=150, image_url="https://images.unsplash.com/photo-1603514457783-05b1c5a9ab35?auto=format&fit=crop&q=80&w=400")
        ]
        db.session.bulk_save_objects(medicines)
        db.session.commit()
        print("Sample medicines added successfully.")
    else:
        print("Medicines ALREADY EXIST. Skipping seed.")
