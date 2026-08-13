import requests
import json
import random
from datetime import datetime, timedelta

BASE_URL = "http://localhost:5000"

def seed_donors_recipients():
    # 1. Get all persons to find potential donors/recipients
    try:
        response = requests.get(f"{BASE_URL}/total_persons")
        persons = response.json()
        if not persons:
            print("No persons found. Run seed_data.py first.")
            return
        
        print(f"Found {len(persons)} persons.")

        # 2. Register Donors
        # We'll make the first 2 persons donors
        for i in range(min(2, len(persons))):
            person = persons[i]
            print(f"Registering donor: {person['name']} ({person['aadhar']})")
            
            donation_data = {
                "aadhar": person['aadhar'],
                "bloodType": person['bloodType'],
                "donationDate": datetime.now().strftime("%Y-%m-%d"),
                "units": 1
            }
            
            resp = requests.post(f"{BASE_URL}/donor", json=donation_data)
            if resp.status_code == 201:
                print(f"  Success: {resp.json()['message']}")
            else:
                print(f"  Failed: {resp.text}")

        # 3. Register Recipients
        # We'll make the next person a recipient
        if len(persons) > 2:
            person = persons[2]
            print(f"Registering recipient: {person['name']} ({person['aadhar']})")
            
            # Use a blood type that we just donated (e.g. from first person)
            # But we need to match blood type. Let's just request their own blood type for simplicity of testing API
            # Ideally we check stock, but the API allows request even if stock is low (commented out check in app.py)
            
            recipient_data = {
                "aadhar": person['aadhar'],
                "bloodType": person['bloodType'],
                "donationDate": datetime.now().strftime("%Y-%m-%d"),
                "units": 1
            }
            
            resp = requests.post(f"{BASE_URL}/receive", json=recipient_data)
            if resp.status_code == 201:
                print(f"  Success: {resp.json()['message']}")
            else:
                print(f"  Failed: {resp.text}")

    except Exception as e:
        print(f"Error seeding donors/recipients: {e}")

if __name__ == "__main__":
    seed_donors_recipients()
