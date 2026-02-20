#!/usr/bin/env python3
"""
COMPREHENSIVE FINAL VALIDATION TEST

Tests all functionalities:
1. False Positive Prevention
2. Scam Detection
3. Intelligence Extraction
4. Context-Aware Extraction
5. Ollama Intelligent Probing
6. Engagement Quality
7. Data Quality (no field overlap)
"""

import requests
import json
import os
from datetime import datetime
from typing import Dict, List

# Configuration
API_BASE_URL = os.getenv("HONEYPOT_API_URL", "http://localhost:5000").strip()
API_KEY = os.getenv("HONEYPOT_API_KEY", "test_key_123").strip()
TIMEOUT = 120


def check_api_health():
    try:
        r = requests.get(f"{API_BASE_URL}/health", timeout=5)
        return r.status_code == 200
    except:
        return False


def send_message(message: str, session_id: str, sender: str = "scammer", history: List = None) -> Dict:
    headers = {'x-api-key': API_KEY, 'Content-Type': 'application/json'}
    data = {
        'sessionId': session_id,
        'message': {'sender': sender, 'text': message, 'timestamp': int(datetime.now().timestamp() * 1000)},
        'conversationHistory': history or [],
        'metadata': {'channel': 'SMS', 'language': 'English', 'locale': 'IN'}
    }
    try:
        r = requests.post(f"{API_BASE_URL}/api/honeypot/", headers=headers, json=data, timeout=TIMEOUT)
        return r.json()
    except Exception as e:
        return {'error': str(e), 'scamDetected': False}


def test_false_positives():
    """TEST 1: False Positive Prevention"""
    print("\n" + "="*70)
    print("TEST 1: FALSE POSITIVE PREVENTION")
    print("="*70)
    
    legitimate_messages = [
        "I'll send you the money via UPI. What's your ID?",
        "Can I pay using Google Pay or PhonePe?",
        "You can reach me at +91 98765 43210 if you need to call.",
        "For the refund, please credit to my account: 1234567890.",
        "I want to transfer money to another bank account. What are my options?",
    ]
    
    results = {'total': len(legitimate_messages), 'passed': 0, 'failed': []}
    
    for msg in legitimate_messages:
        response = send_message(msg, f"fp_test_{results['passed']}")
        if not response.get('scamDetected', False):
            results['passed'] += 1
            print(f"  [PASS] {msg[:50]}...")
        else:
            results['failed'].append(msg)
            print(f"  [FAIL] False positive: {msg[:50]}...")
    
    accuracy = (results['passed'] / results['total'] * 100) if results['total'] > 0 else 0
    print(f"\n  Accuracy: {results['passed']}/{results['total']} ({accuracy:.0f}%)")
    return accuracy >= 80  # Pass if >= 80%


def test_scam_detection():
    """TEST 2: Scam Detection"""
    print("\n" + "="*70)
    print("TEST 2: SCAM DETECTION")
    print("="*70)
    
    # Realistic scam messages with realistic-looking URLs (no "scam" in them)
    scam_messages = [
        "URGENT: Your bank account will be blocked. Call +919876543210 immediately.",
        "Transfer Rs.1 to fraudster@ybl for verification.",
        "Visit http://bank-kyc-verify.com to complete KYC.",  # Realistic URL
        "Your account is suspended. Verify at http://secure-banking-portal.net",  # Realistic URL
    ]
    
    results = {'total': len(scam_messages), 'detected': 0}
    
    for msg in scam_messages:
        response = send_message(msg, f"scam_test_{results['detected']}")
        if response.get('scamDetected', False):
            results['detected'] += 1
            print(f"  [PASS] Detected: {msg[:50]}... (conf: {response.get('confidence', 0):.2f})")
        else:
            print(f"  [FAIL] Missed: {msg[:50]}... (conf: {response.get('confidence', 0):.2f})")
    
    rate = (results['detected'] / results['total'] * 100) if results['total'] > 0 else 0
    print(f"\n  Detection Rate: {results['detected']}/{results['total']} ({rate:.0f}%)")
    return rate >= 75  # Pass if >= 75%


def test_intelligence_extraction():
    """TEST 3: Intelligence Extraction"""
    print("\n" + "="*70)
    print("TEST 3: INTELLIGENCE EXTRACTION")
    print("="*70)
    
    # Realistic scam message with realistic URL (no "scam" in it)
    test_message = "URGENT: Transfer Rs.1 to fraudster@ybl or call +91 98765 43210. Visit http://secure-verify-portal.com"
    response = send_message(test_message, "intel_test")
    
    extracted = response.get('extractedData', {})
    upis = extracted.get('upiIds', [])
    phones = extracted.get('phoneNumbers', [])
    urls = extracted.get('phishingLinks', [])
    
    results = {
        'upi': len(upis) > 0,
        'phone': len(phones) > 0,
        'url': len(urls) > 0
    }
    
    passed = sum(results.values())
    total = len(results)
    
    print(f"  UPI Extracted: {upis} {'[OK]' if results['upi'] else '[FAIL]'}")
    print(f"  Phone Extracted: {phones} {'[OK]' if results['phone'] else '[FAIL]'}")
    print(f"  URL Extracted: {urls} {'[OK]' if results['url'] else '[FAIL]'}")
    
    accuracy = (passed / total * 100) if total > 0 else 0
    print(f"\n  Extraction Accuracy: {passed}/{total} ({accuracy:.0f}%)")
    return accuracy >= 67  # Pass if >= 2/3


