import requests
import json

url = "http://localhost:5000/update_person/123456789012"
data = {
    "name": "Aarav Sharma Updated",
    "dob": "1990-05-15",
    "gender": "M",
    "bloodType": "A+"
}

try:
    response = requests.put(url, json=data)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")
except Exception as e:
    print(f"Error: {e}")
