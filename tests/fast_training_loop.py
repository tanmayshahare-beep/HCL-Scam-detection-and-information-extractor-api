#!/usr/bin/env python3
"""
Fast Continuous Training Loop (5 iterations)

Tests API with multi-turn conversations and tracks performance.
Optimized for speed - uses fewer messages and no delays.
"""

import requests
import json
import time
from datetime import datetime

API_BASE_URL = "http://localhost:5000"
API_KEY = "test_key_123"
TOTAL_ITERATIONS = 5

# Fast test scenarios (3-4 messages each)
SCENARIOS = [
    {
        'name': 'bank_fraud',
        'messages': [
            "URGENT: HDFC Bank. Account blocked today.",
            "Transaction Rs.45,000. Verify UPI: verify@hdfcbank",
            "http://hdfc-kyc-verify.com. Call +91 22 1234 5678"
        ]
    },
    {
        'name': 'lottery_scam',
        'messages': [
            "Won Rs.25 lakhs! Pay fee Rs.5000",
            "UPI: lottery-claim@oksbi. Visit http://lottery-claim.com",
            "Call +91 98765 43210. Account 1234567890123456"
        ]
    },
    {
        'name': 'job_fraud',
        'messages': [
            "Remote job Rs.50k/month. Selected!",
            "Pay Rs.2000. UPI: hr-verify@paytm",
            "http://company-hr.com. Call +91 8765 432 109"
        ]
    },
    {
        'name': 'tech_support',
        'messages': [
            "Microsoft. PC has virus.",
            "http://ms-support-verify.com. Cost Rs.15,000",
            "UPI: microsoft-support@oksbi. Call 1800 123 4567"
        ]
    }
]


def send_message(session_id, message, history):
    """Send message to API"""
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/honeypot/",
            headers={'x-api-key': API_KEY, 'Content-Type': 'application/json'},
            json={
                'sessionId': session_id,
                'message': {'sender': 'scammer', 'text': message, 'timestamp': int(time.time()*1000)},
                'conversationHistory': history,
                'metadata': {'channel': 'SMS', 'language': 'English', 'locale': 'IN'}
            },
            timeout=60
        )
        return response.json()
    except Exception as e:
        return {'error': str(e), 'scamDetected': False, 'extractedData': {}}


def run_iteration(iteration):
    """Run one training iteration"""
    print(f"\n{'='*70}")
    print(f"ITERATION {iteration}/{TOTAL_ITERATIONS}")
    print(f"{'='*70}")
    
    results = []
    
    for scenario in SCENARIOS:
        session_id = f"train_{iteration}_{scenario['name']}_{int(time.time())}"
        history = []
        detected = 0
        intel = {'phones': set(), 'upis': set(), 'banks': set(), 'urls': set(), 'pans': set(), 'aadhaars': set()}
        
        for msg in scenario['messages']:
            history.append({'sender': 'scammer', 'text': msg, 'timestamp': int(time.time()*1000)})
            
            resp = send_message(session_id, msg, history)
            
            if resp.get('scamDetected', False):
                detected += 1
            
            # Extract intel
            ext = resp.get('extractedData', {})
            for k, v in [('phoneNumbers', 'phones'), ('upiIds', 'upis'), ('bankAccounts', 'banks'), 
                         ('phishingLinks', 'urls'), ('panCards', 'pans'), ('aadhaarNumbers', 'aadhaars')]:
                intel[v].update(ext.get(k, []))
            
            history.append({'sender': 'agent', 'text': resp.get('reply', ''), 'timestamp': int(time.time()*1000)})
        
        total_intel = sum(len(v) for v in intel.values())
        results.append({
            'scenario': scenario['name'],
            'detection_rate': detected / len(scenario['messages']) if scenario['messages'] else 0,
            'intelligence': total_intel,
            'detected': detected,
            'total': len(scenario['messages'])
        })
        
        print(f"  {scenario['name']}: {detected}/{len(scenario['messages'])} ({detected/len(scenario['messages'])*100:.0f}%), Intel: {total_intel}")
    
    # Calculate averages
    avg_detection = sum(r['detection_rate'] for r in results) / len(results)
    total_intel = sum(r['intelligence'] for r in results)
    
    return {
        'iteration': iteration,
        'timestamp': datetime.now().isoformat(),
        'avg_detection': avg_detection,
        'total_intel': total_intel,
        'scenarios': results
    }


def main():
    print("="*70)
    print("FAST CONTINUOUS TRAINING LOOP")
    print("="*70)
    print(f"API: {API_BASE_URL}")
    print(f"Iterations: {TOTAL_ITERATIONS}")
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*70)
    
    all_results = []
    
    for i in range(1, TOTAL_ITERATIONS + 1):
        result = run_iteration(i)
        all_results.append(result)
        
        # Save iteration results
        with open(f"training_iter_{i}_{datetime.now().strftime('%H%M%S')}.json", 'w') as f:
            json.dump(result, f, indent=2)
        
        if i < TOTAL_ITERATIONS:
            time.sleep(0.5)
    
    # Final summary
    print(f"\n{'='*70}")
    print("TRAINING COMPLETE - FINAL SUMMARY")
    print(f"{'='*70}")
    
    first = all_results[0]['avg_detection']
    last = all_results[-1]['avg_detection']
    improvement = (last - first) * 100
    
    print(f"\n  Iterations: {TOTAL_ITERATIONS}")
    print(f"  Initial Detection: {first*100:.1f}%")
    print(f"  Final Detection: {last*100:.1f}%")
    print(f"  Improvement: {improvement:+.1f}%")
    print(f"  Avg Detection: {sum(r['avg_detection'] for r in all_results)/len(all_results)*100:.1f}%")
    print(f"  Total Intel: {sum(r['total_intel'] for r in all_results)} items")
    
    # Per-scenario breakdown
    print(f"\n  Scenario Performance:")
    scenario_totals = {}
    for r in all_results:
        for s in r['scenarios']:
            if s['scenario'] not in scenario_totals:
                scenario_totals[s['scenario']] = {'detected': 0, 'total': 0}
            scenario_totals[s['scenario']]['detected'] += s['detected']
            scenario_totals[s['scenario']]['total'] += s['total']
    
    for name, totals in scenario_totals.items():
        rate = totals['detected'] / totals['total'] * 100 if totals['total'] > 0 else 0
        print(f"    {name}: {totals['detected']}/{totals['total']} ({rate:.0f}%)")
    
    # Verdict
    print(f"\n{'='*70}")
    if last >= 0.85:
        print("  [EXCELLENT] System at optimal level!")
    elif last >= 0.75:
        print("  [GOOD] System performing well!")
    elif last >= 0.65:
        print("  [FAIR] System functional!")
    else:
        print("  [NEEDS WORK] Improvements needed!")
    
    # Save final results
    final = {
        'summary': {
            'iterations': TOTAL_ITERATIONS,
            'initial_detection': first,
            'final_detection': last,
            'improvement': improvement,
            'average_detection': sum(r['avg_detection'] for r in all_results) / len(all_results),
            'total_intelligence': sum(r['total_intel'] for r in all_results)
        },
        'all_iterations': all_results,
        'timestamp': datetime.now().isoformat()
    }
    
    with open(f"training_final_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json", 'w') as f:
        json.dump(final, f, indent=2)
    
    print(f"\n  [INFO] Results saved.")
    print(f"{'='*70}")


if __name__ == "__main__":
    main()