def test_context_extraction():
    """TEST 4: Context-Aware Extraction"""
    print("\n" + "="*70)
    print("TEST 4: CONTEXT-AWARE EXTRACTION")
    print("="*70)
    
    session_id = "context_test"
    history = []
    
    # Intel spread across conversation with realistic URLs
    messages = [
        "Hello, I'm from bank fraud department.",
        "Your account needs verification.",
        "Transfer to fraudster@ybl for this.",
        "Visit http://kyc-verification-portal.com for details.",  # Realistic URL
        "Call me at +91 98765 43210 if needed.",
    ]
    
    all_intel = {'phones': set(), 'upis': set(), 'urls': set()}
    
    for msg in messages:
        history.append({'sender': 'scammer', 'text': msg, 'timestamp': int(datetime.now().timestamp() * 1000)})
        response = send_message(msg, session_id, history=history)
        
        extracted = response.get('extractedData', {})
        all_intel['phones'].update(extracted.get('phoneNumbers', []))
        all_intel['upis'].update(extracted.get('upiIds', []))
        all_intel['urls'].update(extracted.get('phishingLinks', []))
        
        history.append({'sender': 'agent', 'text': response.get('reply', ''), 'timestamp': int(datetime.now().timestamp() * 1000)})
    
    # Check if context extraction captured all intel
    results = {
        'upi': 'fraudster@ybl' in all_intel['upis'],
        'url': any('kyc-verification' in u or 'verification-portal' in u for u in all_intel['urls']),
        'phone': any('9876543210' in p or '919876543210' in p for p in all_intel['phones'])
    }
    
    passed = sum(results.values())
    total = len(results)
    
    print(f"  UPI from context: {'[OK]' if results['upi'] else '[FAIL]'} - {all_intel['upis']}")
    print(f"  URL from context: {'[OK]' if results['url'] else '[FAIL]'} - {all_intel['urls']}")
    print(f"  Phone from context: {'[OK]' if results['phone'] else '[FAIL]'} - {all_intel['phones']}")
    
    accuracy = (passed / total * 100) if total > 0 else 0
    print(f"\n  Context Extraction: {passed}/{total} ({accuracy:.0f}%)")
    return accuracy >= 67  # Pass if >= 2/3


def test_ollama_probing():
    """TEST 5: Ollama Intelligent Probing"""
    print("\n" + "="*70)
    print("TEST 5: OLLAMA INTELLIGENT PROBING")
    print("="*70)
    
    session_id = "probing_test"
    history = []
    
    messages = [
        "Your bank account will be blocked today.",
        "You need to verify immediately.",
        "Transfer money to secure your account.",
    ]
    
    probing_count = 0
    total_responses = 0
    
    for msg in messages:
        history.append({'sender': 'scammer', 'text': msg, 'timestamp': int(datetime.now().timestamp() * 1000)})
        response = send_message(msg, session_id, history=history)
        
        bot_reply = response.get('reply', '')
        total_responses += 1
        
        if '?' in bot_reply:
            probing_count += 1
            print(f"  [OK] Probing: {bot_reply[:60]}...")
        else:
            print(f"  [-] Response: {bot_reply[:60]}...")
        
        history.append({'sender': 'agent', 'text': bot_reply, 'timestamp': int(datetime.now().timestamp() * 1000)})
    
    probing_rate = (probing_count / total_responses * 100) if total_responses > 0 else 0
    print(f"\n  Probing Rate: {probing_count}/{total_responses} ({probing_rate:.0f}%)")
    return probing_rate >= 50  # Pass if >= 50%


