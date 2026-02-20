# MSG91 Integration for Honeypot API

This document explains how to connect your honeypot API to MSG91 for receiving and responding to SMS messages.

## Overview

MSG91 integration works by:
1. Receiving SMS messages through MSG91's webhook system
2. Forwarding the messages to your honeypot API for processing
3. Sending the honeypot's response back as an SMS reply

## Setup Steps

### Step 1: Sign Up and Configure MSG91 Account

1. **Sign up for MSG91**
   - Go to https://msg91.com/
   - Create an account and verify your email/phone number

2. **Purchase a virtual number**
   - Navigate to "My Numbers" section
   - Purchase a virtual number in your desired country
   - Note down your Authentication Key (found in "API & Docs" section)

3. **Set up incoming SMS webhook**
   - Go to "Incoming SMS" or "Webhooks" section in your dashboard
   - Configure the webhook URL to point to your SMS gateway:
     ```
     https://your-domain.com/sms/webhook
     ```
   - Set the HTTP method to `POST`
   - Choose the data format as `JSON`

### Step 2: Configure Your Domain and Hosting

1. **Deploy the SMS gateway**
   - Host the `sms_gateway.py` script on a server with HTTPS
   - Ensure it's accessible at the webhook URL you configured
   - Use a service like ngrok for testing: `ngrok http 5001`

2. **Update the SMS gateway configuration**
   Modify the `sms_gateway.py` file with your honeypot API details:
   ```python
   HONEYPOT_API_URL = "https://your-honeypot-api.com/api/honeypot/"  # Your honeypot API URL
   HONEYPOT_API_KEY = "your_api_key_here"  # Your honeypot API key
   ```

### Step 3: Configure DLT Templates (For India)

If you're operating in India, you need to register DLT-compliant templates:

1. **Register a sender ID**
   - Go to "Sender ID" section in your MSG91 dashboard
   - Register and verify your sender ID

2. **Create reply templates**
   - Navigate to "Templates" section
   - Create templates for your honeypot responses
   - Register these templates with the DLT platform
   - Note down the template IDs for later use

### Step 4: Update the SMS Gateway for MSG91 Format

MSG91 sends webhook data in a specific format. You may need to update the `sms_gateway.py` to properly parse MSG91's webhook format:

```python
@app.route('/sms/webhook', methods=['POST'])
def sms_webhook():
    """
    MSG91 webhook to receive incoming SMS messages
    """
    try:
        # MSG91 sends data in JSON format
        if request.is_json:
            data = request.get_json()
            from_number = data.get('mobile', '')
            message_body = data.get('message', '')
            to_number = data.get('sender', '')  # This might be the receiving number
        else:
            # Fallback to form data in case format changes
            from_number = request.form.get('mobile', request.form.get('from', ''))
            to_number = request.form.get('sender', request.form.get('to', ''))
            message_body = request.form.get('message', request.form.get('Body', ''))

        # Rest of the processing remains the same...
        logger.info(f"Incoming SMS from {from_number} to {to_number}")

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
                "destination_phone": to_number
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

            # Send reply back via MSG91 API
            msg91_response = send_msg91_reply(from_number, agent_reply)
            
            # Return success response to MSG91
            return {"status": "success", "message": "Reply sent"}

        else:
            logger.error(f"Error contacting honeypot API: {response.status_code} - {response.text}")
            return {"status": "error", "message": "Failed to process message"}

    except Exception as e:
        logger.error(f"Error processing SMS webhook: {str(e)}")
        return {"status": "error", "message": str(e)}

def send_msg91_reply(to_number, message):
    """
    Send reply SMS using MSG91 API
    """
    # You'll need your MSG91 authentication key
    auth_key = os.getenv('MSG91_AUTH_KEY', 'your_auth_key_here')
    
    # For Indian numbers, you might need to use a template
    url = "https://api.msg91.com/api/v5/flow/"
    
    # If using a template (recommended for India):
    payload = {
        "template_id": "your_template_id_here",  # Your registered template ID
        "short_url": "1",  # Enable short URL if needed
        "recipients": [
            {
                "mobile": to_number.replace("+", ""),
                "VAR_NAME": message  # Replace with your template variable
            }
        ]
    }
    
    # Alternative: Direct text message (may have limitations in India)
    # payload = {
    #     "sender": "TXTIND",  # Your registered sender ID
    #     "route": "4",  # Transactional route
    #     "country": "91",  # India country code
    #     "sms": [
    #         {
    #             "message": message,
    #             "to": [to_number.replace("+", "").replace("91", "")]
    #         }
    #     ]
    # }
    
    headers = {
        "authkey": auth_key,
        "content-type": "application/json"
    }
    
    response = requests.post(url, json=payload, headers=headers)
    return response.json()
```

### Step 5: Environment Variables

Create a `.env` file in your project root with MSG91 credentials:

```
MSG91_AUTH_KEY=your_actual_auth_key_here
MSG91_TEMPLATE_ID=your_registered_template_id
HONEYPOT_API_URL=http://localhost:5000/api/honeypot/
HONEYPOT_API_KEY=test_key_123
```

### Step 6: Testing Your Setup

1. **Start the SMS gateway**:
   ```bash
   python sms_gateway.py
   ```

2. **Use ngrok to expose your local server** (for testing):
   ```bash
   ngrok http 5001
   ```

3. **Update your MSG91 webhook URL** with the ngrok URL:
   ```
   https://your-ngrok-url.ngrok.io/sms/webhook
   ```

4. **Send a test SMS** to your MSG91 number
   - The message should be forwarded to your honeypot API
   - You should receive a response from the honeypot system

## Important Notes for India (DLT Compliance)

1. **Template Registration**: All outgoing SMS must use pre-registered templates
2. **Sender ID**: Must be registered and approved by telecom authorities
3. **Route Selection**: Use transactional route for verification/OTP messages
4. **Content Restrictions**: Follow TRAI guidelines for SMS content

## Troubleshooting

- **Webhook not receiving messages**: Check that your server is accessible and SSL certificate is valid
- **MSG91 API errors**: Verify your authentication key and template IDs are correct
- **Honeypot API not responding**: Verify the API URL and key are correct
- **Slow responses**: Check network connectivity and API performance
- **DLT compliance issues**: Ensure all templates are properly registered with correct variables

## Security Considerations

1. **HTTPS**: Always use HTTPS for webhook URLs to encrypt data transmission
2. **Authentication**: The gateway validates the honeypot API key
3. **Rate Limiting**: Consider implementing rate limiting to prevent abuse
4. **Logging**: Monitor incoming messages for security purposes

## Example Flow

1. User sends SMS: "Your bank account will be blocked. Verify immediately."
2. MSG91 receives the message and sends webhook to your gateway
3. Gateway forwards to honeypot API with proper format
4. Honeypot detects scam, extracts information, generates response
5. Gateway sends honeypot response back to user via MSG91 API
6. All extracted scam data is stored in your database