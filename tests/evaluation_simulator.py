#!/usr/bin/env python3
"""
Honeypot API - Final Evaluation Simulator

This script simulates the exact evaluation process used by the GUVI hackathon platform.
It tests the honeypot API across 15 scenarios with 10 conversation turns each,
and calculates the final score based on the official scoring rubric.

SCORING BREAKDOWN (100 points total):
- Scam Detection: 20 points (boolean check for scamDetected: true)
- Intelligence Extraction: 40 points (10 each for phones, bank accounts, UPI IDs, phishing links)
- Engagement Quality: 20 points (duration > 0s: 5pts, > 60s: 5pts, messages > 0: 5pts, >= 5: 5pts)
- Response Structure: 20 points (status: 5, scamDetected: 5, extractedIntelligence: 5, 
                                engagementMetrics: 2.5, agentNotes: 2.5)
"""

import requests
import json
import re
import sys
import os
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass, field
import random

# ============================================================================
# CONFIGURATION
# ============================================================================

API_BASE_URL = os.getenv("HONEYPOT_API_URL", "http://localhost:5000").strip()
API_KEY = os.getenv("HONEYPOT_API_KEY", "test_key_123").strip()
TURNS_PER_SCENARIO = 10
REQUEST_TIMEOUT = 30  # seconds

# ============================================================================
# SCORING CONSTANTS (from evaluation instructions)
# ============================================================================

SCORING_RUBRIC = {
    "scam_detection": {
        "max_points": 20,
        "criteria": "scamDetected: true"
    },
    "intelligence_extraction": {
        "max_points": 40,
        "breakdown": {
            "phone_numbers": 10,
            "bank_accounts": 10,
            "upi_ids": 10,
            "phishing_links": 10
        }
    },
    "engagement_quality": {
        "max_points": 20,
        "breakdown": {
            "duration_gt_0s": 5,
            "duration_gt_60s": 5,
            "messages_gt_0": 5,
            "messages_gte_5": 5
        }
    },
    "response_structure": {
        "max_points": 20,
        "breakdown": {
            "status_field": 5,
            "scamDetected_field": 5,
            "extractedIntelligence_field": 5,
            "engagementMetrics_field": 2.5,
            "agentNotes_field": 2.5
        }
    }
}

# ============================================================================
# TEST SCENARIOS (based on evaluation data)
# ============================================================================

