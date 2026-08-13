import requests
import json

BASE_URL = "http://localhost:5000"

def test_endpoint(endpoint):
    try:
        response = requests.get(f"{BASE_URL}{endpoint}")
        if response.status_code == 200:
            print(f"SUCCESS: {endpoint}")
            data = response.json()
            if isinstance(data, list) and len(data) > 0:
                print(f"  Sample data: {data[0]}")
            else:
                print(f"  Data: {data}")
        else:
            print(f"FAILURE: {endpoint} returned {response.status_code}")
            print(f"  Error: {response.text}")
    except Exception as e:
        print(f"EXCEPTION: {endpoint} - {e}")

if __name__ == "__main__":
    print("Testing Dashboard APIs...")
    test_endpoint("/addresses")
    test_endpoint("/donors")
    test_endpoint("/recipients")
