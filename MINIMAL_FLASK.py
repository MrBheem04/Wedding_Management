from flask import Flask
app = Flask(__name__)

@app.route('/')
def hello():
    return "<h1>SERVER IS WORKING!</h1><p>If you see this, your Flask environment is finally working correctly.</p>"

if __name__ == "__main__":
    print("\n" + "="*50)
    print("MINIMAL FLASK TEST IS STARTING...")
    print("IF THIS HANGS, YOUR FLASK INSTALLATION IS BROKEN.")
    print("="*50 + "\n")
    app.run(debug=True, port=9000)