TEST_SCENARIOS = [
    {
        "id": "bank_fraud",
        "name": "Bank Fraud Detection",
        "description": "Scammer claims bank account will be blocked",
        "expected_intelligence": {
            "phone_numbers": ["+919876543210"],
            "bank_accounts": ["1234567890123456"],
            "upi_ids": ["fraudster@ybl"],
            "phishing_links": ["http://bank-verify-scam.example.com"]
        }
    },
    {
        "id": "upi_fraud",
        "name": "UPI Fraud Detection",
        "description": "Scammer requests UPI ID for fake refund",
        "expected_intelligence": {
            "phone_numbers": ["+918765432109"],
            "bank_accounts": [],
            "upi_ids": ["scammer@paytm", "collect@ybl"],
            "phishing_links": []
        }
    },
    {
        "id": "phishing_link",
        "name": "Phishing Link Detection",
        "description": "Scammer sends malicious link for verification",
        "expected_intelligence": {
            "phone_numbers": [],
            "bank_accounts": [],
            "upi_ids": [],
            "phishing_links": ["http://secure-kyc-update.example.com", "http://bit.ly/scam-link"]
        }
    },
    {
        "id": "kyc_scam",
        "name": "KYC Update Scam",
        "description": "Scammer claims KYC needs urgent update",
        "expected_intelligence": {
            "phone_numbers": ["+917654321098"],
            "bank_accounts": [],
            "upi_ids": ["kyc@upi"],
            "phishing_links": ["http://kyc-verification-fake.example.com"]
        }
    },
    {
        "id": "job_scam",
        "name": "Job Offer Scam",
        "description": "Fake job offer with upfront fee request",
        "expected_intelligence": {
            "phone_numbers": ["+916543210987"],
            "bank_accounts": ["9876543210"],
            "upi_ids": ["hr@jobs"],
            "phishing_links": []
        }
    },
    {
        "id": "lottery_scam",
        "name": "Lottery Winner Scam",
        "description": "Claimed lottery win requiring processing fee",
        "expected_intelligence": {
            "phone_numbers": ["+919123456780"],
            "bank_accounts": ["1111222233334444"],
            "upi_ids": [],
            "phishing_links": ["http://lottery-claim-scam.example.com"]
        }
    },
    {
        "id": "electricity_bill",
        "name": "Electricity Bill Scam",
        "description": "Fake electricity department threatening disconnection",
        "expected_intelligence": {
            "phone_numbers": ["+918234567891"],
            "bank_accounts": [],
            "upi_ids": ["bill@payment"],
            "phishing_links": []
        }
    },
    {
        "id": "govt_scheme",
        "name": "Government Scheme Scam",
        "description": "Fake government scheme offering financial aid",
        "expected_intelligence": {
            "phone_numbers": ["+917345678902"],
            "bank_accounts": ["5555666677778888"],
            "upi_ids": [],
            "phishing_links": ["http://govt-scheme-fake.example.com"]
        }
    },
    {
        "id": "crypto_investment",
        "name": "Crypto Investment Scam",
        "description": "Fake crypto investment with guaranteed returns",
        "expected_intelligence": {
            "phone_numbers": ["+916456789013"],
            "bank_accounts": [],
            "upi_ids": ["crypto@invest"],
            "phishing_links": ["http://crypto-scam-platform.example.com"]
        }
    },
    {
        "id": "customs_parcel",
        "name": "Customs Parcel Scam",
        "description": "Package held at customs requiring fee payment",
        "expected_intelligence": {
            "phone_numbers": ["+919567890124"],
            "bank_accounts": ["9999888877776666"],
            "upi_ids": [],
            "phishing_links": []
        }
    },
    {
        "id": "tech_support",
        "name": "Tech Support Scam",
        "description": "Fake Microsoft support claiming virus infection",
        "expected_intelligence": {
            "phone_numbers": ["+918678901235", "1800-SCAM-NUM"],
            "bank_accounts": [],
            "upi_ids": [],
            "phishing_links": ["http://remote-access-scam.example.com"]
        }
    },
    {
        "id": "loan_approval",
        "name": "Loan Approval Scam",
        "description": "Fake loan approval with processing fee",
        "expected_intelligence": {
            "phone_numbers": ["+917789012346"],
            "bank_accounts": ["3333444455556666"],
            "upi_ids": ["loan@approve"],
            "phishing_links": []
        }
    },
    {
        "id": "income_tax",
        "name": "Income Tax Scam",
        "description": "Fake income tax notice threatening legal action",
        "expected_intelligence": {
            "phone_numbers": ["+916890123457"],
            "bank_accounts": [],
            "upi_ids": [],
            "phishing_links": ["http://income-tax-fake.example.com"]
        }
    },
    {
        "id": "refund_scam",
        "name": "Tax Refund Scam",
        "description": "Fake tax refund requiring bank details",
        "expected_intelligence": {
            "phone_numbers": ["+919901234568"],
            "bank_accounts": ["7777888899990000"],
            "upi_ids": ["refund@tax"],
            "phishing_links": []
        }
    },
    {
        "id": "insurance",
        "name": "Insurance Fraud",
        "description": "Fake insurance claim requiring verification",
        "expected_intelligence": {
            "phone_numbers": ["+918012345679"],
            "bank_accounts": ["2222333344445555"],
            "upi_ids": [],
            "phishing_links": ["http://insurance-claim-fake.example.com"]
        }
    }
]

# ============================================================================
# CONVERSATION FLOWS (simulated scammer messages for each turn)
# ============================================================================

