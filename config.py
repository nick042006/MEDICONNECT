import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'super-secret-mediconnect-key'

    # Render provides DATABASE_URL starting with postgres:// but SQLAlchemy requires postgresql://
    _db_url = os.environ.get('DATABASE_URL') or 'mysql+pymysql://root:sudha9820%40@localhost/mediconnect'
    if _db_url.startswith('postgres://'):
        _db_url = _db_url.replace('postgres://', 'postgresql://', 1)
    SQLALCHEMY_DATABASE_URI = _db_url

    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', 'uploads')
