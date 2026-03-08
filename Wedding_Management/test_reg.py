import requests

session = requests.Session()
data = {
    'name': 'Test User',
    'email': 'customer@example.com',
    'password': 'password123',
    'role': 'customer'
}

print("Attempt 1 (should succeed or say email exists):")
resp1 = session.post('http://127.0.0.1:5000/register', data=data)
print("Response URL:", resp1.url)
print("Response Text Snippet:", resp1.text[:200])

print("\nAttempt 2 (should definitely say email exists):")
resp2 = session.post('http://127.0.0.1:5000/register', data=data)
print("Response URL:", resp2.url)
print("Response Text Snippet:", resp2.text[:200])