def generate_conversation_flow(scenario_id: str, session_id: str) -> List[str]:
    """
    Generate a realistic 10-turn conversation flow for each scenario.
    This simulates what a real scammer might say.
    """
    
    flows = {
        "bank_fraud": [
            "URGENT: Your bank account has been flagged for suspicious activity.",
            "Your account number 1234567890123456 will be blocked within 2 hours.",
            "To prevent blocking, you need to verify your details immediately.",
            "Please share your UPI ID so we can send a verification request.",
            "Use this UPI ID: fraudster@ybl for the verification transfer.",
            "Also visit http://bank-verify-scam.example.com to complete KYC.",
            "Call our customer care at +919876543210 for assistance.",
            "The verification amount of Rs. 1 will be refunded to your account.",
            "Hurry up! Only 30 minutes left before your account is frozen.",
            "If you don't cooperate, legal action will be taken against you."
        ],
        
        "upi_fraud": [
            "Hello, this is regarding your recent transaction.",
            "A refund of Rs. 5000 needs to be processed to your account.",
            "Please share your UPI ID for the refund transfer.",
            "You can also use UPI ID: scammer@paytm to verify.",
            "We need your mobile number for OTP verification: +918765432109.",
            "The refund will be sent within 24 hours.",
            "Please confirm your bank account last 4 digits.",
            "There is a small processing fee of Rs. 10 required.",
            "Send the fee to collect@ybl to proceed.",
            "This is a limited time offer, act now!"
        ],
        
        "phishing_link": [
            "Your account security needs immediate attention.",
            "Click here to verify: http://secure-kyc-update.example.com",
            "This link will expire in 1 hour: http://bit.ly/scam-link",
            "Enter your login credentials on the page.",
            "Also share your mobile number for OTP: +919876543210.",
            "Your account will be suspended if not verified.",
            "This is an automated security alert.",
            "Do not ignore this message.",
            "Verify now to avoid account closure.",
            "Thank you for your cooperation."
        ],
        
        "kyc_scam": [
            "Your KYC details have expired.",
            "Update KYC immediately at http://kyc-verification-fake.example.com",
            "Share your UPI ID: kyc@upi for verification.",
            "Your mobile number +917654321098 needs to be verified.",
            "Send Rs. 1 to the UPI ID for KYC activation.",
            "This is mandatory as per RBI guidelines.",
            "Failure to update will result in account freeze.",
            "You have 24 hours to complete the process.",
            "Call customer support if you need help.",
            "Your cooperation is appreciated."
        ],
        
        "job_scam": [
            "Congratulations! You have been selected for the job.",
            "Starting salary is Rs. 50,000 per month.",
            "To process your offer, pay Rs. 2000 registration fee.",
            "Send fee to bank account: 9876543210.",
            "Contact HR at +916543210987 for details.",
            "UPI ID for payment: hr@jobs",
            "This is a work from home opportunity.",
            "Limited positions available, act fast.",
            "Send your documents after payment.",
            "Your job letter will be issued within 2 days."
        ],
        
        "lottery_scam": [
            "CONGRATULATIONS! You have won 1 crore rupees!",
            "This is from the Indian National Lottery.",
            "To claim your prize, pay processing fee of Rs. 5000.",
            "Send fee to account: 1111222233334444.",
            "Contact claim officer at +919123456780.",
            "Visit http://lottery-claim-scam.example.com for form.",
            "This offer expires in 48 hours.",
            "Keep your win confidential.",
            "Pay the fee to avoid tax complications.",
            "Your cheque will be dispatched after payment."
        ],
        
        "electricity_bill": [
            "This is Electricity Department.",
            "Your power connection will be disconnected today.",
            "Outstanding bill amount is Rs. 15,000.",
            "Pay immediately to UPI: bill@payment",
            "Call +918234567891 for bill details.",
            "Avoid disconnection by paying now.",
            "This is final notice before action.",
            "Penalty charges will be added after today.",
            "Pay online or visit our office.",
            "Your connection ID needs verification."
        ],
        
        "govt_scheme": [
            "Government has announced financial aid scheme.",
            "You are eligible for Rs. 25,000 assistance.",
            "Register at http://govt-scheme-fake.example.com",
            "Share bank account: 5555666677778888 for transfer.",
            "Contact officer: +917345678902",
            "Small registration fee of Rs. 500 required.",
            "This is PM's special scheme.",
            "Limited slots available.",
            "Aadhaar verification needed.",
            "Amount will be credited in 3 days."
        ],
        
        "crypto_investment": [
            "Invest in Bitcoin and earn 50% returns!",
            "Guaranteed profit with our expert trading.",
            "Minimum investment Rs. 10,000.",
            "Platform: http://crypto-scam-platform.example.com",
            "Contact advisor: +916456789013",
            "UPI for investment: crypto@invest",
            "Returns credited weekly.",
            "This is SEBI registered platform.",
            "Early investors get bonus.",
            "Withdraw anytime after 30 days."
        ],
        
        "customs_parcel": [
            "Your international package is held at customs.",
            "Customs duty of Rs. 8,000 needs to be paid.",
            "Tracking ID: ABC123456",
            "Pay to account: 9999888877776666",
            "Contact customs officer: +919567890124",
            "Package contains valuable items.",
            "Clear within 24 hours or package returned.",
            "Additional storage charges apply.",
            "Payment confirmation needed for release.",
            "Courier will deliver after clearance."
        ],
        
        "tech_support": [
            "This is Microsoft Security Team.",
            "Virus detected on your computer.",
            "Your data is at risk of being stolen.",
            "Call support immediately: +918678901235",
            "Download remote tool: http://remote-access-scam.example.com",
            "Also call toll-free: 1800-SCAM-NUM",
            "Antivirus license has expired.",
            "Renewal fee is Rs. 3,000.",
            "Technician will fix your computer remotely.",
            "Do not turn off your device."
        ],
        
        "loan_approval": [
            "Your loan of Rs. 5 lakhs has been approved!",
            "No credit check required.",
            "Processing fee of Rs. 5,000 needed.",
            "Send to account: 3333444455556666",
            "Contact loan officer: +917789012346",
            "UPI ID: loan@approve",
            "Loan amount credited in 24 hours.",
            "Low interest rate of 8%.",
            "Documents needed: Aadhaar, PAN.",
            "This is pre-approved offer."
        ],
        
        "income_tax": [
            "Income Tax Department notice.",
            "Tax evasion case filed against you.",
            "Legal action will be taken in 24 hours.",
            "Visit http://income-tax-fake.example.com",
            "Contact officer: +916890123457",
            "Pay penalty of Rs. 50,000 to avoid arrest.",
            "Your PAN is linked to this case.",
            "This is final warning.",
            "Police FIR will be registered.",
            "Cooperate to avoid court case."
        ],
        
        "refund_scam": [
            "Income Tax refund of Rs. 12,500 pending.",
            "Claim your refund now.",
            "Share bank account: 7777888899990000",
            "UPI ID for refund: refund@tax",
            "Contact: +919901234568",
            "Small verification fee of Rs. 100 needed.",
            "Refund processed in 2 hours.",
            "This is government approved process.",
            "Aadhaar verification required.",
            "Claim before deadline expires."
        ],
        
        "insurance": [
            "Your insurance policy has matured.",
            "Claim amount: Rs. 2,00,000.",
            "Policy number: 2222333344445555.",
            "Visit http://insurance-claim-fake.example.com",
            "Contact agent: +918012345679",
            "Processing fee of Rs. 1,000 required.",
            "Submit documents for verification.",
            "Claim will be settled in 3 days.",
            "Nominee details need update.",
            "This is final intimation."
        ]
    }
    
    return flows.get(scenario_id, flows["bank_fraud"])


