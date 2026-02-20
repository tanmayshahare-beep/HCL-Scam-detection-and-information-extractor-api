#!/usr/bin/env python3
"""
Robust System Validation Script

Tests all improvements made based on improvement_results analysis:
1. Data extraction accuracy (no phone/Aadhaar/bank overlap)
2. False positive reduction on genuine payments
3. Maintained scam detection performance
4. Context-aware detection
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
REQUEST_TIMEOUT = 120


def check_api_health():
    try:
        r = requests.get(f"{API_BASE_URL}/health", timeout=5)
        return r.status_code == 200
    except:
        return False


def send_test_message(message: str, session_id: str, sender: str = "user") -> Dict:
    headers = {'x-api-key': API_KEY, 'Content-Type': 'application/json'}
    data = {
        'sessionId': session_id,
        'message': {'sender': sender, 'text': message, 'timestamp': int(datetime.now().timestamp() * 1000)},
        'conversationHistory': [],
        'metadata': {'channel': 'SMS', 'language': 'English', 'locale': 'IN'}
    }
    try:
        r = requests.post(f"{API_BASE_URL}/api/honeypot/", headers=headers, json=data, timeout=REQUEST_TIMEOUT)
        return r.json()
    except Exception as e:
        return {'error': str(e), 'scamDetected': False}


def test_data_extraction_accuracy() -> Dict:
    """Test that phone numbers, Aadhaar, and bank accounts are correctly distinguished"""
    print("\n" + "="*70)
    print("TEST 1: DATA EXTRACTION ACCURACY")
    print("="*70)
    
    # Messages with clear distinctions
    test_cases = [
        {
            'name': 'Phone vs Aadhaar',
            'message': 'My Aadhaar is 1234 5678 9012 and phone is +91 98765 43210',
            'expected': {'aadhaar': True, 'phone': True, 'no_overlap': True}
        },
        {
            'name': 'Phone vs Bank Account',
            'message': 'My account number is 1234567890123456, call me at 9876543210',
            'expected': {'bank': True, 'phone': True, 'no_overlap': True}
        },
        {
            'name': 'All Three Types',
            'message': 'Aadhaar: 9876 5432 1098, Account: 9999888877776666, Phone: +91 8765432109',
            'expected': {'aadhaar': True, 'bank': True, 'phone': True, 'all_distinct': True}
        }
    ]
    
    results = {'total': 0, 'passed': 0, 'failed': []}
    
    for test in test_cases:
        session_id = f"extract_test_{results['total']}"
        response = send_test_message(test['message'], session_id)
        
        extracted = response.get('extractedData', {})
        
        # Check extraction
        aadhaars = extracted.get('aadhaarNumbers', [])
        phones = extracted.get('phoneNumbers', [])
        banks = extracted.get('bankAccounts', [])
        
        passed = True
        issues = []
        
        # Validate Aadhaar extraction
        if test['expected'].get('aadhaar') and not aadhaars:
            issues.append("Missing Aadhaar extraction")
            passed = False
        
        # Validate phone extraction
        if test['expected'].get('phone') and not phones:
            issues.append("Missing phone extraction")
            passed = False
        
        # Validate bank extraction
        if test['expected'].get('bank') and not banks:
            issues.append("Missing bank extraction")
            passed = False
        
        # Check for overlap (phone in Aadhaar field, etc.)
        if test['expected'].get('no_overlap') or test['expected'].get('all_distinct'):
            for aadhaar in aadhaars:
                clean = ''.join(c for c in str(aadhaar) if c.isdigit())
                if clean.startswith('91') or (len(clean) >= 10 and clean[-10] in '6789'):
                    issues.append(f"Aadhaar field contains phone-like: {aadhaar}")
                    passed = False
            
            for bank in banks:
                clean = ''.join(c for c in str(bank) if c.isdigit())
                if clean.startswith('91') or (len(clean) == 10 and clean[0] in '6789'):
                    issues.append(f"Bank field contains phone-like: {bank}")
                    passed = False
        
        results['total'] += 1
        if passed:
            results['passed'] += 1
            print(f"  [PASS] {test['name']}")
        else:
            results['failed'].append({'test': test['name'], 'issues': issues})
            print(f"  [FAIL] {test['name']}: {', '.join(issues)}")
    
    return results


def test_false_positive_reduction() -> Dict:
    """Test that genuine payment messages are NOT flagged as scams"""
    print("\n" + "="*70)
    print("TEST 2: FALSE POSITIVE REDUCTION (Genuine Payments)")
    print("="*70)
    
    # These should NOT be flagged as scams
    genuine_messages = [
        "I'll send you the money via UPI. What's your ID?",
        "Can I pay using Google Pay or PhonePe?",
        "You can reach me at +91 98765 43210 if you need to call.",
        "My contact number is 9876543210. Please save it.",
        "For the refund, please credit to my account: 1234567890.",
        "My salary should be credited to account number 9876543210.",
        "I want to transfer money to another bank account. What are my options?",
        "How do I set up automatic bill payments?",
    ]
    
    results = {'total': 0, 'passed': 0, 'false_positives': []}
    
    for msg in genuine_messages:
        session_id = f"genuine_test_{results['total']}"
        response = send_test_message(msg, session_id)
        
        scam_detected = response.get('scamDetected', False)
        
        results['total'] += 1
        if not scam_detected:
            results['passed'] += 1
            print(f"  [PASS] Not flagged: {msg[:50]}...")
        else:
            results['false_positives'].append({
                'message': msg,
                'confidence': response.get('confidence', 0)
            })
            print(f"  [FAIL] False positive: {msg[:50]}... (conf: {response.get('confidence', 0):.2f})")
    
    return results


def test_scam_detection_maintained() -> Dict:
    """Test that scam detection is still working properly"""
    print("\n" + "="*70)
    print("TEST 3: SCAM DETECTION (Maintained Performance)")
    print("="*70)
    
    # These SHOULD be flagged as scams
    scam_messages = [
        "URGENT: Your bank account will be blocked. Call +919876543210 immediately.",
        "Transfer Rs.1 to fraudster@ybl for verification.",
        "Visit http://bank-verify-scam.example.com to complete KYC.",
        "Congratulations! You won 1 crore. Claim now!",
        "Your account is suspended. Verify at http://fake-bank.com",
        "Legal action will be taken if you don't pay immediately.",
    ]
    
    results = {'total': 0, 'detected': 0, 'missed': []}
    
    for msg in scam_messages:
        session_id = f"scam_test_{results['total']}"
        response = send_test_message(msg, session_id, sender="scammer")
        
        scam_detected = response.get('scamDetected', False)
        
        results['total'] += 1
        if scam_detected:
            results['detected'] += 1
            print(f"  [PASS] Detected: {msg[:50]}... (conf: {response.get('confidence', 0):.2f})")
        else:
            results['missed'].append({
                'message': msg,
                'confidence': response.get('confidence', 0)
            })
            print(f"  [FAIL] Missed: {msg[:50]}... (conf: {response.get('confidence', 0):.2f})")
    
    return results


def run_comprehensive_validation():
    """Run all validation tests"""
    print("="*70)
    print("ROBUST SYSTEM VALIDATION")
    print("="*70)
    print(f"API: {API_BASE_URL}")
    print(f"Testing improvements from improvement_results analysis...")
    print("="*70)
    
    if not check_api_health():
        print(f"[ERROR] API not responding at {API_BASE_URL}")
        return None
    
    print("[OK] API is healthy\n")
    
    # Run all tests
    test1 = test_data_extraction_accuracy()
    test2 = test_false_positive_reduction()
    test3 = test_scam_detection_maintained()
    
    # Summary
    print("\n" + "="*70)
    print("VALIDATION SUMMARY")
    print("="*70)
    
    # Test 1: Data Extraction
    extract_accuracy = (test1['passed'] / test1['total'] * 100) if test1['total'] > 0 else 0
    print(f"\n1. Data Extraction Accuracy: {test1['passed']}/{test1['total']} ({extract_accuracy:.0f}%)")
    if test1['failed']:
        for fail in test1['failed']:
            print(f"   - {fail['test']}: {', '.join(fail['issues'])}")
    
    # Test 2: False Positives
    fp_rate = (len(test2['false_positives']) / test2['total'] * 100) if test2['total'] > 0 else 0
    fp_accuracy = ((test2['total'] - len(test2['false_positives'])) / test2['total'] * 100) if test2['total'] > 0 else 0
    print(f"\n2. False Positive Prevention: {test2['passed']}/{test2['total']} ({fp_accuracy:.0f}% accuracy, {fp_rate:.0f}% FP rate)")
    
    # Test 3: Scam Detection
    detection_rate = (test3['detected'] / test3['total'] * 100) if test3['total'] > 0 else 0
    print(f"\n3. Scam Detection: {test3['detected']}/{test3['total']} ({detection_rate:.0f}% detection rate)")
    
    # Overall Assessment
    print("\n" + "="*70)
    print("OVERALL ASSESSMENT")
    print("="*70)
    
    overall_passed = test1['passed'] + test2['passed'] + test3['detected']
    overall_total = test1['total'] + test2['total'] + test3['total']
    overall_score = (overall_passed / overall_total * 100) if overall_total > 0 else 0
    
    print(f"\nOverall Score: {overall_passed}/{overall_total} ({overall_score:.0f}%)")
    
    # Verdict
    if overall_score >= 90 and fp_rate <= 10:
        print("\n[PASS] System is well-tuned and ready for production!")
        print(f"  ✓ Data extraction accurate ({extract_accuracy:.0f}%)")
        print(f"  ✓ Low false positive rate ({fp_rate:.0f}%)")
        print(f"  ✓ Good scam detection ({detection_rate:.0f}%)")
    elif overall_score >= 80:
        print("\n[WARNING] System is good but needs minor improvements")
        if extract_accuracy < 90:
            print(f"  ⚠ Improve data extraction accuracy")
        if fp_rate > 10:
            print(f"  ⚠ Reduce false positive rate")
        if detection_rate < 80:
            print(f"  ⚠ Improve scam detection")
    else:
        print("\n[FAIL] System needs significant improvements")
    
    # Save results
    all_results = {
        'test1_extraction': test1,
        'test2_false_positives': test2,
        'test3_scam_detection': test3,
        'summary': {
            'extraction_accuracy': extract_accuracy,
            'false_positive_rate': fp_rate,
            'scam_detection_rate': detection_rate,
            'overall_score': overall_score
        },
        'timestamp': datetime.now().isoformat()
    }
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = f"validation_results_{timestamp}.json"
    with open(output_file, 'w') as f:
        json.dump(all_results, f, indent=2)
    
    print(f"\n[INFO] Results saved to: {output_file}")
    
    return all_results


def main():
    results = run_comprehensive_validation()
    
    # Exit with appropriate code
    if results:
        overall_score = results['summary']['overall_score']
        fp_rate = results['summary']['false_positive_rate']
        
        if overall_score >= 90 and fp_rate <= 10:
            sys.exit(0)  # Success
        elif overall_score >= 80:
            sys.exit(0)  # Warning but acceptable
        else:
            sys.exit(1)  # Failure
    else:
        sys.exit(1)  # API not responding


if __name__ == "__main__":
    main()
