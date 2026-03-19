import os
import sys
import socket
import traceback

def diagnostic():
    log_file = "diagnostic_results.txt"
    with open(log_file, "w") as f:
        f.write("=== System Diagnostic ===\n")
        f.write(f"Python: {sys.version}\n")
        f.write(f"CWD: {os.getcwd()}\n\n")
        
        f.write("=== Directory Listing ===\n")
        try:
            for item in os.listdir('.'):
                f.write(f"{item}\n")
        except Exception as e:
            f.write(f"Error listdir: {e}\n")
        
        f.write("\n=== Testing Imports ===\n")
        try:
            import flask
            f.write("Flask: OK\n")
        except Exception as e:
            f.write(f"Flask: FAILED - {e}\n")
            
        try:
            # Check for collision
            sys.path.insert(0, os.getcwd())
            import app
            f.write(f"Import 'app' location: {app.__file__}\n")
            from app import create_app
            f.write("from app import create_app: OK\n")
        except Exception as e:
            f.write(f"Import 'app' FAILED: {e}\n")
            f.write(traceback.format_exc())

        f.write("\n=== Testing Port 5005 ===\n")
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            s.bind(("127.0.0.1", 5005))
            f.write("Port 5005 is available\n")
        except Exception as e:
            f.write(f"Port 5005 is BLOCKED: {e}\n")
        finally:
            s.close()

if __name__ == "__main__":
    diagnostic()