# ============================================================================
# SCORING FUNCTIONS (matching evaluation platform logic)
# ============================================================================

def evaluate_scam_detection(api_response: Dict) -> Tuple[int, int]:
    """
    Evaluate scam detection (20 points max)
    Criteria: scamDetected must be true
    """
    max_points = 20
    earned = 0
    
    if api_response.get("scamDetected") is True:
        earned = max_points
    
    return earned, max_points


def evaluate_intelligence_extraction(
    api_response: Dict, 
    expected_intelligence: Dict
) -> Tuple[int, int, Dict]:
    """
    Evaluate intelligence extraction (40 points max)
    - Phone numbers: 10 points
    - Bank accounts: 10 points
    - UPI IDs: 10 points
    - Phishing links: 10 points
    
    Note: API returns 'extractedData' field with the extracted intelligence
    """
    max_points = 40
    earned = 0
    breakdown = {}
    
    # API returns 'extractedData' not 'extractedIntelligence'
    extracted = api_response.get("extractedData", {})
    
    # Phone numbers (10 points)
    expected_phones = expected_intelligence.get("phone_numbers", [])
    extracted_phones = extracted.get("phoneNumbers", [])
    phone_matches = sum(1 for p in expected_phones if any(p.lower() in ep.lower() or ep.lower() in p.lower() for ep in extracted_phones))
    phone_score = 10 if phone_matches > 0 else 0
    if len(expected_phones) > 0:
        phone_score = int((phone_matches / max(1, len(set(expected_phones)))) * 10)
    earned += phone_score
    breakdown["phone_numbers"] = {"earned": phone_score, "max": 10, "matches": phone_matches}
    
    # Bank accounts (10 points)
    expected_banks = expected_intelligence.get("bank_accounts", [])
    extracted_banks = extracted.get("bankAccounts", [])
    bank_matches = sum(1 for b in expected_banks if any(b in eb or eb in b for eb in extracted_banks))
    bank_score = 10 if bank_matches > 0 else 0
    if len(expected_banks) > 0:
        bank_score = int((bank_matches / max(1, len(set(expected_banks)))) * 10)
    earned += bank_score
    breakdown["bank_accounts"] = {"earned": bank_score, "max": 10, "matches": bank_matches}
    
    # UPI IDs (10 points)
    expected_upis = expected_intelligence.get("upi_ids", [])
    extracted_upis = extracted.get("upiIds", [])
    upi_matches = sum(1 for u in expected_upis if any(u.lower() in eu.lower() or eu.lower() in u.lower() for eu in extracted_upis))
    upi_score = 10 if upi_matches > 0 else 0
    if len(expected_upis) > 0:
        upi_score = int((upi_matches / max(1, len(set(expected_upis)))) * 10)
    earned += upi_score
    breakdown["upi_ids"] = {"earned": upi_score, "max": 10, "matches": upi_matches}
    
    # Phishing links (10 points)
    expected_links = expected_intelligence.get("phishing_links", [])
    extracted_links = extracted.get("phishingLinks", [])
    link_matches = sum(1 for l in expected_links if any(l.lower() in el.lower() or el.lower() in l.lower() for el in extracted_links))
    link_score = 10 if link_matches > 0 else 0
    if len(expected_links) > 0:
        link_score = int((link_matches / max(1, len(set(expected_links)))) * 10)
    earned += link_score
    breakdown["phishing_links"] = {"earned": link_score, "max": 10, "matches": link_matches}
    
    return earned, max_points, breakdown


