# MSG91 and Honeypot API Configuration

## Your Current Setup
- **Public Honeypot API URL**: https://edmond-toadless-agelessly.ngrok-free.dev/api/honeypot/
- **Public Health Check**: https://edmond-toadless-agelessly.ngrok-free.dev/health
- **Default API Key**: test_key_123

## Required Configuration Values

### MSG91 Credentials (You need to provide these)
MSG91_AUTH_KEY=494463ARjtsJQUqUQ69921756P1  # Your provided auth key
MSG91_TEMPLATE_ID=  # Add your template ID if you have one for India DLT compliance
MSG91_SENDER_ID=TXTIND  # Default sender ID, change if you have a custom one

### Honeypot API Configuration
HONEYPOT_API_URL=https://edmond-toadless-agelessly.ngrok-free.dev/api/honeypot/
HONEYPOT_API_KEY=test_key_123

## Webhook Configuration for MSG91 Dashboard

### For Incoming SMS
- **Webhook URL**: https://edmond-toadless-agelessly.ngrok-free.dev/sms/webhook
- **HTTP Method**: POST
- **Data Format**: JSON

### Important Note About Payload Formats
The payload you shared:
```
{
  "pluginsource": "{{pluginsource}}",
  "requestedAt": "{{requestedAt}}",
  "status": "{{status}}",
  ...
}
```
This is a **delivery receipt** payload (for SMS status updates), NOT an incoming SMS payload. 

For **incoming SMS** to your number, MSG91 typically sends a payload like:
```
{
  "mobile": "9876543210",
  "message": "Your message content",
  "sender": "YourSenderID"
}
```

Our gateway is designed to handle both types:
- Incoming SMS messages will be processed by the honeypot
- Delivery receipts will be acknowledged but not processed by the honeypot

## Setup Instructions

1. Replace the placeholder values in this file with your actual credentials
2. Save this file as `.env` in your project root directory
3. Start your MSG91 gateway using: `python msg91_gateway.py`
4. Configure the webhook URL in your MSG91 dashboard to point to the URL above

## Testing
After setup, you can test by:
1. Sending an SMS to your MSG91 number
2. Checking the logs in your gateway console
3. Verifying that the response comes back properly

## Notes for India (DLT Compliance)
- All reply SMS must use pre-registered templates
- Template variables in MSG91 are typically formatted as {{var_name}} in the template
- Make sure your template ID corresponds to a DLT-approved template