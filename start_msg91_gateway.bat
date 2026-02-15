@echo off
echo Starting MSG91 Gateway for Honeypot API...
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Python is not installed or not in PATH. Please install Python 3.8+.
    pause
    exit /b 1
)

REM Check if required packages are installed
python -c "import flask" >nul 2>&1
if errorlevel 1 (
    echo Installing required packages...
    pip install flask requests python-dotenv
)

echo Starting MSG91 Gateway...
echo Visit http://localhost:5001/health to check status
echo.

REM Start the MSG91 gateway
python msg91_gateway.py

pause