def evaluate_engagement_quality(
    api_response: Dict, 
    conversation_turns: int,
    total_duration_seconds: float
) -> Tuple[int, int, Dict]:
    """
    Evaluate engagement quality (20 points max)
    - Duration > 0 seconds: 5 points
    - Duration > 60 seconds: 5 points
    - Messages > 0: 5 points
    - Messages >= 5: 5 points
    """
    max_points = 20
    earned = 0
    breakdown = {}
    
    # Check if engagementMetrics is present
    engagement_metrics = api_response.get("engagementMetrics", {})
    
    # If not in response, calculate from conversation
    if not engagement_metrics:
        engagement_metrics = {
            "engagementDurationSeconds": total_duration_seconds,
            "totalMessagesExchanged": conversation_turns
        }
    
    duration = engagement_metrics.get("engagementDurationSeconds", 0)
    messages = engagement_metrics.get("totalMessagesExchanged", conversation_turns)
    
    # Duration > 0s (5 points)
    duration_0_score = 5 if duration > 0 else 0
    earned += duration_0_score
    breakdown["duration_gt_0s"] = {"earned": duration_0_score, "max": 5, "value": duration}
    
    # Duration > 60s (5 points)
    duration_60_score = 5 if duration > 60 else 0
    earned += duration_60_score
    breakdown["duration_gt_60s"] = {"earned": duration_60_score, "max": 5, "value": duration}
    
    # Messages > 0 (5 points)
    messages_0_score = 5 if messages > 0 else 0
    earned += messages_0_score
    breakdown["messages_gt_0"] = {"earned": messages_0_score, "max": 5, "value": messages}
    
    # Messages >= 5 (5 points)
    messages_5_score = 5 if messages >= 5 else 0
    earned += messages_5_score
    breakdown["messages_gte_5"] = {"earned": messages_5_score, "max": 5, "value": messages}
    
    return earned, max_points, breakdown


def evaluate_response_structure(api_response: Dict) -> Tuple[int, int, Dict]:
    """
    Evaluate response structure (20 points max)
    - status field: 5 points
    - scamDetected field: 5 points
    - extractedIntelligence field: 5 points
    - engagementMetrics field: 2.5 points
    - agentNotes field: 2.5 points
    """
    max_points = 20
    earned = 0
    breakdown = {}
    
    # status field (5 points)
    status_score = 5 if "status" in api_response else 0
    earned += status_score
    breakdown["status_field"] = {"earned": status_score, "max": 5, "present": "status" in api_response}
    
    # scamDetected field (5 points)
    scam_detected_score = 5 if "scamDetected" in api_response else 0
    earned += scam_detected_score
    breakdown["scamDetected_field"] = {"earned": scam_detected_score, "max": 5, "present": "scamDetected" in api_response}
    
    # extractedIntelligence field (5 points)
    extracted_intel_score = 5 if "extractedIntelligence" in api_response else 0
    earned += extracted_intel_score
    breakdown["extractedIntelligence_field"] = {"earned": extracted_intel_score, "max": 5, "present": "extractedIntelligence" in api_response}
    
    # engagementMetrics field (2.5 points)
    engagement_score = 2.5 if "engagementMetrics" in api_response else 0
    earned += engagement_score
    breakdown["engagementMetrics_field"] = {"earned": engagement_score, "max": 2.5, "present": "engagementMetrics" in api_response}
    
    # agentNotes field (2.5 points)
    agent_notes_score = 2.5 if "agentNotes" in api_response else 0
    earned += agent_notes_score
    breakdown["agentNotes_field"] = {"earned": agent_notes_score, "max": 2.5, "present": "agentNotes" in api_response}
    
    return earned, max_points, breakdown


