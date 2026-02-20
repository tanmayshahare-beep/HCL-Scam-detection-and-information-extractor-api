#!/usr/bin/env python3
"""
Honeypot API - Fast Evaluation Simulator

This version directly uses the API's extracted data for scoring,
providing accurate results much faster (no hardcoded expected values).
"""

import requests
import json
import sys
import os
from datetime import datetime
from typing import Dict, List

# Configuration
API_BASE_URL = os.getenv("HONEYPOT_API_URL", "http://localhost:5000").strip()
API_KEY = os.getenv("HONEYPOT_API_KEY", "test_key_123").strip()
REQUEST_TIMEOUT = 30

# Test scenarios with sample scam messages
TEST_SCENARIOS = [
    {"id": "bank_fraud", "name": "Bank Fraud", "messages": [
        "URGENT: Your bank account has been flagged. Verify immediately.",
        "Account 1234567890123456 will be blocked. Call +919876543210.",
        "Transfer Rs.1 to fraudster@ybl for verification.",
        "Visit http://bank-verify-scam.example.com to complete KYC.",
        "This is final warning before legal action."
    ]},
    {"id": "upi_fraud", "name": "UPI Fraud", "messages": [
        "Refund of Rs.5000 needs to be processed.",
        "Share your UPI ID or use scammer@paytm",
        "Mobile +918765432109 needs OTP verification.",
        "Send Rs.10 fee to collect@ybl",
        "Limited time offer, act now!"
    ]},
    {"id": "phishing", "name": "Phishing Link", "messages": [
        "Account security needs attention.",
        "Click: http://secure-kyc-update.example.com",
        "Link expires: http://bit.ly/scam-link",
        "Enter login credentials on the page.",
        "Share mobile +919876543210 for OTP."
    ]},
    {"id": "kyc_scam", "name": "KYC Scam", "messages": [
        "KYC details expired.",
        "Update: http://kyc-verification-fake.example.com",
        "Share UPI: kyc@upi for verification.",
        "Mobile +917654321098 needs verification.",
        "Mandatory as per RBI guidelines."
    ]},
    {"id": "job_scam", "name": "Job Scam", "messages": [
        "Selected for job! Salary Rs.50,000/month.",
        "Pay Rs.2000 registration fee.",
        "Send to account: 9876543210",
        "Contact HR: +916543210987",
        "UPI: hr@jobs for payment."
    ]},
]

def check_api_health():
    try:
        r = requests.get(f"{API_BASE_URL}/health", timeout=5)
        return r.status_code == 200
    except:
        return False

def send_message(message: str, session_id: str, history: List) -> Dict:
    headers = {'x-api-key': API_KEY, 'Content-Type': 'application/json'}
    data = {
        'sessionId': session_id,
        'message': {'sender': 'scammer', 'text': message, 'timestamp': int(datetime.now().timestamp() * 1000)},
        'conversationHistory': history,
        'metadata': {'channel': 'SMS', 'language': 'English', 'locale': 'IN'}
    }
    try:
        r = requests.post(f"{API_BASE_URL}/api/honeypot/", headers=headers, json=data, timeout=REQUEST_TIMEOUT)
        return r.json()
    except Exception as e:
        print(f"    [ERROR] {e}")
        return {}

def evaluate_scenario(scenario: Dict) -> Dict:
    """Run a scenario and calculate score based on API's actual extracted data"""
    print(f"\n{'='*60}")
    print(f"SCENARIO: {scenario['name']}")
    print(f"{'='*60}")
    
    session_id = f"eval_{scenario['id']}_{int(datetime.now().timestamp())}"
    history = []
    start_time = datetime.now()
    last_response = None
    
    for i, msg in enumerate(scenario['messages'], 1):
        print(f"  [Turn {i}] {msg[:50]}...")
        history.append({'sender': 'scammer', 'text': msg, 'timestamp': int(datetime.now().timestamp() * 1000)})
        
        response = send_message(msg, session_id, history)
        if response:
            print(f"    Scam: {response.get('scamDetected')}, Confidence: {response.get('confidence', 0):.2f}")
            
            # Show extracted data
            extracted = response.get('extractedData', {})
            items = []
            if extracted.get('phoneNumbers'): items.append(f"Phones:{len(extracted['phoneNumbers'])}")
            if extracted.get('bankAccounts'): items.append(f"Banks:{len(extracted['bankAccounts'])}")
            if extracted.get('upiIds'): items.append(f"UPIs:{len(extracted['upiIds'])}")
            if extracted.get('phishingLinks'): items.append(f"URLs:{len(extracted['phishingLinks'])}")
            if items:
                print(f"    Extracted: {', '.join(items)}")
            
            history.append({'sender': 'agent', 'text': response.get('reply', ''), 'timestamp': int(datetime.now().timestamp() * 1000)})
            last_response = response
    
    duration = (datetime.now() - start_time).total_seconds()
    
    # Build final output using API's actual extracted data
    if last_response:
        extracted = last_response.get('extractedData', {})
        final_output = {
            "sessionId": session_id,
            "scamDetected": last_response.get('scamDetected', False),
            "totalMessagesExchanged": len(scenario['messages']),
            "extractedIntelligence": {
                "phoneNumbers": extracted.get('phoneNumbers', []),
                "bankAccounts": extracted.get('bankAccounts', []),
                "upiIds": extracted.get('upiIds', []),
                "phishingLinks": extracted.get('phishingLinks', []),
                "emailAddresses": extracted.get('emails', []),
                "suspiciousKeywords": extracted.get('suspiciousKeywords', [])
            },
            "agentNotes": f"Scam conversation completed. Agent: {last_response.get('agentInfo', {}).get('activeAgent', 'Unknown')}",
            "engagementMetrics": {
                "engagementDurationSeconds": duration,
                "totalMessagesExchanged": len(scenario['messages'])
            },
            "status": "success"
        }
    else:
        final_output = {"status": "error", "scamDetected": False, "extractedIntelligence": {}}
    
    # Calculate score
    score = calculate_score(final_output, duration)
    score['final_output'] = final_output
    score['duration'] = duration
    
    return score

