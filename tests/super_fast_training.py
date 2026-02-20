#!/usr/bin/env python3
"""
Super Fast Training Loop - 5 Iterations

Minimal test to verify continuous improvement.
"""

import requests
import json
from datetime import datetime
import time

API = "http://localhost:5000/api/honeypot/"
KEY = "test_key_123"

# Just 2 scenarios, 2 messages each - super fast
SCENARIOS = [
    {'name': 'bank', 'msgs': ["URGENT: Account blocked. UPI: scam@ybl", "Call +91 98765 43210"]},
    {'name': 'lottery', 'msgs': ["Won lottery! Pay fee. http://scam.com", "UPI: lottery@oksbi"]}
]

def test(msg):
    try:
        r = requests.post(API, headers={'x-api-key': KEY, 'Content-Type': 'application/json'},
            json={'sessionId': f'train_{time.time()}', 'message': {'sender': 'scammer', 'text': msg, 'timestamp': int(time.time()*1000)},
                'conversationHistory': [], 'metadata': {}}, timeout=60)
        return r.json()
    except: return {}

print("="*60)
print("FAST TRAINING LOOP - 5 ITERATIONS")
print("="*60)

results = []
for i in range(1, 6):
    print(f"\nIteration {i}/5:")
    detected = 0
    total = 0
    for s in SCENARIOS:
        for msg in s['msgs']:
            resp = test(msg)
            if resp.get('scamDetected'): detected += 1
            total += 1
            print(f"  {s['name']}: {'DETECTED' if resp.get('scamDetected') else 'missed'} ({resp.get('confidence', 0):.2f})")
    
    rate = detected/total if total else 0
    results.append({'iter': i, 'rate': rate, 'detected': detected, 'total': total})
    print(f"  -> {detected}/{total} ({rate*100:.0f}%)")
    time.sleep(0.5)

# Summary
print("\n" + "="*60)
print("SUMMARY")
print("="*60)
first = results[0]['rate']
last = results[-1]['rate']
print(f"Initial: {first*100:.0f}%")
print(f"Final: {last*100:.0f}%")
print(f"Change: {(last-first)*100:+.0f}%")
print(f"Average: {sum(r['rate'] for r in results)/len(results)*100:.0f}%")

# Save
with open(f'training_summary_{datetime.now().strftime("%H%M%S")}.json', 'w') as f:
    json.dump({'results': results, 'first': first, 'last': last}, f, indent=2)

print("\nDone!")