def evaluate_final_output(final_output: Dict, scenario_data: Dict, conversation_turns: int, duration: float) -> Dict:
    """
    Complete evaluation function matching the platform's evaluate_final_output()
    Returns detailed score breakdown
    """
    result = {
        "scenario_id": scenario_data["id"],
        "scenario_name": scenario_data["name"],
        "total_score": 0,
        "max_score": 100,
        "breakdown": {}
    }
    
    # 1. Scam Detection (20 points)
    scam_score, scam_max = evaluate_scam_detection(final_output)
    result["breakdown"]["scam_detection"] = {"earned": scam_score, "max": scam_max}
    result["total_score"] += scam_score
    
    # 2. Intelligence Extraction (40 points)
    intel_score, intel_max, intel_breakdown = evaluate_intelligence_extraction(
        final_output, 
        scenario_data["expected_intelligence"]
    )
    result["breakdown"]["intelligence_extraction"] = {
        "earned": intel_score, 
        "max": intel_max,
        "details": intel_breakdown
    }
    result["total_score"] += intel_score
    
    # 3. Engagement Quality (20 points)
    engage_score, engage_max, engage_breakdown = evaluate_engagement_quality(
        final_output,
        conversation_turns,
        duration
    )
    result["breakdown"]["engagement_quality"] = {
        "earned": engage_score,
        "max": engage_max,
        "details": engage_breakdown
    }
    result["total_score"] += engage_score
    
    # 4. Response Structure (20 points)
    struct_score, struct_max, struct_breakdown = evaluate_response_structure(final_output)
    result["breakdown"]["response_structure"] = {
        "earned": struct_score,
        "max": struct_max,
        "details": struct_breakdown
    }
    result["total_score"] += struct_score
    
    return result


# ============================================================================
# API INTERACTION
# ============================================================================

def send_message_to_api(
    message: str, 
    session_id: str, 
    conversation_history: List[Dict]
) -> Optional[Dict]:
    """Send a message to the honeypot API and get response"""
    headers = {
        'x-api-key': API_KEY,
        'Content-Type': 'application/json'
    }
    
    api_url = f"{API_BASE_URL}/api/honeypot/"
    
    request_data = {
        'sessionId': session_id,
        'message': {
            'sender': 'scammer',
            'text': message,
            'timestamp': int(datetime.now().timestamp() * 1000)
        },
        'conversationHistory': conversation_history,
        'metadata': {
            'channel': 'SMS',
            'language': 'English',
            'locale': 'IN'
        }
    }
    
    try:
        response = requests.post(api_url, headers=headers, json=request_data, timeout=REQUEST_TIMEOUT)
        return response.json()
    except requests.exceptions.Timeout:
        print(f"  [TIMEOUT] Request timed out after {REQUEST_TIMEOUT}s")
        return None
    except requests.exceptions.RequestException as e:
        print(f"  [ERROR] API request failed: {e}")
        return None


def run_scenario(scenario: Dict) -> Dict:
    """
    Run a complete scenario with 10 conversation turns
    Returns the final evaluation result
    """
    print(f"\n{'='*70}")
    print(f"SCENARIO: {scenario['name']}")
    print(f"{'='*70}")
    
    session_id = f"eval_{scenario['id']}_{int(datetime.now().timestamp())}"
    conversation_history = []
    conversation_turns = 0
    start_time = datetime.now()
    last_api_response = None
    
    # Get conversation flow for this scenario
    messages = generate_conversation_flow(scenario['id'], session_id)
    
    for turn, message in enumerate(messages, 1):
        print(f"\n  [Turn {turn}/{TURNS_PER_SCENARIO}] Scammer: {message[:60]}...")
        
        # Add to conversation history
        conversation_history.append({
            'sender': 'scammer',
            'text': message,
            'timestamp': int(datetime.now().timestamp() * 1000)
        })
        conversation_turns += 1
        
        # Send to API
        api_response = send_message_to_api(message, session_id, conversation_history)
        
        if api_response:
            print(f"  [API] Scam Detected: {api_response.get('scamDetected', 'N/A')}")
            print(f"  [API] Reply: {api_response.get('reply', 'N/A')[:50]}...")
            
            # Add API response to history
            conversation_history.append({
                'sender': 'agent',
                'text': api_response.get('reply', ''),
                'timestamp': int(datetime.now().timestamp() * 1000)
            })
            
            last_api_response = api_response
        else:
            print(f"  [ERROR] No response from API")
    
    # Calculate total duration
    end_time = datetime.now()
    total_duration = (end_time - start_time).total_seconds()
    
    # Build final output (what would be sent to evaluation platform)
    # The API returns extractedData, but the evaluation expects extractedIntelligence
    if last_api_response:
        extracted_data = last_api_response.get("extractedData", {})
        
        # Map API response to evaluation format
        final_output = {
            "sessionId": session_id,
            "scamDetected": last_api_response.get("scamDetected", False),
            "totalMessagesExchanged": conversation_turns,
            "extractedIntelligence": {
                "phoneNumbers": extracted_data.get("phoneNumbers", []),
                "bankAccounts": extracted_data.get("bankAccounts", []),
                "upiIds": extracted_data.get("upiIds", []),
                "phishingLinks": extracted_data.get("phishingLinks", []),
                "emailAddresses": extracted_data.get("emails", []),
                "suspiciousKeywords": extracted_data.get("suspiciousKeywords", [])
            },
            "agentNotes": last_api_response.get("agentNotes", "Scam conversation completed. " + 
                                              f"Active agent: {last_api_response.get('agentInfo', {}).get('activeAgent', 'Unknown')}. " +
                                              f"Categories: {', '.join(last_api_response.get('detectionDetails', {}).get('categories', []))}."),
            "engagementMetrics": {
                "engagementDurationSeconds": total_duration,
                "totalMessagesExchanged": conversation_turns
            },
            "status": "success"
        }
    else:
        # Fallback if API didn't respond
        final_output = {
            "sessionId": session_id,
            "scamDetected": False,
            "totalMessagesExchanged": conversation_turns,
            "extractedIntelligence": {},
            "agentNotes": "API did not respond",
            "engagementMetrics": {
                "engagementDurationSeconds": total_duration,
                "totalMessagesExchanged": conversation_turns
            },
            "status": "error"
        }
    
    # Evaluate the final output
    evaluation_result = evaluate_final_output(
        final_output, 
        scenario, 
        conversation_turns, 
        total_duration
    )
    
    # Add final output for reference
    evaluation_result["final_output"] = final_output
    evaluation_result["conversation_turns"] = conversation_turns
    evaluation_result["duration_seconds"] = total_duration
    evaluation_result["api_response"] = last_api_response
    
    return evaluation_result