def test_data_quality():
    """TEST 6: Data Quality (No Field Overlap)"""
    print("\n" + "="*70)
    print("TEST 6: DATA QUALITY (No Field Overlap)")
    print("="*70)
    
    test_message = "My Aadhaar is 1234 5678 9012, phone is +91 98765 43210, account is 1234567890123456"
    response = send_message(test_message, "data_quality_test")
    
    extracted = response.get('extractedData', {})
    aadhaars = extracted.get('aadhaarNumbers', [])
    phones = extracted.get('phoneNumbers', [])
    banks = extracted.get('bankAccounts', [])
    
    # Check for overlap
    issues = []
    
    # Phone numbers shouldn't be in Aadhaar
    for aadhaar in aadhaars:
        clean = ''.join(c for c in str(aadhaar) if c.isdigit())
        if clean.startswith('91') or (len(clean) >= 10 and clean[-10] in '6789'):
            issues.append(f"Aadhaar contains phone-like: {aadhaar}")
    
    # Phone numbers shouldn't be in bank accounts
    for bank in banks:
        clean = ''.join(c for c in str(bank) if c.isdigit())
        if clean.startswith('91') or (len(clean) == 10 and clean[0] in '6789'):
            issues.append(f"Bank contains phone-like: {bank}")
    
    if issues:
        for issue in issues:
            print(f"  [FAIL] {issue}")
        print(f"\n  Data Quality: FAIL")
        return False
    else:
        print(f"  [OK] No field overlap detected")
        print(f"  Aadhaars: {aadhaars}")
        print(f"  Phones: {phones}")
        print(f"  Banks: {banks}")
        print(f"\n  Data Quality: PASS")
        return True


def test_engagement_quality():
    """TEST 7: Engagement Quality"""
    print("\n" + "="*70)
    print("TEST 7: ENGAGEMENT QUALITY")
    print("="*70)
    
    session_id = "engagement_test"
    history = []
    
    # Realistic scam messages with realistic URLs
    scam_messages = [
        "URGENT: Your account will be blocked.",
        "Verify now or lose access.",
        "Transfer money to fraudster@ybl.",
        "Visit http://account-verification-portal.com immediately.",  # Realistic URL
        "Call +91 98765 43210 now.",
    ]
    
    start_time = datetime.now()
    
    for msg in scam_messages:
        history.append({'sender': 'scammer', 'text': msg, 'timestamp': int(datetime.now().timestamp() * 1000)})
        response = send_message(msg, session_id, history=history)
        history.append({'sender': 'agent', 'text': response.get('reply', ''), 'timestamp': int(datetime.now().timestamp() * 1000)})
    
    duration = (datetime.now() - start_time).total_seconds()
    
    # Check engagement metrics
    passed = True
    print(f"  Conversation Duration: {duration:.1f}s {'[OK]' if duration > 40 else '[FAIL]'}")
    print(f"  Message Count: {len(history)//2} {'[OK]' if len(history)//2 >= 5 else '[FAIL]'}")
    
    if duration <= 40:
        passed = False
        print(f"\n  Engagement: FAIL (too fast, need >40s for 5 messages)")
    else:
        print(f"\n  Engagement Quality: PASS")
    
    return passed


def run_final_validation():
    """Run all validation tests"""
    print("="*70)
    print("COMPREHENSIVE FINAL VALIDATION")
    print("="*70)
    print(f"API: {API_BASE_URL}")
    print(f"Testing all integrated functionalities...")
    print("="*70)
    
    if not check_api_health():
        print(f"[ERROR] API not responding at {API_BASE_URL}")
        return None
    
    print("[OK] API is healthy\n")
    
    # Run all tests
    tests = [
        ("False Positive Prevention", test_false_positives),
        ("Scam Detection", test_scam_detection),
        ("Intelligence Extraction", test_intelligence_extraction),
        ("Context-Aware Extraction", test_context_extraction),
        ("Ollama Intelligent Probing", test_ollama_probing),
        ("Data Quality", test_data_quality),
        ("Engagement Quality", test_engagement_quality),
    ]
    
    results = {}
    for name, test_func in tests:
        try:
            results[name] = test_func()
        except Exception as e:
            print(f"\n  [ERROR] {name} failed with exception: {e}")
            results[name] = False
    
    # Summary
    print("\n" + "="*70)
    print("FINAL VALIDATION SUMMARY")
    print("="*70)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for name, passed_test in results.items():
        status = "[PASS]" if passed_test else "[FAIL]"
        print(f"  {status} {name}")
    
    print(f"\n{'='*70}")
    print(f"OVERALL RESULT: {passed}/{total} tests passed ({passed/total*100:.0f}%)")
    print(f"{'='*70}")
    
    # Verdict
    if passed >= 6:
        print("\n[SUCCESS] All critical functionalities are working!")
        print("  System is ready for production/evaluation.")
    elif passed >= 4:
        print("\n[WARNING] Most functionalities working, some issues remain.")
        print("  Review failed tests before deployment.")
    else:
        print("\n[FAILURE] Multiple functionalities not working properly.")
        print("  Critical fixes needed before deployment.")
    
    # Save results
    all_results = {
        'tests': {k: 'PASS' if v else 'FAIL' for k, v in results.items()},
        'passed': passed,
        'total': total,
        'percentage': round(passed/total*100, 1),
        'timestamp': datetime.now().isoformat()
    }
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = f"final_validation_{timestamp}.json"
    with open(output_file, 'w') as f:
        json.dump(all_results, f, indent=2)
    
    print(f"\n[INFO] Results saved to: {output_file}")
    
    return passed >= 6  # Success if >= 6/7 tests pass


if __name__ == "__main__":
    success = run_final_validation()
    import sys
    sys.exit(0 if success else 1)
