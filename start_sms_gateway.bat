@echo off
echo.
echo ============================================
echo Starting Honeypot SMS Gateway Server
echo ============================================
echo.

echo Checking if honeypot API is running...
curl -s --connect-timeout 5 http://localhost:5000/health > nul 2>&1
if errorlevel 1 (
    echo ERROR: Honeypot API server is not running!
    echo Please start the honeypot API server first using:
    echo cd api && python main.py
    echo.
    pause
    exit /b 1
)

echo Honeypot API is running. Starting SMS Gateway Server...
echo.

echo SMS Gateway will run on http://localhost:5001
echo.
echo To configure with your SMS service provider:
echo 1. Make sure this server is accessible from internet (use ngrok if needed)
echo 2. Configure your SMS provider's webhook to: http://your-domain:5001/sms/webhook
echo.

python sms_gateway.py

echo.
echo SMS Gateway Server stopped.
pause