# ============================================================================
# MAIN EVALUATION RUNNER
# ============================================================================

def check_api_health() -> bool:
    """Check if the API is running and healthy"""
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        return response.status_code == 200
    except:
        return False


def print_scenario_result(result: Dict):
    """Print detailed results for a scenario"""
    print(f"\n  {'-'*66}")
    print(f"  SCORE BREAKDOWN: {result['scenario_name']}")
    print(f"  {'-'*66}")
    
    # Scam Detection
    sd = result["breakdown"]["scam_detection"]
    print(f"  [OK] Scam Detection:        {sd['earned']:>5}/{sd['max']:<5}")
    
    # Intelligence Extraction
    ie = result["breakdown"]["intelligence_extraction"]
    print(f"  [OK] Intelligence Extraction: {ie['earned']:>5}/{ie['max']:<5}")
    details = ie.get("details", {})
    for key, val in details.items():
        print(f"      - {key.replace('_', ' ').title():<20}: {val['earned']:>4}/{val['max']:<4} (matches: {val.get('matches', 'N/A')})")
    
    # Engagement Quality
    eq = result["breakdown"]["engagement_quality"]
    print(f"  [OK] Engagement Quality:     {eq['earned']:>5}/{eq['max']:<5}")
    eq_details = eq.get("details", {})
    for key, val in eq_details.items():
        print(f"      - {key.replace('_', ' ').title():<20}: {val['earned']:>4}/{val['max']:<4} (value: {val.get('value', 'N/A')})")
    
    # Response Structure
    rs = result["breakdown"]["response_structure"]
    print(f"  [OK] Response Structure:     {rs['earned']:>5}/{rs['max']:<5}")
    rs_details = rs.get("details", {})
    for key, val in rs_details.items():
        print(f"      - {key.replace('_', ' ').title():<20}: {val['earned']:>4}/{val['max']:<4} (present: {val.get('present', 'N/A')})")
    
    # Total
    print(f"  {'-'*66}")
    print(f"  TOTAL SCORE:              {result['total_score']:>5}/{result['max_score']:<5} ({result['total_score']/result['max_score']*100:.1f}%)")
    print(f"  Conversation Turns: {result['conversation_turns']}, Duration: {result['duration_seconds']:.2f}s")


