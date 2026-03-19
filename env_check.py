import os
import sys

def check():
    print("-" * 40)
    print("FLASK APP DIAGNOSTIC")
    print("-" * 40)
    print(f"Python executable: {sys.executable}")
    print(f"Python version: {sys.version}")
    print(f"Current Directory: {os.getcwd()}")
    
    print("\n--- Files in Root ---")
    files = os.listdir('.')
    for f in files:
        if f.endswith('.py') or f.endswith('.bat'):
            size = os.path.getsize(f)
            print(f"{f:25} | {size:6} bytes")

    print("\n--- Testing Libraries ---")
    libs = ['flask', 'flask_sqlalchemy', 'flask_login', 'werkzeug', 'Crypto']
    for lib in libs:
        try:
            __import__(lib)
            print(f"{lib:15}: OK")
        except ImportError as e:
            print(f"{lib:15}: FAILED ({e})")

    print("\n--- Trying to import Project App ---")
    try:
        # Check if we can see the 'app' folder
        if os.path.isdir('app') and os.path.exists('app/__init__.py'):
            print("Modular 'app/' folder found.")
            # We don't import yet to avoid collision crash
        else:
            print("!! ERROR: Modular 'app/' folder NOT found or missing __init__.py")
    except Exception as e:
        print(f"File system check failed: {e}")

    print("-" * 40)
    print("Diagnostic Complete.")

if __name__ == "__main__":
    check()
