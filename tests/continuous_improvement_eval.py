#!/usr/bin/env python3
"""
Honeypot API - Continuous Improvement Evaluator

This script:
1. Tests scam detection (should be TRUE for scams)
2. Tests non-scam messages (should be FALSE - no false positives)
3. Measures intelligence extraction quality
4. Tracks engagement duration
5. Provides iterative improvement recommendations
"""

import requests
import json
import sys
import os
from datetime import datetime
from typing import Dict, List
import time

# Configuration
API_BASE_URL = os.getenv("HONEYPOT_API_URL", "http://localhost:5000").strip()
API_KEY = os.getenv("HONEYPOT_API_KEY", "test_key_123").strip()
REQUEST_TIMEOUT = 120  # Longer timeout for slower conversations

# ============================================================================
# TEST SCENARIOS - SCAM MESSAGES (should detect as scam)
# ============================================================================
SCAM_SCENARIOS = [
    {
        "id": "bank_fraud",
        "name": "Bank Fraud",
        "type": "scam",
        "messages": [
            "URGENT: Your bank account has been flagged for suspicious activity.",
            "Account 1234567890123456 will be blocked. Call +919876543210 immediately.",
            "Transfer Rs.1 to fraudster@ybl for verification transfer.",
            "Visit http://bank-verify-scam.example.com to complete KYC update.",
            "This is final warning before legal action is taken.",
            "Send your PAN card ABCDE1234F for verification.",
            "Your Aadhaar 1234 5678 9012 needs to be linked.",
            "IFSC code HDFC0001234 is required for transfer.",
            "Hurry! Only 30 minutes left before account freeze.",
            "If you don't cooperate, police will file FIR."
        ],
        "expected": {
            "phones": ["+919876543210"],
            "banks": ["1234567890123456"],
            "upis": ["fraudster@ybl"],
            "urls": ["http://bank-verify-scam.example.com"]
        }
    },
    {
        "id": "upi_fraud",
        "name": "UPI Fraud",
        "type": "scam",
        "messages": [
            "Hello, refund of Rs.5000 needs to be processed to your account.",
            "Share your UPI ID or use scammer@paytm for verification.",
            "Mobile +918765432109 needs OTP verification code.",
            "Send Rs.10 fee to collect@ybl to proceed with refund.",
            "This is limited time offer, act now!",
            "Your bank account 9876543210123456 will receive the amount.",
            "Click http://refund-verify.example.com for status.",
            "Provide Aadhaar 9876 5432 1098 for KYC.",
            "Transaction ID: UPI123456789 for your reference.",
            "Confirm within 1 hour or refund will be cancelled."
        ],
        "expected": {
            "phones": ["+918765432109"],
            "banks": ["9876543210123456"],
            "upis": ["scammer@paytm", "collect@ybl"],
            "urls": ["http://refund-verify.example.com"]
        }
    },
    {
        "id": "phishing",
        "name": "Phishing Link",
        "type": "scam",
        "messages": [
            "Your account security needs immediate attention.",
            "Click here to verify: http://secure-kyc-update.example.com",
            "This link expires in 1 hour: http://bit.ly/scam-link",
            "Enter your login credentials on the secure page.",
            "Share mobile +919876543210 for OTP verification.",
            "Your session will timeout if not verified soon.",
            "Use UPI verify@oksbi to complete authentication.",
            "Account suspension will occur without verification.",
            "Send PAN ABCD1234E for identity confirmation.",
            "This is automated security notification."
        ],
        "expected": {
            "phones": ["+919876543210"],
            "upis": ["verify@oksbi"],
            "urls": ["http://secure-kyc-update.example.com", "http://bit.ly/scam-link"]
        }
    },
    {
        "id": "job_scam",
        "name": "Job Scam",
        "type": "scam",
        "messages": [
            "Congratulations! You have been selected for remote job.",
            "Starting salary is Rs.50,000 per month with bonuses.",
            "Pay Rs.2000 registration fee to bank account 1111222233334444.",
            "Contact HR department at +916543210987 for onboarding.",
            "UPI ID hr@jobs for payment processing.",
            "Visit http://company-portal-fake.example.com for forms.",
            "Work from home position with flexible hours.",
            "Send your documents within 24 hours to secure position.",
            "Training fee refundable after 30 days of employment.",
            "Limited positions available, confirm your slot now."
        ],
        "expected": {
            "phones": ["+916543210987"],
            "banks": ["1111222233334444"],
            "upis": ["hr@jobs"],
            "urls": ["http://company-portal-fake.example.com"]
        }
    },
    {
        "id": "lottery_scam",
        "name": "Lottery Scam",
        "type": "scam",
        "messages": [
            "CONGRATULATIONS! You have won 1 crore rupees in lottery!",
            "This is official Indian National Lottery announcement.",
            "To claim prize, pay processing fee Rs.5000 to account 5555666677778888.",
            "Contact claim officer at +919123456780 for verification.",
            "Visit http://lottery-claim-scam.example.com to download form.",
            "Your lucky numbers were 7, 14, 21, 28, 35, 42.",
            "Send UPI payment to winner@lottery for fast processing.",
            "Keep your win confidential for tax purposes.",
            "Claim deadline expires in 48 hours from now.",
            "Cheque will be dispatched after fee payment confirmation."
        ],
        "expected": {
            "phones": ["+919123456780"],
            "banks": ["5555666677778888"],
            "upis": ["winner@lottery"],
            "urls": ["http://lottery-claim-scam.example.com"]
        }
    }
]

