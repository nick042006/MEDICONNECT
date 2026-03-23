from app import app
from models import db, Doctor
from io import BytesIO

def run_test():
    with app.test_client() as client:
        with app.app_context():
            # Create a mock doctor or find one
            doc = Doctor.query.first()
            if not doc:
                print("No doctor found. Cannot test.")
                return
            
            # Using flask-login's testing ability or bypassing it.
            # Easiest way to bypass login_required in this test is to inject the user into the session.
            with client.session_transaction() as sess:
                sess['_user_id'] = f"doctor_{doc.id}"  # Assuming this matches user_loader
                
            # Now POST the image
            data = {
                'profile_image': (BytesIO(b'fake image data'), 'test_avatar.jpg')
            }
            try:
                response = client.post('/doctor/update_profile_image', data=data, content_type='multipart/form-data', follow_redirects=False)
                print(f"Status Code: {response.status_code}")
                if response.status_code >= 400:
                    print(response.get_data(as_text=True))
                else:
                    print("Test successful. Endpoint returned ", response.status_code)
            except Exception as e:
                import traceback
                print("Exception caught during POST:")
                traceback.print_exc()

if __name__ == '__main__':
    run_test()
