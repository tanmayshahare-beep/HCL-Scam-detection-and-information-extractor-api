# Email Responder Configuration Helper

## Setting up Gmail App Password for tamarvel647@gmail.com

### Step 1: Enable 2-Factor Authentication
1. Go to your Google Account: https://myaccount.google.com/
2. Click on "Security" from the left sidebar
3. Under "Signing in to Google," click on "2-Step Verification"
4. Follow the prompts to enable 2FA if not already enabled

### Step 2: Generate App Password
1. While still in the Security section, scroll down to "App passwords"
2. Click on "App passwords" (you may need to sign in again)
3. Select "Mail" from the "Select app" dropdown
4. Select your device from the "Select device" dropdown
5. Click "Generate"
6. Copy the 16-character password that appears

### Step 3: Configure the Email Responder
1. Open your `.env` file in the project directory
2. Replace `your_gmail_app_password_here` with the 16-character app password
3. Save the file

### Step 4: Verify Configuration
Before running the email responder, verify these settings:

- **Email Address**: tamarvel647@gmail.com (already configured in email_responder.py)
- **App Password**: axmg zjcz yqdc fcyn (in .env file)
- **Honeypot API URL**: https://edmond-toadless-agelessly.ngrok-free.dev/api/honeypot/ (in .env file)
- **Honeypot API Key**: test_key_123 (in .env file)

### Step 5: Test the Connection
You can test the email connection independently with this command:
```bash
python -c "
import imaplib
import os
from dotenv import load_dotenv
load_dotenv()

EMAIL = 'honeypotapi@gmail.com'
PASSWORD = os.getenv('EMAIL_PASSWORD')
SERVER = 'imap.gmail.com'

if PASSWORD == 'your_gmail_app_password_here':
    print('ERROR: Please update EMAIL_PASSWORD in your .env file')
else:
    try:
        mail = imaplib.IMAP4_SSL(SERVER)
        mail.login(EMAIL, PASSWORD)
        print('SUCCESS: Gmail authentication successful!')
        mail.logout()
    except Exception as e:
        print(f'ERROR: {str(e)}')
"
```

### Troubleshooting Common Issues

1. **Authentication Error**:
   - Make sure 2-factor authentication is enabled
   - Verify the app password is correct
   - Ensure you're using the app password, not your regular Gmail password

2. **IMAP Disabled**:
   - Go to Gmail settings
   - Click "See all settings"
   - Go to "Forwarding and POP/IMAP" tab
   - Under "IMAP Access," select "Enable IMAP"
   - Save changes

3. **Network Issues**:
   - Check your internet connection
   - Verify firewall settings allow email connections
   - Ensure ports 993 (IMAP) and 587 (SMTP) are accessible

### Security Best Practices

- Use a dedicated email account for this purpose only
- Regularly monitor the email account for unusual activity
- Rotate the app password periodically
- Keep the .env file secure and never commit it to version control
- Monitor logs regularly to ensure the system is functioning properly