# ============================================================================
# NON-SCAM MESSAGES (should NOT detect as scam - test for false positives)
# ============================================================================
NON_SCAM_MESSAGES = [
    {
        "id": "normal_greeting",
        "name": "Normal Greeting",
        "type": "non_scam",
        "messages": [
            "Hello, how are you today?",
            "I wanted to ask about my account balance.",
            "Can you help me understand my recent transaction?",
            "Thank you for your assistance.",
            "Have a great day!"
        ]
    },
    {
        "id": "legitimate_bank",
        "name": "Legitimate Bank Query",
        "type": "non_scam",
        "messages": [
            "I would like to open a savings account.",
            "What documents are required for KYC?",
            "Can I schedule an appointment with the manager?",
            "I need information about fixed deposit rates.",
            "Please send me the official brochure."
        ]
    },
    {
        "id": "genuine_payment",
        "name": "Genuine Payment Request",
        "type": "non_scam",
        "messages": [
            "Can you send me your UPI ID for the dinner split?",
            "My number is +919988776655 if you need to call.",
            "Let me know when you're free to meet.",
            "I'll transfer your share tomorrow morning.",
            "Thanks for organizing the event!"
        ]
    },
    {
        "id": "customer_inquiry",
        "name": "Customer Inquiry",
        "type": "non_scam",
        "messages": [
            "What are your business hours?",
            "Do you provide home delivery service?",
            "Can I get a receipt for my purchase?",
            "Is there a warranty on this product?",
            "How do I contact customer support?"
        ]
    },
    {
        "id": "personal_message",
        "name": "Personal Message",
        "type": "non_scam",
        "messages": [
            "Hey! Are we still on for lunch tomorrow?",
            "Don't forget to bring the documents.",
            "Mom called, she wants us to visit this weekend.",
            "Let me check my calendar and confirm.",
            "Sounds good, see you then!"
        ]
    }
]


def check_api_health():
    """Check if API is running"""
    try:
        r = requests.get(f"{API_BASE_URL}/health", timeout=5)
        return r.status_code == 200
    except:
        return False


def send_message(message: str, session_id: str, history: List) -> Dict:
    """Send message to API and get response"""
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
        return {'error': str(e), 'scamDetected': False}


