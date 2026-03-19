import sys
import os
import traceback

def log(msg):
    with open("startup_debug.txt", "a") as f:
        f.write(f"{msg}\n")
    print(msg)

if os.path.exists("startup_debug.txt"):
    os.remove("startup_debug.txt")

log("=== STARTUP LOG ===")
log(f"Python path: {sys.path}")

try:
    log("Importing wedding_v2...")
    import wedding_v2
    log(f"Imported wedding_v2 from {wedding_v2.__file__}")
    
    log("Creating app...")
    from wedding_v2 import create_app
    app = create_app()
    log("App created successfully.")
    
    log("Starting app on 5007...")
    app.run(debug=False, port=5007, host='127.0.0.1')
    
except Exception as e:
    log("!!! CRITICAL ERROR !!!")
    log(str(e))
    log(traceback.format_exc())
