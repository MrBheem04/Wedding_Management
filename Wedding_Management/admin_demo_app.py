import json
from flask import Flask, render_template

app = Flask(__name__)

# Mock/Static Data stored in Python lists
MOCK_BOOKINGS = [
    {
        "id": "BK101",
        "event_name": "Sharma Wedding",
        "hall_name": "Rudra Banquet Hall",
        "event_date": "2026-03-15",
        "status": "Upcoming",
        "payment_status": "Paid",
        "revenue": 50000
    },
    {
        "id": "BK102",
        "event_name": "Tech Conference 2026",
        "hall_name": "Kailash Party Plot",
        "event_date": "2026-04-10",
        "status": "Upcoming",
        "payment_status": "Pending",
        "revenue": 100000
    },
    {
        "id": "BK103",
        "event_name": "Anniversary Gala",
        "hall_name": "Rudra Banquet Hall",
        "event_date": "2026-05-20",
        "status": "Upcoming",
        "payment_status": "Paid",
        "revenue": 30000
    },
    {
        "id": "BK099",
        "event_name": "Patel Reception",
        "hall_name": "Grand Palace",
        "event_date": "2026-01-10",
        "status": "Past",
        "payment_status": "Paid",
        "revenue": 80000
    },
    {
        "id": "BK098",
        "event_name": "New Year Bash",
        "hall_name": "Kailash Party Plot",
        "event_date": "2025-12-31",
        "status": "Past",
        "payment_status": "Paid",
        "revenue": 120000
    },
    {
        "id": "BK097",
        "event_name": "Corporate Meet",
        "hall_name": "Grand Palace",
        "event_date": "2025-11-15",
        "status": "Past",
        "payment_status": "Paid",
        "revenue": 45000
    }
]

@app.route('/')
def index():
    # Pass data to the frontend
    # Convert bookings to JSON so JavaScript can handle sorting and dynamic filtering
    bookings_json = json.dumps(MOCK_BOOKINGS)
    return render_template('admin_dashboard_demo.html', bookings_json=bookings_json)

if __name__ == '__main__':
    # Run on a different port than the main app (if it's running)
    app.run(debug=True, port=5001)
