@echo off
REM ============================================================
REM Ollama Startup Script
REM Starts Ollama service and verifies it's running
REM ============================================================

echo ============================================================
echo OLLAMA STARTUP SCRIPT
echo ============================================================
echo.

REM Check if Ollama is installed
where ollama >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Ollama is not installed!
    echo.
    echo Install Ollama from: https://ollama.ai
    echo.
    pause
    exit /b 1
)

echo [OK] Ollama is installed
echo.

REM Check if Ollama is already running
tasklist | findstr /i "ollama.exe" >nul 2>&1
if %errorlevel% equ 0 (
    echo [INFO] Ollama is already running
    echo.
    goto :verify
)

echo [INFO] Starting Ollama service...
echo.

REM Start Ollama in a new window (hidden)
start "Ollama Service" /min cmd /c "ollama serve"

echo [INFO] Waiting for Ollama to start (10 seconds)...
timeout /t 10 /nobreak >nul

:verify
echo.
echo ============================================================
echo VERIFYING OLLAMA STATUS
echo ============================================================
echo.

REM Check if Ollama is responding
curl -s http://localhost:11434/api/tags >nul 2>&1
if %errorlevel% neq 0 (
    echo [WARNING] Ollama started but not responding yet...
    echo.
    echo Waiting 5 more seconds...
    timeout /t 5 /nobreak >nul
    
    curl -s http://localhost:11434/api/tags >nul 2>&1
    if %errorlevel% neq 0 (
        echo [ERROR] Ollama is not responding!
        echo.
        echo Try running this script as Administrator
        echo Or manually start: ollama serve
        echo.
        pause
        exit /b 1
    )
)

echo [OK] Ollama is running and responding
echo.

REM Check installed models
echo ============================================================
echo INSTALLED MODELS
echo ============================================================
echo.
ollama list

echo.
echo ============================================================

REM Check if gemma3:4b is installed
ollama list | findstr /i "gemma3" >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] Required model 'gemma3:4b' is installed
    echo.
    goto :summary
)

echo [WARNING] Required model 'gemma3:4b' is NOT installed
echo.
set /p install="Do you want to download it now? (Y/N): "
if /i "%install%"=="Y" (
    echo.
    echo Downloading gemma3:4b (2.6 GB, may take 5-15 minutes)...
    echo.
    ollama pull gemma3:4b
    
    if %errorlevel% equ 0 (
        echo.
        echo [OK] Model downloaded successfully
    ) else (
        echo.
        echo [ERROR] Failed to download model
        echo You can download it later with: ollama pull gemma3:4b
    )
) else (
    echo.
    echo You can download it later with: ollama pull gemma3:4b
)

:summary
echo.
echo ============================================================
echo SUMMARY
echo ============================================================
echo.
echo Ollama Status: RUNNING
echo API Endpoint: http://localhost:11434
echo Health Check: curl http://localhost:11434/api/tags
echo.
echo You can now use the Honeypot API with Ollama integration!
echo.
echo To stop Ollama:
echo   1. Open Task Manager
echo   2. Find 'ollama.exe' in Processes
echo   3. Click 'End Task'
echo.
echo ============================================================
echo.

REM Keep window open if run directly (not called from another script)
if "%~1"=="" (
    echo Press any key to exit...
    pause >nul
)

exit /b 0
