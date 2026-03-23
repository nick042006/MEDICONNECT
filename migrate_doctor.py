from app import app, db
from sqlalchemy import text

def alter_db():
    with app.app_context():
        try:
            # Check if columns exist by trying to select them
            db.session.execute(text("SELECT medical_license FROM doctor LIMIT 1"))
            print("Columns already exist.")
        except Exception:
            # If error, columns don't exist -> we add them
            db.session.rollback()
            try:
                print("Adding medical_license and is_verified columns...")
                db.session.execute(text("ALTER TABLE doctor ADD COLUMN medical_license VARCHAR(50)"))
                db.session.execute(text("ALTER TABLE doctor ADD COLUMN is_verified BOOLEAN DEFAULT 0"))
                db.session.commit()
                print("Columns added successfully.")
            except Exception as e:
                print("Error altering table:", e)

if __name__ == '__main__':
    alter_db()
