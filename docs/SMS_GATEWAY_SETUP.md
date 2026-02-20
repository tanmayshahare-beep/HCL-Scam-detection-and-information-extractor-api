# SMS Gateway Integration for Honeypot API

This document explains how to connect your honeypot API to a phone number so it can respond to incoming SMS messages.

## Overview

The SMS gateway integration works by:
1. Receiving SMS messages through a cloud communications platform (like Twilio)
2. Forwarding the messages to your honeypot API for processing
3. Sending the honeypot's response back as an SMS reply

## Setup Options

### Option 1: International Services (Twilio - Recommended for global use)

Twilio is a popular cloud communications platform that provides phone numbers and SMS capabilities.

#### Steps:

1. **Sign up for Twilio**
   - Go to https://www.twilio.com/
   - Create an account
   - Verify your email and phone number

2. **Purchase a phone number**
   - Go to the Twilio Console
   - Navigate to Phone Numbers > Buy a Number
   - Select a number in your desired country
   - Note down your Account SID and Auth Token

3. **Configure the webhook**
   - Go to your phone number settings in Twilio Console
   - Under "Messaging", set the "A Message Comes In" webhook to:
     ```
     https://your-domain.com/sms/webhook
     ```
   - Replace `your-domain.com` with your actual domain where the SMS gateway is hosted

4. **Deploy the SMS gateway**
   - Host the `sms_gateway.py` script on a server with HTTPS
   - Ensure it's accessible at the webhook URL you configured

5. **Test the setup**
   - Send an SMS to your Twilio number
   - The message should be forwarded to your honeypot API
   - You should receive a response from the honeypot

### Option 2: Indian Telecom Provider Integration (For your Airtel number +91 9042853332)

For connecting your existing Airtel number (+91 9042853332) to the honeypot API, you have several options:

#### A. Enterprise SMS Solutions (Recommended for production)

Many Indian enterprise SMS providers offer APIs that can forward incoming messages to your webhook:

1. **MSG91** (popular in India)
   - Sign up at https://msg91.com/
   - Register your number for inbound SMS
   - Configure webhook URL to your SMS gateway
   - Note: May require business registration

2. **IndiaSMS**
   - Contact for enterprise solutions
   - API integration for receiving SMS
   - Webhook configuration

3. **Other Indian providers**: Way2SMS, TextLocal, etc.

#### B. SMPP Connection (Advanced)

For direct carrier integration:
- Contact Airtel Business Solutions for SMPP (Short Message Peer-to-Peer) connection
- This requires enterprise account and technical setup
- Provides direct access to SMS traffic on your number

#### C. Third-party SMS Gateway Services in India

1. **Setup process**:
   - Register with an Indian SMS gateway provider
   - Port your existing number or use theirs for forwarding
   - Configure webhook to point to your SMS gateway
   - Messages to your number get forwarded to your honeypot API

2. **Popular providers**:
   - MSG91
   - TextLocal
   - Way2SMS (business solutions)
   - Plivo (Indian presence)

#### D. Local Hardware Solution (Alternative)

If you want to use your actual phone number directly:

1. **USB Dongle Method**:
   - Get a USB 3G/LTE dongle compatible with Airtel
   - Insert your Airtel SIM card
   - Use software like Kannel SMS gateway
   - Configure to forward messages to your honeypot API

2. **Android App Method**:
   - Develop an Android app that listens for SMS
   - Forward messages to your honeypot API
   - Requires your phone to stay online

### Option 3: AWS SNS (Alternative)

Amazon SNS can also be used for SMS handling:

1. Sign up for AWS and navigate to SNS
2. Request origination numbers for your region
3. Set up HTTP(S) endpoints to receive SMS messages
4. Configure the endpoint to forward messages to your honeypot API

### Option 4: Custom Integration for Your Airtel Number

For your specific number (+91 9042853332) with Airtel:

1. **Contact Airtel Enterprise Solutions**:
   - Reach out to Airtel's enterprise/B2B division
   - Request SMS API access for your number
   - They can provide webhook capabilities

2. **Required information**:
   - Business registration details
   - Use case for receiving SMS
   - Technical specifications for webhook
   - Your public server URL for the SMS gateway

3. **Setup process**:
   - Airtel configures their SMS center to forward messages to your webhook
   - Your SMS gateway receives the message
   - Forwards to honeypot API
   - Sends response back via Airtel's SMS gateway

4. **Cost considerations**:
   - Setup fees may apply
   - Per-SMS charges
   - API access fees

## Configuration

The `sms_gateway.py` script has the following configuration:

```python
HONEYPOT_API_URL = "http://localhost:5000/api/honeypot/"  # Your honeypot API URL
HONEYPOT_API_KEY = "test_key_123"  # Your honeypot API key
TWILIO_RESPONSE_MESSAGE = "Message received and processed by honeypot system"
```

Update these values according to your setup.

## Security Considerations

1. **HTTPS**: Always use HTTPS for webhook URLs to encrypt data transmission
2. **Authentication**: The gateway validates the honeypot API key
3. **Rate Limiting**: Consider implementing rate limiting to prevent abuse
4. **Logging**: Monitor incoming messages for security purposes

## Testing

To test the integration:

1. Start the SMS gateway:
   ```bash
   python sms_gateway.py
   ```

2. Configure your SMS service (Twilio, etc.) to send messages to the gateway

3. Send a test SMS to your number

4. Verify that:
   - The message is received by the gateway
   - The honeypot API processes the message
   - A response is sent back as an SMS

## Troubleshooting

- **Webhook not receiving messages**: Check that your server is accessible and SSL certificate is valid
- **Honeypot API not responding**: Verify the API URL and key are correct
- **Slow responses**: Check network connectivity and API performance
- **Invalid responses**: Verify the TwiML format is correct

## Scaling

For production use:
- Deploy behind a load balancer
- Use a reverse proxy (nginx) for HTTPS termination
- Implement proper logging and monitoring
- Add caching for frequently accessed data
- Consider using a message queue for high-volume scenarios

## Example Flow

1. User sends SMS: "Your bank account will be blocked. Verify immediately."
2. Twilio receives the message and sends webhook to your gateway
3. Gateway forwards to honeypot API with proper format
4. Honeypot detects scam, extracts information, generates response
5. Gateway sends honeypot response back to user as SMS
6. All extracted scam data is stored in your database