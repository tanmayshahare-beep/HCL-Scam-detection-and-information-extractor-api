#!/usr/bin/env python3
"""
SMS Gateway Integration for Honeypot API
This script acts as a webhook to receive SMS messages from Twilio and forward them to the honeypot API
"""

from flask import Flask, request, Response
import requests
import json
import uuid
from datetime import datetime
import logging

app = Flask(__name__)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configuration
HONEYPOT_API_URL = "http://localhost:5000/api/honeypot/"
HONEYPOT_API_KEY = "test_key_123"  # Your honeypot API key
TWILIO_RESPONSE_MESSAGE = "Message received and processed by honeypot system"

@app.route('/sms/webhook', methods=['POST'])
def sms_webhook():
    """
    Twilio webhook to receive incoming SMS messages
    """
    try:
        # Extract SMS data from Twilio webhook
        from_number = request.form.get('From', '')
        to_number = request.form.get('To', '')
        message_body = request.form.get('Body', '')
        message_sid = request.form.get('MessageSid', '')
        
        logger.info(f"Incoming SMS from {from_number} to {to_number}, SID: {message_sid}")
        
        # Create a unique session ID for this conversation
        session_id = f"sms_{uuid.uuid4().hex[:12]}"
        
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
                "message_sid": message_sid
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
            agent_reply = honeypot_response.get('reply', TWILIO_RESPONSE_MESSAGE)
            
            logger.info(f"Honeypot response generated: {agent_reply[:50]}...")
            
            # Prepare TwiML response
            twiml_response = f'''<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Message>{agent_reply}</Message>
</Response>'''
            
            # Return the TwiML response to Twilio
            resp = Response(twiml_response, mimetype='text/xml')
            return resp
        else:
            logger.error(f"Error contacting honeypot API: {response.status_code} - {response.text}")
            
            # Return a fallback TwiML response
            twiml_response = f'''<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Message>{TWILIO_RESPONSE_MESSAGE}</Message>
</Response>'''
            
            resp = Response(twiml_response, mimetype='text/xml')
            return resp
            
    except Exception as e:
        logger.error(f"Error processing SMS webhook: {str(e)}")
        
        # Return a fallback TwiML response
        twiml_response = f'''<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Message>{TWILIO_RESPONSE_MESSAGE}</Message>
</Response>'''
        
        resp = Response(twiml_response, mimetype='text/xml')
        return resp

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return {"status": "healthy", "service": "sms-gateway-integration", "timestamp": datetime.now().isoformat()}

if __name__ == '__main__':
    print("=" * 60)
    print("HONEYPOT SMS GATEWAY INTEGRATION")
    print("=" * 60)
    print("This service receives SMS messages via webhook and forwards")
    print("them to the honeypot API for scam detection and response.")
    print("=" * 60)
    print("Configuration:")
    print(f"  - Honeypot API URL: {HONEYPOT_API_URL}")
    print(f"  - Expected webhook endpoint: /sms/webhook")
    print(f"  - Health check: /health")
    print("=" * 60)
    print("To use with Twilio:")
    print("1. Purchase a Twilio phone number")
    print("2. Configure the webhook URL to: https://your-domain.com/sms/webhook")
    print("3. Incoming SMS will be forwarded to honeypot API")
    print("4. Honeypot responses will be sent back as SMS replies")
    print("=" * 60)
    
    # Run the Flask app
    app.run(host='0.0.0.0', port=5001, debug=False)