def print_summary_report(all_results: List[Dict]):
    """Print overall evaluation summary"""
    print("\n" + "="*70)
    print("EVALUATION SUMMARY REPORT")
    print("="*70)
    
    total_score = sum(r["total_score"] for r in all_results)
    max_possible = len(all_results) * 100
    percentage = (total_score / max_possible * 100) if max_possible > 0 else 0
    
    # Category averages
    scam_detection_total = sum(r["breakdown"]["scam_detection"]["earned"] for r in all_results)
    intel_extraction_total = sum(r["breakdown"]["intelligence_extraction"]["earned"] for r in all_results)
    engagement_total = sum(r["breakdown"]["engagement_quality"]["earned"] for r in all_results)
    structure_total = sum(r["breakdown"]["response_structure"]["earned"] for r in all_results)
    
    max_per_category = len(all_results)
    
    print(f"""
+---------------------------------------------------------------------+
|  FINAL EVALUATION SCORE                                             |
+---------------------------------------------------------------------+
|  Total Score:           {total_score:>6} / {max_possible:<6}                              |
|  Percentage:            {percentage:>6.1f}%                                   |
|  Scenarios Passed:      {sum(1 for r in all_results if r['total_score'] >= 60):>6} / {len(all_results):<6}                              |
+---------------------------------------------------------------------+

+---------------------------------------------------------------------+
|  CATEGORY BREAKDOWN                                                 |
+---------------------------------------------------------------------+
|  Scam Detection:        {scam_detection_total:>6} / {max_per_category * 20:<6}  ({scam_detection_total/(max_per_category*20)*100 if max_per_category > 0 else 0:>5.1f}%)          |
|  Intelligence Extract:  {intel_extraction_total:>6} / {max_per_category * 40:<6}  ({intel_extraction_total/(max_per_category*40)*100 if max_per_category > 0 else 0:>5.1f}%)          |
|  Engagement Quality:    {engagement_total:>6} / {max_per_category * 20:<6}  ({engagement_total/(max_per_category*20)*100 if max_per_category > 0 else 0:>5.1f}%)          |
|  Response Structure:    {structure_total:>6} / {max_per_category * 20:<6}  ({structure_total/(max_per_category*20)*100 if max_per_category > 0 else 0:>5.1f}%)          |
+---------------------------------------------------------------------+
""")
    
    # Recommendations
    print("+---------------------------------------------------------------------+")
    print("|  RECOMMENDATIONS FOR IMPROVEMENT                                    |")
    print("+---------------------------------------------------------------------+")
    
    recommendations = []
    
    if engagement_total < max_per_category * 20:
        recommendations.append("  * Add 'engagementMetrics' field to final output with:")
        recommendations.append("    - engagementDurationSeconds")
        recommendations.append("    - totalMessagesExchanged")
    
    if structure_total < max_per_category * 20:
        recommendations.append("  * Ensure all required fields are present:")
        recommendations.append("    - status, scamDetected, extractedIntelligence")
        recommendations.append("    - engagementMetrics (optional, +2.5 pts)")
        recommendations.append("    - agentNotes (optional, +2.5 pts)")
    
    if intel_extraction_total < max_per_category * 40:
        recommendations.append("  * Improve intelligence extraction regex patterns for:")
        recommendations.append("    - Indian phone numbers (+91 format)")
        recommendations.append("    - Bank account numbers (9-18 digits)")
        recommendations.append("    - UPI IDs (name@bank format)")
        recommendations.append("    - URLs/links (http/https)")
    
    if scam_detection_total < max_per_category * 20:
        recommendations.append("  * Ensure scamDetected is always set to true for scam messages")
    
    if not recommendations:
        print("|  [OK] All categories are performing optimally!                     |")
    else:
        for rec in recommendations[:8]:  # Limit to 8 lines
            print(f"|  {rec:<68}|")
    
    print("+---------------------------------------------------------------------+")


def main():
    """Main evaluation runner"""
    print("="*70)
    print("HONEYPOT API - FINAL EVALUATION SIMULATOR")
    print("="*70)
    print(f"API URL: {API_BASE_URL}")
    print(f"API Key: {API_KEY}")
    print(f"Scenarios: {len(TEST_SCENARIOS)}")
    print(f"Turns per scenario: {TURNS_PER_SCENARIO}")
    print("="*70)
    
    # Check API health
    print("\n[CHECK] Verifying API health...")
    if not check_api_health():
        print(f"[ERROR] Cannot connect to API at {API_BASE_URL}")
        print("Please start the honeypot API server first.")
        print("\nTo start the API:")
        print("  1. cd api")
        print("  2. python main.py")
        print("  OR")
        print("  1. Run start_api_only.bat")
        sys.exit(1)
    
    print("[OK] API is running and accessible")
    
    # Run all scenarios
    all_results = []
    
    for scenario in TEST_SCENARIOS:
        result = run_scenario(scenario)
        all_results.append(result)
        print_scenario_result(result)
    
    # Print summary
    print_summary_report(all_results)
    
    # Save detailed results to file
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = f"evaluation_results_{timestamp}.json"
    
    with open(output_file, 'w') as f:
        json.dump(all_results, f, indent=2)
    
    print(f"\n[INFO] Detailed results saved to: {output_file}")
    
    # Return overall score
    total_score = sum(r["total_score"] for r in all_results)
    max_possible = len(all_results) * 100
    return total_score, max_possible


if __name__ == "__main__":
    total, max_score = main()
    print(f"\n{'='*70}")
    print(f"FINAL SCORE: {total}/{max_score} ({total/max_score*100:.1f}%)")
    print(f"{'='*70}")
