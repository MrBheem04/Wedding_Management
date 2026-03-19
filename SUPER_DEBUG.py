import os
import sys
import socket

status_file = "SUPER_STATUS.txt"

def log(msg):
    with open(status_file, "a") as f:
        f.write(msg + "\n")
    print(msg)

if os.path.exists(status_file):
    os.remove(status_file)

log("--- PYTHON EXECUTION TEST ---")
log(f"Time: {socket.gethostname()}")
log(f"Executable: {sys.executable}")
log(f"CWD: {os.getcwd()}")

try:
    log("Attempting to bind to port 8999 (totally new port)...")
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind(('127.0.0.1', 8999))
    log("SUCCESS: Port 8999 bound.")
    s.close()
except Exception as e:
    log(f"FAILURE: Could not bind port 8999: {e}")

log("--- TEST COMPLETE ---")
