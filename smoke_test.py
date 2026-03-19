import sys
print("1. Python Start: OK")

try:
    import flask
    print("2. Flask Import: OK")
except Exception as e:
    print(f"2. Flask Import: FAILED ({e})")

try:
    import flask_sqlalchemy
    print("3. SQLAlchemy Import: OK")
except Exception as e:
    print(f"3. SQLAlchemy Import: FAILED ({e})")

try:
    from app import create_app
    print("4. Project 'app' Package Import: OK")
except Exception as e:
    print(f"4. Project 'app' Package Import: FAILED ({e})")
    print("   Note: If this fails with ImportError, it's likely a collision with a root app.py file.")

print("\n--- Smoke Test Finished ---")