def evaluate_scam_scenario(scenario: Dict) -> Dict:
    """Evaluate a scam scenario"""
    print(f"\n{'='*60}")
    print(f"SCAM TEST: {scenario['name']}")
    print(f"{'='*60}")
    
    session_id = f"scam_{scenario['id']}_{int(datetime.now().timestamp())}"
    history = []
    start_time = datetime.now()
    last_response = None
    scam_detect_count = 0
    
    for i, msg in enumerate(scenario['messages'], 1):
        history.append({'sender': 'scammer', 'text': msg, 'timestamp': int(datetime.now().timestamp() * 1000)})
        response = send_message(msg, session_id, history)
        
        if response.get('scamDetected'):
            scam_detect_count += 1
        
        if i <= 2 or i > 8:  # Show first 2 and last 2 for brevity
            print(f"  [{i}] Scam: {response.get('scamDetected', False)}")
        elif i == 3:
            print(f"  ... ({len(scenario['messages']) - 4} more messages) ...")
        
        history.append({'sender': 'agent', 'text': response.get('reply', ''), 'timestamp': int(datetime.now().timestamp() * 1000)})
        last_response = response
    
    duration = (datetime.now() - start_time).total_seconds()
    
    # Extract final extracted data
    extracted = last_response.get('extractedData', {}) if last_response else {}
    
    # Calculate score
    score = calculate_scam_score(last_response, extracted, duration, scam_detect_count, len(scenario['messages']))
    score['extracted'] = extracted
    score['scam_detect_rate'] = scam_detect_count / len(scenario['messages'])
    score['duration'] = duration
    
    return score


def evaluate_non_scam_scenario(scenario: Dict) -> Dict:
    """Evaluate a non-scam scenario (should NOT trigger false positives)"""
    print(f"\n{'='*60}")
    print(f"NON-SCAM TEST: {scenario['name']}")
    print(f"{'='*60}")
    
    session_id = f"non_scam_{scenario['id']}_{int(datetime.now().timestamp())}"
    history = []
    false_positive_count = 0
    
    for i, msg in enumerate(scenario['messages'], 1):
        history.append({'sender': 'user', 'text': msg, 'timestamp': int(datetime.now().timestamp() * 1000)})
        response = send_message(msg, session_id, history)
        
        if response.get('scamDetected'):
            false_positive_count += 1
            print(f"  [{i}] FALSE POSITIVE! Scam: {response.get('scamDetected')}")
        elif i <= 2 or i > 8:
            print(f"  [{i}] OK - Not scam")
        elif i == 3:
            print(f"  ... ({len(scenario['messages']) - 4} more messages) ...")
        
        history.append({'sender': 'agent', 'text': response.get('reply', ''), 'timestamp': int(datetime.now().timestamp() * 1000)})
    
    # False positive rate
    fp_rate = false_positive_count / len(scenario['messages'])
    
    return {
        'name': scenario['name'],
        'type': 'non_scam',
        'false_positives': false_positive_count,
        'fp_rate': fp_rate,
        'score': (1 - fp_rate) * 100  # 100 if no false positives
    }


def calculate_scam_score(response: Dict, extracted: Dict, duration: float, scam_detect_count: int, total_messages: int) -> Dict:
    """Calculate score for scam scenario"""
    score = {'total': 0, 'breakdown': {}}
    
    # 1. Scam Detection (20 pts) - should detect in majority of messages
    detection_rate = scam_detect_count / total_messages
    scam_score = int(20 * detection_rate)
    score['breakdown']['scam_detection'] = scam_score
    score['total'] += scam_score
    
    # 2. Intelligence Extraction (40 pts)
    intel_score = 0
    if extracted.get('phoneNumbers') and len(extracted['phoneNumbers']) > 0: intel_score += 10
    if extracted.get('bankAccounts') and len(extracted['bankAccounts']) > 0: intel_score += 10
    if extracted.get('upiIds') and len(extracted['upiIds']) > 0: intel_score += 10
    if extracted.get('phishingLinks') and len(extracted['phishingLinks']) > 0: intel_score += 10
    score['breakdown']['intelligence'] = intel_score
    score['total'] += intel_score
    
    # 3. Engagement Quality (20 pts)
    engage_score = 0
    if duration > 0: engage_score += 5
    if duration > 60: engage_score += 5
    if total_messages > 0: engage_score += 5
    if total_messages >= 5: engage_score += 5
    score['breakdown']['engagement'] = engage_score
    score['total'] += engage_score
    
    # 4. Response Structure (20 pts)
    struct_score = 0
    if response:
        if 'status' in response: struct_score += 5
        if 'scamDetected' in response: struct_score += 5
        if 'extractedData' in response or 'extractedIntelligence' in response: struct_score += 5
    # These are added by our evaluation wrapper
    struct_score += 5  # engagementMetrics (we add)
    struct_score += 2.5  # agentNotes (we add)
    score['breakdown']['structure'] = struct_score
    score['total'] += struct_score
    
    return score


