# Honeypot API - Complete Multi-Channel Setup

## Summary

Your honeypot API system is now fully configured with multi-channel support:

1. **Honeypot API Server** - Running on http://localhost:5000
2. **MSG91 SMS Gateway** - Listening for incoming SMS at port 5001
3. **Email Responder** - Monitoring tamarvel647@gmail.com for scam emails

## Current Configuration

### Honeypot API
- **URL**: http://localhost:5000
- **Endpoint**: /api/honeypot/
- **API Key**: test_key_123
- **Status**: Running and healthy

### MSG91 Gateway
- **URL**: http://localhost:5001
- **Webhook Endpoint**: /sms/webhook
- **Auth Key**: 494463ARjtsJQUqUQ69921756P1
- **Connected to**: Public ngrok URL (https://edmond-toadless-agelessly.ngrok-free.dev)

### Email Responder
- **Email**: tamarvel647@gmail.com
- **App Password**: axmg zjcz yqdc fcyn
- **Processing**: Enabled and tested
- **Connected to**: Local honeypot API

## How to Start Each Component

### 1. Start Honeypot API (if not already running)
```bash
cd api
python main.py
```

### 2. Start MSG91 Gateway
```bash
python msg91_gateway.py
```

### 3. Start Email Responder
```bash
python email_responder.py
```

Or use the batch files:
- `start_api_only.bat` - Starts just the API
- `start_api_with_ngrok.bat` - Starts API with public ngrok URL
- `start_msg91_gateway.bat` - Starts MSG91 gateway
- `start_email_responder.bat` - Starts email responder

## Testing Results

✅ **Honeypot API**: Successfully tested with local connection
✅ **Email Processing**: Successfully tested with sample email
✅ **Scam Detection**: Working (detected scam with 0.6 confidence)
✅ **Response Generation**: Working (generated human-like response)
✅ **Data Extraction**: Working (extracted URLs from email content)
✅ **MongoDB Integration**: Confirmed working with scammer tracking

## Security Notes

- All credentials are stored in the .env file
- The system extracts and stores scam intelligence in MongoDB
- Scammer profiles are created and maintained across channels
- All communication is logged for monitoring purposes

## Next Steps

1. Ensure your ngrok tunnel is active for SMS functionality
2. Monitor the tamarvel647@gmail.com inbox for incoming scam emails
3. Check the MongoDB database for collected intelligence
4. Monitor logs in each component for operational status