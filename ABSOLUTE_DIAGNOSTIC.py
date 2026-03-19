import socket
import sys
import os
import time

LOG_FILE = "FINAL_DIAGNOSTIC_LOG.txt"

def log(msg):
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
    full_msg = f"[{timestamp}] {msg}"
    print(full_msg)
    with open(LOG_FILE, "a") as f:
        f.write(full_msg + "\n")

if os.path.exists(LOG_FILE):
    os.remove(LOG_FILE)

log("--- ABSOLUTE DIAGNOSTIC START ---")
log(f"Python Version: {sys.version}")
log(f"Current Directory: {os.getcwd()}")

# Test 1: Network Binding (No external libraries)
log("Test 1: Attempting to bind a raw socket to 127.0.0.1:8888...")
try:
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind(('127.0.0.1', 8888))
    log("SUCCESS: Socket bound to 127.0.0.1:8888")
    s.close()
except Exception as e:
    log(f"FAILURE: Could not bind socket: {e}")

# Test 2: Library Availability
log("Test 2: Checking Flask...")
try:
    import flask
    log(f"SUCCESS: Flask {flask.__version__} is available.")
except ImportError:
    log("FAILURE: Flask is NOT installed.")
except Exception as e:
    log(f"FAILURE: Error importing Flask: {e}")

log("Test 3: Checking SQLAlchemy...")
try:
    import flask_sqlalchemy
    log("SUCCESS: Flask-SQLAlchemy is available.")
except ImportError:
    log("FAILURE: Flask-SQLAlchemy is NOT installed.")

log("--- DIAGNOSTIC COMPLETE ---")
log("Please check if http://127.0.0.1:8888 was ever reachable (it shouldn't be since we closed it).")
log("If this script finished, Python is working.")
