import os
import sys

def repair():
    print("=== Antigravity Repair Tool ===")
    
    # Files that MUST be removed from root to avoid collisions
    collisions = ['app.py', 'check_seeding.py', 'db_test.py', 'debug.txt', 'trace.log']
    
    for f in collisions:
        if os.path.exists(f):
            try:
                os.rename(f, f + ".old")
                print(f"Neutralized {f} -> {f}.old")
            except Exception as e:
                print(f"Could not neutralize {f}: {e}")

    print("\nAttempting to start the server on port 8080...")
    print("If you see an error about 'app' not found, it means the root app.py is still causing trouble.")
    
    # Try to start the modular app
    try:
        from app import create_app, db
        app = create_app()
        with app.app_context():
            db.create_all()
        print("If you can see this, Flask is trying to start...")
        app.run(debug=True, port=5000)
    except Exception as e:
        print(f"\nCRITICAL ERROR: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    repair()
