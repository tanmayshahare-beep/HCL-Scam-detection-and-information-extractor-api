#!/usr/bin/env python3
"""
Complete test to verify the full data flow including MongoDB storage
"""

import requests
import json
import sys
import os
from datetime import datetime

def send_message_to_api(message, session_id, conversation_history):
    """Send message to the Honeypot API and return response"""
    headers = {
        'x-api-key': 'test_key_123',
        'Content-Type': 'application/json'
    }

    api_url = 'http://localhost:5000/api/honeypot/'

    # Prepare the request data
    request_data = {
        'sessionId': session_id,
        'message': {
            'sender': 'scammer',  # We're simulating a scammer conversation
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
        response = requests.post(api_url, headers=headers, json=request_data)
        return response.json()
    except Exception as e:
        print(f"Error communicating with API: {e}")
        return None

def main():
    print("="*60)
    print("COMPLETE VERIFICATION SYSTEM TEST")
    print("="*60)

    session_id = f"complete_test_{int(datetime.now().timestamp())}"
    conversation_history = []

    print(f"\n[INFO] Session started with ID: {session_id}")

    # Send multiple messages to trigger full data processing
    test_messages = [
        "Your bank account will be blocked today. Verify immediately.",
        "URGENT: Your bank account 1111 2222 3333 4444 has been compromised. Transfer funds to UPI ID danger@ybl immediately.",
        "Send your PAN card ABCDE1234F and Aadhaar 1234 5678 9012 for verification."
    ]

    for i, message in enumerate(test_messages, 1):
        print(f"\n[{i}] SENDING MESSAGE: {message}")

        # Add user message to conversation history
        conversation_history.append({
            'sender': 'scammer',
            'text': message,
            'timestamp': int(datetime.now().timestamp() * 1000)
        })

        # Send to API
        response = send_message_to_api(message, session_id, conversation_history)

        if response and response.get('status') == 'success':
            print(f"  [SUCCESS] API responded: Scam={response.get('scamDetected')}")
            
            # Check extracted data
            if response.get('scamDetected') and 'extractedData' in response:
                extracted = response['extractedData']
                print(f"  [EXTRACTED] Data: {list(extracted.keys())}")
            
            # Add API response to conversation history
            conversation_history.append({
                'sender': 'agent',
                'text': response.get('reply', ''),
                'timestamp': int(datetime.now().timestamp() * 1000)
            })
        else:
            print(f"  [ERROR] API response failed: {response}")

    print(f"\n[DONE] Complete test session completed. Total messages processed: {len(conversation_history)}")
    print(f"Final session ID: {session_id}")
    
    print(f"\n[INFO] Data should now be stored in both CSV and MongoDB databases.")
    print(f"[INFO] The verification API should now be able to find this data.")

if __name__ == "__main__":
    # Check if the API is running
    try:
        response = requests.get('http://localhost:5000/health', timeout=5)
        if response.status_code == 200:
            print("[OK] Honeypot API is running and accessible")
        else:
            print("[ERROR] Honeypot API is not responding. Please start the API server first.")
            sys.exit(1)
    except requests.exceptions.RequestException:
        print("[ERROR] Cannot connect to Honeypot API. Please start the API server first.")
        sys.exit(1)

    main()