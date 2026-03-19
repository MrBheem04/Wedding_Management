print("==========================================")
print("PYTHON IS ALIVE AND EXECUTING SCRIPTS")
print("==========================================")
import sys
import os
print(f"Version: {sys.version}")
print(f"CWD: {os.getcwd()}")
try:
    import flask
    print(f"Flask Version: {flask.__version__}")
except ImportError:
    print("ERROR: Flask is NOT installed.")
except Exception as e:
    print(f"ERROR: Flask import failed: {e}")

try:
    import flask_sqlalchemy
    print("Flask-SQLAlchemy: OK")
except ImportError:
    print("ERROR: Flask-SQLAlchemy is NOT installed.")

input("\nSuccess! Python is working. Press Enter to close...")
