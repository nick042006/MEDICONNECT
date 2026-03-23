from app import app
from models import db
from sqlalchemy import text

with app.app_context():
    with db.engine.connect() as conn:
        try:
            conn.execute(text("ALTER TABLE doctor ADD COLUMN profile_image VARCHAR(255) DEFAULT 'default_avatar.png';"))
            print("Added profile_image column to doctor table.")
        except Exception as e:
            print(f"Could not add profile_image column (may already exist): {e}")

        try:
            conn.commit()
            print("Changes committed to database.")
        except AttributeError:
            pass
