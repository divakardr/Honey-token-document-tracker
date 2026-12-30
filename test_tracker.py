"""
test_tracker.py
===============
A simple test script to:
1. Generate a honey token via the API
2. Simulate an attacker opening the document (triggers the tracking URL)
3. Check the access log

Run AFTER starting the Flask server:
    python app.py          (in one terminal)
    python test_tracker.py (in another terminal)
"""

import requests
import json
import time

BASE_URL = "http://127.0.0.1:5000"


def separator(title=""):
    print("\n" + "="*60)
    if title:
        print(f"  {title}")
        print("="*60)


def step1_generate_token(doc_name="Top_Secret_Report.pdf"):
    separator("STEP 1: Generate a Honey Token")
    response = requests.post(f"{BASE_URL}/generate", json={"doc_name": doc_name})
    data = response.json()
    print(f"  Document    : {data['doc_name']}")
    print(f"  Token ID    : {data['token_id']}")
    print(f"  Tracking URL: {data['tracking_url']}")
    print(f"  Pixel URL   : {data['pixel_url']}")
    return data


def step2_simulate_attacker(pixel_url):
    separator("STEP 2: Simulating Attacker Opening Document...")
    print(f"  Fetching: {pixel_url}")
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0",
        "X-Forwarded-For": "203.0.113.42"   # Simulated attacker IP
    }
    response = requests.get(pixel_url, headers=headers)
    print(f"  Response: {response.status_code} (pixel returned silently)")
    print("  ⚠️  Tracking event fired!")


def step3_check_logs():
    separator("STEP 3: Check Access Logs")
    response = requests.get(f"{BASE_URL}/api/logs")
    logs = response.json()
    if logs:
        latest = logs[-1]
        print(f"  Event ID  : {latest['event_id']}")
        print(f"  Document  : {latest['doc_name']}")
        print(f"  IP Addr   : {latest['ip_address']}")
        print(f"  Timestamp : {latest['timestamp']}")
        print(f"  User Agent: {latest['user_agent']}")
        print(f"  Alert     : {latest['alert']}")
    else:
        print("  No logs found.")


if __name__ == "__main__":
    print("\n🍯 Honey-Token Document Tracker — Test Script")
    print("Make sure the Flask server is running: python app.py\n")

    try:
        token_data = step1_generate_token("Confidential_Financial_Report_Q4.pdf")
        time.sleep(0.5)
        step2_simulate_attacker(token_data["pixel_url"])
        time.sleep(0.5)
        step3_check_logs()
        separator("✅ TEST COMPLETE")
        print("  Open http://127.0.0.1:5000 to see the alert in the dashboard.")
    except requests.exceptions.ConnectionError:
        print("\n[ERROR] Could not connect to Flask server.")
        print("        Start it first with: python app.py")
