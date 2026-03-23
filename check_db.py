import requests
from io import BytesIO

# Let's write a quick script to test the /update_profile_image endpoint
# But we need a logged-in session. It's hard to mock.
# Instead, let's just inspect the Doctor model in DB to see if anything is malformed.
from app import app
from models import db, Doctor

with app.app_context():
    docs = Doctor.query.all()
    for d in docs:
        print(f"Doctor {d.id}: {d.name}, image={d.profile_image}")
