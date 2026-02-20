@echo off
REM Honeypot API - Evaluation Simulator Runner
REM This script runs the complete evaluation simulation

echo ============================================================
echo HONEYPOT API - EVALUATION SIMULATOR
echo ============================================================
echo.
echo This script will:
echo 1. Check if the Honeypot API is running
echo 2. Run 15 test scenarios with 10 conversation turns each
echo 3. Calculate scores based on official evaluation criteria
echo 4. Generate detailed report with recommendations
echo.
echo Scoring Categories:
echo - Scam Detection: 20 points
echo - Intelligence Extraction: 40 points
echo - Engagement Quality: 20 points
echo - Response Structure: 20 points
echo.
echo Total: 100 points per scenario
echo ============================================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python 3.8+ and try again.
    pause
    exit /b 1
)

echo [INFO] Starting evaluation simulation...
echo.

REM Run the evaluation simulator
python evaluation_simulator.py

echo.
echo ============================================================
echo Evaluation completed!
echo Check the generated JSON file for detailed results.
echo ============================================================
pause
