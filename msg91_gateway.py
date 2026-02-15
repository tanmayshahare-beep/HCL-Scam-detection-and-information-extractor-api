#!/usr/bin/env python3
"""
MSG91 Gateway Integration for Honeypot API
This script acts as a webhook to receive SMS messages from MSG91 and forward them to the honeypot API
"""

from flask import Flask, request, Response
import requests
import json
import uuid
from datetime import datetime
import logging
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configuration from environment variables
HONEYPOT_API_URL = os.getenv("HONEYPOT_API_URL", "http://localhost:5000/api/honeypot/")
HONEYPOT_API_KEY = os.getenv("HONEYPOT_API_KEY", "test_key_123")
MSG91_AUTH_KEY = os.getenv("MSG91_AUTH_KEY", "")
MSG91_TEMPLATE_ID = os.getenv("MSG91_TEMPLATE_ID", "")
MSG91_SENDER_ID = os.getenv("MSG91_SENDER_ID", "TXTIND")
DEFAULT_RESPONSE_MESSAGE = "Message received and processed by honeypot system"

@app.route('/sms/webhook', methods=['POST'])
def sms_webhook():
    """
    MSG91 webhook to receive incoming SMS messages
    """
    try:
        # Log the raw request for debugging
        logger.info(f"Received webhook request: {request.data.decode('utf-8')}")
        
        # MSG91 sends data in JSON format for incoming SMS
        if request.is_json:
            data = request.get_json()
            
            # Try different possible field names for incoming SMS
            # Common MSG91 incoming SMS fields
            from_number = data.get('mobile', data.get('from', data.get('telNum', data.get('sender', ''))))
            message_body = data.get('message', data.get('text', data.get('msg', '')))
            to_number = data.get('to', data.get('receiver', ''))
            message_id = data.get('messageId', data.get('id', data.get('requestId', '')))
            
            # If this looks like a delivery receipt instead of incoming SMS, handle differently
            if 'eventName' in data and ('DELIVERY' in data.get('eventName', '').upper() or 'STATUS' in data.get('eventName', '').upper()):
                logger.info(f"This appears to be a delivery receipt: {data.get('eventName')}")
                # Delivery receipts don't need processing by honeypot, just acknowledge
                return {"status": "success", "message": "Delivery receipt acknowledged"}
        else:
            # Fallback to form data in case format changes
            from_number = request.form.get('mobile', request.form.get('from', request.form.get('telNum', '')))
            to_number = request.form.get('to', request.form.get('receiver', ''))
            message_body = request.form.get('message', request.form.get('text', request.form.get('msg', '')))
            message_id = request.form.get('messageId', request.form.get('id', request.form.get('requestId', '')))

        # If we don't have a message body, this might not be an incoming SMS
        if not message_body:
            logger.warning(f"No message body found in webhook data: {data}")
            return {"status": "ignored", "message": "Not an incoming SMS message"}

        logger.info(f"Incoming SMS from {from_number} to {to_number}, ID: {message_id}")

        # Create a unique session ID for this conversation
        session_id = f"msg91_{uuid.uuid4().hex[:12]}"

        # Prepare the request to send to the honeypot API
        honeypot_request = {
            "sessionId": session_id,
            "message": {
                "sender": "scammer",  # Treating all incoming SMS as potential scammer messages
                "text": message_body,
                "timestamp": int(datetime.now().timestamp() * 1000)
            },
            "conversationHistory": [],
            "metadata": {
                "channel": "SMS",
                "language": "English",
                "locale": "IN",
                "source_phone": from_number,
                "destination_phone": to_number,
                "message_id": message_id,
                "provider": "MSG91"
            }
        }

        # Send the message to the honeypot API
        headers = {
            'x-api-key': HONEYPOT_API_KEY,
            'Content-Type': 'application/json'
        }

        response = requests.post(
            HONEYPOT_API_URL,
            json=honeypot_request,
            headers=headers,
            timeout=30
        )

        if response.status_code == 200:
            honeypot_response = response.json()
            agent_reply = honeypot_response.get('reply', DEFAULT_RESPONSE_MESSAGE)

            logger.info(f"Honeypot response generated: {agent_reply[:50]}...")

            # Send reply back via MSG91 API
            msg91_response = send_msg91_reply(from_number, agent_reply)
            
            logger.info(f"Reply sent via MSG91: {msg91_response}")
            
            # Return success response to MSG91
            return {"status": "success", "message": "Reply sent"}

        else:
            logger.error(f"Error contacting honeypot API: {response.status_code} - {response.text}")

            # Send default response via MSG91 API
            msg91_response = send_msg91_reply(from_number, DEFAULT_RESPONSE_MESSAGE)
            
            return {"status": "error", "message": "Processed with fallback response"}

    except Exception as e:
        logger.error(f"Error processing SMS webhook: {str(e)}")

        # Try to send a fallback response anyway
        try:
            # Extract from_number from request if possible
            if request.is_json:
                data = request.get_json()
                from_number = data.get('mobile', data.get('from', data.get('telNum', '')))
            else:
                from_number = request.form.get('mobile', request.form.get('from', request.form.get('telNum', '')))

            if from_number:
                msg91_response = send_msg91_reply(from_number, DEFAULT_RESPONSE_MESSAGE)
        except:
            pass  # Ignore errors in fallback
        
        return {"status": "error", "message": str(e)}

