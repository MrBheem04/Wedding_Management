import requests
from bs4 import BeautifulSoup
import re

session = requests.Session()

# 1. Hit /forgot-password
print("1. Requesting OTP for customer@email.com (assuming it exists, or use admin@smartwedding.com)")
data = {'email': 'admin@smartwedding.com'}
resp1 = session.post('http://127.0.0.1:5000/forgot-password', data=data)
print("Response URL:", resp1.url)

# In a real scenario we'd get the OTP from email. The server printed it to its stdout.
# I will check if the flash message is present
print("Flash message:", "OTP has been sent" in resp1.text)