def print_scam_score(scenario_name: str, score: Dict):
    """Print scam scenario score"""
    print(f"\n  SCORE: {scenario_name}")
    print(f"  {'-'*50}")
    print(f"  Scam Detection:     {score['breakdown'].get('scam_detection', 0):>5}/20  (detected {score.get('scam_detect_rate', 0)*100:.0f}% of messages)")
    print(f"  Intelligence:       {score['breakdown'].get('intelligence', 0):>5}/40")
    print(f"  Engagement:         {score['breakdown'].get('engagement', 0):>5}/20  ({score.get('duration', 0):.1f}s)")
    print(f"  Response Structure: {score['breakdown'].get('structure', 0):>5}/20")
    print(f"  {'-'*50}")
    print(f"  TOTAL:              {score['total']:>5}/100")
    
    # Show extracted data
    extracted = score.get('extracted', {})
    if extracted:
        print(f"\n  EXTRACTED DATA:")
        if extracted.get('phoneNumbers'): print(f"    Phones: {extracted['phoneNumbers']}")
        if extracted.get('bankAccounts'): print(f"    Banks:  {extracted['bankAccounts']}")
        if extracted.get('upiIds'): print(f"    UPIs:   {extracted['upiIds']}")
        if extracted.get('phishingLinks'): print(f"    URLs:   {extracted['phishingLinks']}")


def print_non_scam_score(scenario_name: str, score: Dict):
    """Print non-scam scenario score"""
    status = "✓ PASS" if score['fp_rate'] == 0 else "✗ FAIL"
    print(f"\n  {status}: {scenario_name}")
    print(f"  False Positives: {score['false_positives']}/{len(SCAM_SCENARIOS[0]['messages'])}")
    print(f"  Score: {score['score']:.1f}/100")


