from http.server import HTTPServer, BaseHTTPRequestHandler

class SimpleHTTPRequestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b'Server is working!')

if __name__ == '__main__':
    print("Starting minimal server on 5006...")
    httpd = HTTPServer(('127.0.0.1', 5006), SimpleHTTPRequestHandler)
    httpd.serve_forever()
