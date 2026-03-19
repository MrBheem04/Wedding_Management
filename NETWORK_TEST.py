import http.server
import socketserver
import os

PORT = 9999
Handler = http.server.SimpleHTTPRequestHandler

print("\n" + "#"*50)
print(f"RAW NETWORK TEST - STARTING ON PORT {PORT}")
print("THIS DOES NOT USE FLASK. IT USES ONLY BASIC PYTHON.")
print("#"*50 + "\n")

try:
    with socketserver.TCPServer(("", PORT), Handler) as httpd:
        print(f"Server ACTIVE! Go to http://127.0.0.1:{PORT}")
        print("Press Ctrl+C to stop.")
        httpd.serve_forever()
except Exception as e:
    print(f"NETWORK FAILURE: {e}")
    input("Press Enter to close...")