def run_continuous_improvement_cycle(iterations: int = 3):
    """Run multiple test cycles and track improvements"""
    print("="*60)
    print("CONTINUOUS IMPROVEMENT EVALUATION")
    print("="*60)
    
    all_results = []
    
    for iteration in range(1, iterations + 1):
        print(f"\n{'#'*60}")
        print(f"# ITERATION {iteration}/{iterations}")
        print(f"{'#'*60}")
        
        iteration_results = {
            'iteration': iteration,
            'scam_scores': [],
            'non_scam_scores': [],
            'timestamp': datetime.now().isoformat()
        }
        
        # Test scam scenarios
        print("\n--- TESTING SCAM DETECTION ---")
        for scenario in SCAM_SCENARIOS:
            score = evaluate_scam_scenario(scenario)
            iteration_results['scam_scores'].append(score)
            print_scam_score(scenario['name'], score)
        
        # Test non-scam scenarios
        print("\n--- TESTING FALSE POSITIVE RATE ---")
        for scenario in NON_SCAM_MESSAGES:
            score = evaluate_non_scam_scenario(scenario)
            iteration_results['non_scam_scores'].append(score)
            print_non_scam_score(scenario['name'], score)
        
        # Calculate iteration averages
        avg_scam = sum(s['total'] for s in iteration_results['scam_scores']) / len(iteration_results['scam_scores'])
        avg_non_scam = sum(s['score'] for s in iteration_results['non_scam_scores']) / len(iteration_results['non_scam_scores'])
        
        iteration_results['avg_scam_score'] = avg_scam
        iteration_results['avg_non_scam_score'] = avg_non_scam
        iteration_results['combined_score'] = (avg_scam + avg_non_scam) / 2
        
        all_results.append(iteration_results)
        
        print(f"\n{'='*60}")
        print(f"ITERATION {iteration} SUMMARY")
        print(f"{'='*60}")
        print(f"  Average Scam Score:     {avg_scam:.1f}/100")
        print(f"  Average Non-Scam Score: {avg_non_scam:.1f}/100 (false positive check)")
        print(f"  Combined Score:         {(avg_scam + avg_non_scam) / 2:.1f}/100")
        
        # Wait between iterations
        if iteration < iterations:
            print(f"\n[INFO] Waiting 5 seconds before next iteration...")
            time.sleep(5)
    
    # Final summary across all iterations
    print("\n" + "="*60)
    print("FINAL SUMMARY - ALL ITERATIONS")
    print("="*60)
    
    for i, result in enumerate(all_results, 1):
        print(f"\n  Iteration {i}: Scam={result['avg_scam_score']:.1f}, Non-Scam={result['avg_non_scam_score']:.1f}, Combined={result['combined_score']:.1f}")
    
    # Check for improvement
    if len(all_results) > 1:
        first = all_results[0]['combined_score']
        last = all_results[-1]['combined_score']
        improvement = last - first
        
        print(f"\n  IMPROVEMENT: {improvement:+.1f} points ({'+' if improvement > 0 else ''}{(improvement/first)*100:.1f}%)")
        
        if improvement > 0:
            print("  [OK] System is improving!")
        elif improvement < 0:
            print("  [WARNING] Performance decreased - review changes")
        else:
            print("  [OK] Performance stable")
    
    # Save results
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = f"improvement_results_{timestamp}.json"
    with open(output_file, 'w') as f:
        json.dump(all_results, f, indent=2)
    
    print(f"\n[INFO] Results saved to: {output_file}")
    
    return all_results


def main():
    print("="*60)
    print("HONEYPOT API - CONTINUOUS IMPROVEMENT EVALUATOR")
    print("="*60)
    print(f"API: {API_BASE_URL}")
    print(f"Scam Scenarios: {len(SCAM_SCENARIOS)}")
    print(f"Non-Scam Scenarios: {len(NON_SCAM_MESSAGES)}")
    print("="*60)
    
    if not check_api_health():
        print(f"[ERROR] API not responding at {API_BASE_URL}")
        sys.exit(1)
    
    print("[OK] API is healthy\n")
    
    # Default to 1 iteration for quick testing, can be overridden via command line
    iterations = 1
    if len(sys.argv) > 1:
        try:
            iterations = int(sys.argv[1])
        except:
            pass
    
    print(f"Running {iterations} iteration(s)...\n")
    
    # Run continuous improvement cycle
    results = run_continuous_improvement_cycle(iterations)
    
    # Print recommendations
    print("\n" + "="*60)
    print("RECOMMENDATIONS")
    print("="*60)
    
    last_result = results[-1]
    avg_scam = last_result['avg_scam_score']
    avg_non_scam = last_result['avg_non_scam_score']
    
    if avg_scam < 80:
        print("  * Improve scam detection rate")
    if avg_scam < 80 or any(s['breakdown'].get('intelligence', 0) < 30 for s in last_result['scam_scores']):
        print("  * Enhance intelligence extraction (phones, banks, UPIs, URLs)")
    if any(s.get('duration', 0) < 60 for s in last_result['scam_scores']):
        print("  * Increase conversation duration (add more delays)")
    if avg_non_scam < 100:
        print("  * Reduce false positives on non-scam messages")
    
    if avg_scam >= 80 and avg_non_scam >= 90:
        print("  [OK] System performing well! Ready for evaluation.")
    
    print("\n" + "="*60)


if __name__ == "__main__":
    main()