def send_msg91_reply(to_number, message):
    """
    Send reply SMS using MSG91 API
    """
    if not MSG91_AUTH_KEY:
        logger.error("MSG91_AUTH_KEY not configured")
        return {"error": "MSG91_AUTH_KEY not configured"}
    
    # Clean the phone number (remove + and leading country code if needed)
    clean_number = to_number.replace("+", "").replace("91", "") if to_number.startswith("+91") or to_number.startswith("91") else to_number
    
    # Use template-based sending for DLT compliance (India)
    if MSG91_TEMPLATE_ID:
        # Template-based message (recommended for India)
        url = "https://api.msg91.com/api/v5/flow/"
        
        payload = {
            "template_id": MSG91_TEMPLATE_ID,
            "short_url": "1",
            "recipients": [
                {
                    "mobile": clean_number,
                    "VAR_MESSAGE": message  # Replace with your template variable name
                }
            ]
        }
    else:
        # Direct text message (may have limitations in India)
        url = "https://api.msg91.com/api/v2/sendsms"
        
        payload = {
            "sender": MSG91_SENDER_ID,
            "route": "4",  # Transactional route
            "country": "91",  # India country code
            "sms": [
                {
                    "message": message,
                    "to": [clean_number]
                }
            ]
        }
    
    headers = {
        "authkey": MSG91_AUTH_KEY,
        "content-type": "application/json"
    }
    
    try:
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        return response.json()
    except Exception as e:
        logger.error(f"Error sending reply via MSG91: {str(e)}")
        return {"error": str(e)}

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return {
        "status": "healthy", 
        "service": "msg91-gateway-integration", 
        "timestamp": datetime.now().isoformat(),
        "config": {
            "honeypot_api_url": HONEYPOT_API_URL,
            "msg91_configured": bool(MSG91_AUTH_KEY)
        }
    }

if __name__ == '__main__':
    print("=" * 70)
    print("HONEYPOT MSG91 GATEWAY INTEGRATION")
    print("=" * 70)
    print("This service receives SMS messages via MSG91 webhook and forwards")
    print("them to the honeypot API for scam detection and response.")
    print("=" * 70)
    print("Configuration:")
    print(f"  - Honeypot API URL: {HONEYPOT_API_URL}")
    print(f"  - MSG91 Auth Key Configured: {'Yes' if MSG91_AUTH_KEY else 'No'}")
    print(f"  - MSG91 Template ID: {MSG91_TEMPLATE_ID or 'Not configured'}")
    print(f"  - Expected webhook endpoint: /sms/webhook")
    print(f"  - Health check: /health")
    print("=" * 70)
    print("To use with MSG91:")
    print("1. Sign up at https://msg91.com/")
    print("2. Purchase a virtual number")
    print("3. Configure incoming SMS webhook to: https://your-domain.com/sms/webhook")
    print("4. Set HTTP method to POST and format to JSON")
    print("5. For India: Register DLT-compliant templates and sender ID")
    print("6. Incoming SMS will be forwarded to honeypot API")
    print("7. Honeypot responses will be sent back as SMS replies via MSG91 API")
    print("=" * 70)
    print("Environment variables needed:")
    print("  - MSG91_AUTH_KEY: Your MSG91 authentication key")
    print("  - MSG91_TEMPLATE_ID: Registered template ID (for India DLT compliance)")
    print("  - MSG91_SENDER_ID: Registered sender ID (default: TXTIND)")
    print("  - HONEYPOT_API_URL: URL of your honeypot API")
    print("  - HONEYPOT_API_KEY: API key for your honeypot")
    print("=" * 70)

    # Run the Flask app
    app.run(host='0.0.0.0', port=5001, debug=False)