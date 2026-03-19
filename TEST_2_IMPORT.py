print("STEP 2: TESTING IMPORTS...")
try:
    import flask
    print("Flask: OK")
    import flask_sqlalchemy
    print("SQLAlchemy: OK")
    import flask_login
    print("Login: OK")
    print("\nALL CORE IMPORTS ARE WORKING!")
except Exception as e:
    print(f"\nIMPORT FAILED: {e}")

input("\nPress Enter to close...")
