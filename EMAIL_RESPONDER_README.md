# Email Responder for Honeypot API

This system monitors the `tamarvel647@gmail.com` email account, processes incoming emails through the honeypot API for scam detection, and sends back intelligent responses to the original senders.

## Features

- **Email Monitoring**: Continuously checks for new emails in the inbox
- **Scam Detection**: Routes email content through the honeypot API for scam analysis
- **Intelligent Responses**: Generates human-like responses based on detected scam types
- **Data Extraction**: Captures and stores scam intelligence (email addresses, links, etc.)
- **Automated Replies**: Sends contextual responses back to email senders
- **Logging**: Comprehensive logging for monitoring and debugging

## Setup Requirements

### 1. Gmail App Password
You need to set up an app password for the `honeypotapi@gmail.com` account:

1. Go to your Google Account settings
2. Navigate to Security > 2-Step Verification
3. Scroll down to "App passwords"
4. Select "Mail" and your device
5. Copy the generated 16-character password

### 2. Environment Configuration
Add your app password to the `.env` file:
```
EMAIL_PASSWORD=your_16_character_app_password
```

## How It Works

1. **Email Reception**: The system checks the inbox every minute for new emails that arrived after the system was started
2. **Content Extraction**: Extracts subject, sender, and body from each email
3. **Honeypot Processing**: Forwards email content to the honeypot API for analysis
4. **Response Generation**: Receives scam detection results and generates appropriate responses
5. **Reply Sending**: Sends the generated response back to the original sender
6. **Data Storage**: All extracted intelligence is stored in the honeypot database

## Configuration

The system uses the following configuration from your `.env` file:
- `HONEYPOT_API_URL`: Your public honeypot API endpoint
- `HONEYPOT_API_KEY`: API key for authentication
- `EMAIL_PASSWORD`: Gmail app password for authentication

## Running the System

### Manual Start
```bash
python email_responder.py
```

### Using Batch File
```bash
start_email_responder.bat
```

## Security Considerations

- Use a dedicated email account for this purpose
- Never commit app passwords to version control
- Monitor the email account regularly
- Review logs for any unusual activity

## Troubleshooting

- **Authentication Errors**: Verify your app password is correct
- **Connection Issues**: Check internet connectivity and firewall settings
- **API Errors**: Verify honeypot API endpoint and key are correct
- **Email Parsing Issues**: The system handles various email formats but complex HTML emails may not parse perfectly

## Integration with Existing Systems

The email responder integrates seamlessly with:
- **MSG91 SMS Gateway**: Both systems feed into the same honeypot API
- **MongoDB Database**: All email-derived intelligence is stored alongside SMS data
- **Scammer Tracking**: Email conversations are linked to scammer profiles
- **Intelligence Graph**: Email data contributes to pattern recognition

## Data Collection

The system captures and stores:
- Email addresses of potential scammers
- Suspicious links and domains
- Potential UPI IDs mentioned in emails
- Phone numbers and bank account details
- PAN and Aadhaar numbers if present
- Behavioral patterns and scam techniques