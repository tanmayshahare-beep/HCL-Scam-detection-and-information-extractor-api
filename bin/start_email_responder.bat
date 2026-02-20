@echo off
echo Setting up Email Responder for Honeypot API...
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Python is not installed or not in PATH. Please install Python 3.8+.
    pause
    exit /b 1
)

REM Check if required packages are installed
python -c "import imaplib, smtplib, email, requests, uuid, datetime, logging, time, os" >nul 2>&1
if errorlevel 1 (
    echo Installing required packages...
    pip install requests
)

echo.
echo NOTE: Before running this script, you need to:
echo 1. The app password for tamarvel647@gmail.com is already configured
echo 2. Make sure EMAIL_PASSWORD is set correctly in your .env file
echo.
echo Current configuration:
echo - Email: tamarvel647@gmail.com
echo - App Password: axmg zjcz yqdc fcyn (configured in .env file)
echo.

echo Starting Email Responder...
echo.

REM Start the email responder
python email_responder.py

pause