import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'supersecretkey'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///smartwedding.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = 'static/uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024
    GOOGLE_MAPS_API_KEY = os.environ.get('GOOGLE_MAPS_API_KEY', 'YOUR_API_KEY_HERE')
    
    
    # --- EMAIL SETTINGS (EDIT THESE TO SOLVE THE ISSUE) ---
    MAIL_SERVER = 'smtp.gmail.com'
    MAIL_PORT = 587
    MAIL_USE_TLS = True
    MAIL_USERNAME = 'hellosmartwedding@gmail.com'  # <-- CHANGE THIS to your real Gmail
    MAIL_PASSWORD = 'nkns xaia dvsx kkdr'
    MAIL_DEFAULT_SENDER = 'hellosmartwedding@gmail.com' # <-- CHANGE THIS too

    # RSA Key config (if needed in future)
    RSA_PUBLIC_KEY = None

    # Debug / Dev settings
    OTP_DEBUG_MODE = False # Disabled so that actual emails are sent using Gmail SMTP credentials!
