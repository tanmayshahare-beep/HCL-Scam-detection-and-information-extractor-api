#!/usr/bin/env python3
"""
Email Responder for Honeypot API
This script monitors an email inbox and forwards email content to the honeypot API,
then sends back the generated response to the original sender.
"""

import imaplib
import smtplib
import email
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.header import decode_header
import email.utils
import requests
import json
import uuid
from datetime import datetime
import logging
import time
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Configuration - Use local API by default since it's what's currently running
HONEYPOT_API_URL = os.getenv("HONEYPOT_API_URL", "http://localhost:5000/api/honeypot/")
HONEYPOT_API_KEY = os.getenv("HONEYPOT_API_KEY", "test_key_123")

# Email configuration
EMAIL_ADDRESS = "tamarvel647@gmail.com"
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD", "")  # Use app password for Gmail
IMAP_SERVER = "imap.gmail.com"
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587

def decode_mime_words(s):
    """Decode MIME encoded words in headers"""
    decoded_fragments = decode_header(s)
    fragments = []
    for fragment, encoding in decoded_fragments:
        if isinstance(fragment, bytes):
            if encoding:
                fragment = fragment.decode(encoding)
            else:
                fragment = fragment.decode('utf-8', errors='ignore')
        fragments.append(fragment)
    return ''.join(fragments)

def get_email_body(msg):
    """Extract the body of the email message"""
    body = ""
    if msg.is_multipart():
        for part in msg.walk():
            content_type = part.get_content_type()
            content_disposition = str(part.get("Content-Disposition"))
            
            if content_type == "text/plain" and "attachment" not in content_disposition:
                charset = part.get_content_charset()
                try:
                    body = part.get_payload(decode=True).decode(charset or 'utf-8')
                    break
                except:
                    continue
    else:
        charset = msg.get_content_charset()
        try:
            body = msg.get_payload(decode=True).decode(charset or 'utf-8')
        except:
            body = str(msg.get_payload())
    
    return body

def send_honeypot_request(email_subject, email_body, sender_email, session_id):
    """Send email content to honeypot API and get response"""
    try:
        honeypot_request = {
            "sessionId": session_id,
            "message": {
                "sender": "scammer",
                "text": f"Subject: {email_subject}\n\n{email_body}",
                "timestamp": int(datetime.now().timestamp() * 1000)
            },
            "conversationHistory": [],
            "metadata": {
                "channel": "EMAIL",
                "language": "English",
                "locale": "IN",
                "source_email": sender_email,
                "email_subject": email_subject
            }
        }

        headers = {
            'x-api-key': HONEYPOT_API_KEY,
            'Content-Type': 'application/json'
        }

        logger.info(f"Sending request to honeypot API: {HONEYPOT_API_URL}")
        logger.info(f"Request payload: {json.dumps(honeypot_request, indent=2)[:500]}...")  # Log first 500 chars
        
        response = requests.post(
            HONEYPOT_API_URL,
            json=honeypot_request,
            headers=headers,
            timeout=30
        )

        logger.info(f"API Response Status: {response.status_code}")
        if response.status_code != 200:
            logger.error(f"Error contacting honeypot API: {response.status_code} - {response.text}")
            return "Thank you for your email. We have received your message.", False
            
        try:
            honeypot_response = response.json()
            agent_reply = honeypot_response.get('reply', "Thank you for your email. We have received your message.")
            scam_detected = honeypot_response.get('scamDetected', False)

            logger.info(f"Honeypot processed email from {sender_email}. Scam detected: {scam_detected}")
            logger.info(f"Generated reply: {agent_reply}")
            return agent_reply, scam_detected
        except Exception as json_error:
            logger.error(f"Error parsing JSON response: {json_error}")
            logger.error(f"Raw response: {response.text}")
            return "Thank you for your email. We have received your message.", False

    except Exception as e:
        logger.error(f"Error sending request to honeypot API: {str(e)}")
        return "Thank you for your email. We have received your message.", False

def send_email_response(to_email, subject, body, original_subject=None):
    """Send response email back to the original sender"""
    try:
        # Create message
        msg = MIMEMultipart()
        msg['From'] = EMAIL_ADDRESS
        msg['To'] = to_email
        if original_subject:
            msg['Subject'] = f"Re: {original_subject}" if not original_subject.startswith("Re:") else original_subject
        else:
            msg['Subject'] = "Re: Your message"

        # Add body to email
        msg.attach(MIMEText(body, 'plain'))

        # Create SMTP session
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()  # Enable encryption
        server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)

        # Send email
        text = msg.as_string()
        server.sendmail(EMAIL_ADDRESS, to_email, text)
        server.quit()

        logger.info(f"Response email sent to {to_email}")
        return True

    except Exception as e:
        logger.error(f"Error sending response email: {str(e)}")
        return False

