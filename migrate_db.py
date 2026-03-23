from app import app
from models import db
from sqlalchemy import text

with app.app_context():
    with db.engine.connect() as conn:
        try:
            conn.execute(text("ALTER TABLE prescription ADD COLUMN status VARCHAR(20) DEFAULT 'Prescribed';"))
            print("Added status column.")
        except Exception as e:
            print(f"Could not add status column (may already exist): {e}")

        try:
            conn.execute(text("ALTER TABLE prescription ADD COLUMN start_date DATE;"))
            print("Added start_date column.")
        except Exception as e:
            print(f"Could not add start_date column (may already exist): {e}")
        
        # We need to make sure changes are committed since SQLAlchemy 2.0+ handles transactions differently
        try:
            conn.commit()
            print("Changes committed to database.")
        except AttributeError:
            # If older SQLAlchemy version, autocommit handles it
            pass