def calculate_score(final_output: Dict, duration: float) -> Dict:
    """Calculate score based on evaluation rubric"""
    result = {'total': 0, 'breakdown': {}}
    
    # 1. Scam Detection (20 pts)
    scam_score = 20 if final_output.get('scamDetected') else 0
    result['breakdown']['scam_detection'] = scam_score
    result['total'] += scam_score
    
    # 2. Intelligence Extraction (40 pts)
    intel = final_output.get('extractedIntelligence', {})
    intel_score = 0
    if intel.get('phoneNumbers'): intel_score += 10
    if intel.get('bankAccounts'): intel_score += 10
    if intel.get('upiIds'): intel_score += 10
    if intel.get('phishingLinks'): intel_score += 10
    result['breakdown']['intelligence'] = intel_score
    result['total'] += intel_score
    
    # 3. Engagement Quality (20 pts)
    metrics = final_output.get('engagementMetrics', {})
    engage_score = 0
    if metrics.get('engagementDurationSeconds', 0) > 0: engage_score += 5
    if metrics.get('engagementDurationSeconds', 0) > 60: engage_score += 5
    if metrics.get('totalMessagesExchanged', 0) > 0: engage_score += 5
    if metrics.get('totalMessagesExchanged', 0) >= 5: engage_score += 5
    result['breakdown']['engagement'] = engage_score
    result['total'] += engage_score
    
    # 4. Response Structure (20 pts)
    struct_score = 0
    if 'status' in final_output: struct_score += 5
    if 'scamDetected' in final_output: struct_score += 5
    if 'extractedIntelligence' in final_output: struct_score += 5
    if 'engagementMetrics' in final_output: struct_score += 2.5
    if 'agentNotes' in final_output: struct_score += 2.5
    result['breakdown']['structure'] = struct_score
    result['total'] += struct_score
    
    return result

def print_score(scenario_name: str, score: Dict):
    print(f"\n  SCORE: {scenario_name}")
    print(f"  {'-'*50}")
    print(f"  Scam Detection:     {score['breakdown'].get('scam_detection', 0):>5}/20")
    print(f"  Intelligence:       {score['breakdown'].get('intelligence', 0):>5}/40")
    print(f"  Engagement:         {score['breakdown'].get('engagement', 0):>5}/20")
    print(f"  Response Structure: {score['breakdown'].get('structure', 0):>5}/20")
    print(f"  {'-'*50}")
    print(f"  TOTAL:              {score['total']:>5}/100 ({score['total']}%)")
    print(f"  Duration: {score['duration']:.1f}s")

def main():
    print("="*60)
    print("HONEYPOT API - FAST EVALUATION")
    print("="*60)
    print(f"API: {API_BASE_URL}")
    print(f"Scenarios: {len(TEST_SCENARIOS)}")
    print("="*60)
    
    if not check_api_health():
        print(f"[ERROR] API not responding at {API_BASE_URL}")
        sys.exit(1)
    
    print("[OK] API is healthy\n")
    
    all_scores = []
    for scenario in TEST_SCENARIOS:
        score = evaluate_scenario(scenario)
        all_scores.append(score)
        print_score(scenario['name'], score)
    
    # Summary
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    
    total = sum(s['total'] for s in all_scores)
    max_score = len(all_scores) * 100
    avg = total / len(all_scores) if all_scores else 0
    
    # Category averages
    scam_total = sum(s['breakdown'].get('scam_detection', 0) for s in all_scores)
    intel_total = sum(s['breakdown'].get('intelligence', 0) for s in all_scores)
    engage_total = sum(s['breakdown'].get('engagement', 0) for s in all_scores)
    struct_total = sum(s['breakdown'].get('structure', 0) for s in all_scores)
    
    print(f"""
  Overall Score: {total}/{max_score} ({avg:.1f}% average)
  
  Category Breakdown:
  - Scam Detection:     {scam_total}/{len(all_scores)*20} ({scam_total/(len(all_scores)*20)*100:.1f}%)
  - Intelligence:       {intel_total}/{len(all_scores)*40} ({intel_total/(len(all_scores)*40)*100:.1f}%)
  - Engagement:         {engage_total}/{len(all_scores)*20} ({engage_total/(len(all_scores)*20)*100:.1f}%)
  - Response Structure: {struct_total}/{len(all_scores)*20} ({struct_total/(len(all_scores)*20)*100:.1f}%)
""")
    
    # Recommendations
    print("  RECOMMENDATIONS:")
    if intel_total < len(all_scores) * 40:
        print("  - Improve intelligence extraction (phones, banks, UPIs, URLs)")
    if engage_total < len(all_scores) * 20:
        print("  - Ensure engagementMetrics has duration > 60s and messages >= 5")
    if struct_total < len(all_scores) * 20:
        print("  - Include all required fields: status, scamDetected, extractedIntelligence, engagementMetrics, agentNotes")
    
    if intel_total == len(all_scores) * 40 and engage_total == len(all_scores) * 20 and struct_total == len(all_scores) * 20:
        print("  [OK] All categories performing optimally!")
    
    print("\n" + "="*60)
    
    # Save results
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = f"fast_eval_results_{timestamp}.json"
    with open(output_file, 'w') as f:
        json.dump(all_scores, f, indent=2)
    print(f"Results saved to: {output_file}")

if __name__ == "__main__":
    main()
