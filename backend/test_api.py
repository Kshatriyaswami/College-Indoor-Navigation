import requests
import json

url = "http://localhost:5001/api/visitor-log"
payload = {
    "name": "Test User",
    "mobile": "9999999999",
    "entry_point": "Main Entrance"
}
headers = {'Content-Type': 'application/json'}

try:
    print(f"Sending POST to {url}...")
    response = requests.post(url, headers=headers, data=json.dumps(payload))
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
except Exception as e:
    print(f"Error: {e}")