# Global variable to store the start time of the monitoring system
SYSTEM_START_TIME = None

def get_timezone_aware_now():
    """Get current time as timezone-aware datetime"""
    import datetime as dt
    import pytz
    return dt.datetime.now(pytz.UTC)

def check_and_process_emails():
    """Check for new emails received after the system started and process them through the honeypot API"""
    global SYSTEM_START_TIME
    
    try:
        # Connect to IMAP server
        mail = imaplib.IMAP4_SSL(IMAP_SERVER)
        mail.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        
        # Select mailbox
        mail.select('inbox')
        
        # On first run, set the start time to now and don't process any existing emails
        if SYSTEM_START_TIME is None:
            SYSTEM_START_TIME = get_timezone_aware_now()
            logger.info(f"Email monitoring started at {SYSTEM_START_TIME}. Will only process emails received after this time.")
            # Don't process any existing emails - just mark the start time
            mail.logout()
            return
        
        # Search for ALL emails received since system started (regardless of read status)
        # Format the date for IMAP search (DD-Mon-YYYY format)
        start_date = SYSTEM_START_TIME.strftime("%d-%b-%Y")
        
        # Search for emails received since system started (both read and unread)
        status, messages = mail.search(None, f'SINCE {start_date}')
        
        email_ids = messages[0].split()
        
        logger.info(f"Found {len(email_ids)} emails received since system start")
        
        for email_id in email_ids:
            # Fetch the email
            status, msg_data = mail.fetch(email_id, '(RFC822)')
            
            for response_part in msg_data:
                if isinstance(response_part, tuple):
                    msg = email.message_from_bytes(response_part[1])
                    
                    # Get email date to confirm it's after system start (more precise check)
                    email_date_str = msg.get('Date')
                    if email_date_str:
                        # Parse the email date
                        parsed_date = email.utils.parsedate_to_datetime(email_date_str)
                        
                        # Ensure both dates are timezone-aware for comparison
                        if parsed_date.tzinfo is None:
                            # If parsed date is naive, assume it's in UTC
                            import pytz
                            parsed_date = parsed_date.replace(tzinfo=pytz.UTC)
                        
                        if parsed_date < SYSTEM_START_TIME:
                            logger.info(f"Skipping email - received before system start time")
                            continue
                    else:
                        # If no date header, skip the email
                        logger.info(f"Skipping email - no date header found")
                        continue
                    
                    # Decode subject
                    subject = decode_mime_words(msg['Subject']) if msg['Subject'] else "No Subject"
                    
                    # Get sender
                    sender = decode_mime_words(msg['From'])
                    # Extract email from sender string
                    sender_email = sender.split('<')[-1].split('>')[0] if '<' in sender else sender
                    
                    # Get email body
                    body = get_email_body(msg)
                    
                    logger.info(f"Processing email from {sender_email} with subject: {subject}")
                    
                    # Create unique session ID for this email conversation
                    session_id = f"email_{uuid.uuid4().hex[:12]}"
                    
                    # Send to honeypot API
                    response_text, scam_detected = send_honeypot_request(subject, body, sender_email, session_id)
                    
                    # Send response back to sender
                    send_email_response(sender_email, subject, response_text, subject)
                    
                    # Mark as read to avoid reprocessing
                    mail.store(email_id, '+FLAGS', '\\Seen')
                    
                    logger.info(f"Processed email from {sender_email} - Scam detected: {scam_detected}")
        
        # Logout
        mail.logout()
        
    except Exception as e:
        logger.error(f"Error checking emails: {str(e)}")

def main():
    """Main loop to continuously monitor emails"""
    if not EMAIL_PASSWORD:
        logger.error("EMAIL_PASSWORD not set in environment variables!")
        logger.error("Please set up app password for Gmail and add it to your .env file")
        return
    
    logger.info("Starting Email Responder for Honeypot API...")
    logger.info(f"Monitoring email: {EMAIL_ADDRESS}")
    logger.info(f"Honeypot API: {HONEYPOT_API_URL}")
    
    # Process emails immediately on startup
    check_and_process_emails()
    
    # Then check periodically
    while True:
        try:
            check_and_process_emails()
            time.sleep(60)  # Check every minute
        except KeyboardInterrupt:
            logger.info("Email responder stopped by user")
            break
        except Exception as e:
            logger.error(f"Error in main loop: {str(e)}")
            time.sleep(60)  # Wait before retrying

if __name__ == "__main__":
    main()