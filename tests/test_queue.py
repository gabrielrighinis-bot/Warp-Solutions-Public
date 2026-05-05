#!/usr/bin/env python3
"""
Test suite pour la queue de generation
"""

import requests
import json
import time

SERVER_URL = "http://localhost:5000"

print("\n" + "="*70)
print("TEST QUEUE SYSTEM")
print("="*70 + "\n")

# Test 1: GET queue status
print("[TEST 1] GET /api/queue/status")
try:
    resp = requests.get(f"{SERVER_URL}/api/queue/status", timeout=5)
    print(f"Status: {resp.status_code}")
    print(f"Response: {json.dumps(resp.json(), indent=2)}")
except Exception as e:
    print(f"[ERROR] {e}")

# Test 2: POST add task
print("\n[TEST 2] POST /api/queue/add")
try:
    payload = {
        "title": "Test Brochure 1",
        "description": "Test generation avec 5 photos",
        "images": ["photo1.jpg", "photo2.jpg", "photo3.jpg", "photo4.jpg", "photo5.jpg"],
        "property_data": {
            "reference": "TEST-001",
            "price": "250000€",
            "rooms": 3
        }
    }
    resp = requests.post(f"{SERVER_URL}/api/queue/add", json=payload, timeout=5)
    print(f"Status: {resp.status_code}")
    data = resp.json()
    print(f"Response: {json.dumps(data, indent=2)}")
    task_id = data.get("task_id")
except Exception as e:
    print(f"[ERROR] {e}")
    task_id = None

# Test 3: GET specific task status
if task_id:
    print(f"\n[TEST 3] GET /api/queue/task/{task_id}")
    try:
        resp = requests.get(f"{SERVER_URL}/api/queue/task/{task_id}", timeout=5)
        print(f"Status: {resp.status_code}")
        print(f"Response: {json.dumps(resp.json(), indent=2)}")
    except Exception as e:
        print(f"[ERROR] {e}")

# Test 4: Poll queue status
print("\n[TEST 4] POLL queue status (5 iterations)")
for i in range(5):
    try:
        resp = requests.get(f"{SERVER_URL}/api/queue/status", timeout=5)
        data = resp.json()
        pending = data.get("pending", 0)
        current = data.get("current", None)
        current_title = current.get("title") if current else "NONE"
        print(f"  [{i+1}] EN_COURS: {current_title} | EN_ATTENTE: {pending}")
        time.sleep(1)
    except Exception as e:
        print(f"  [{i+1}] ERROR: {e}")

print("\n" + "="*70)
print("Tests termines")
print("="*70 + "\n")
