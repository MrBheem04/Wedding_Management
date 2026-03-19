from app import create_app

app = create_app()

if __name__ == '__main__':
    print("\n" + "="*50)
    print("SIMPLE RUN - STARTING FLASK")
    print("="*50)
    print("If you can see this, Flask is trying to start...")
    app.run(debug=True, port=5000)
