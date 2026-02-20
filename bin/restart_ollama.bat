@echo off
REM ============================================================
REM Restart Ollama Service
REM Kills existing instance and starts fresh
REM ============================================================

echo ============================================================
echo RESTARTING OLLAMA
echo ============================================================
echo.

echo [INFO] Finding Ollama process...
echo.

REM Find process using port 11434
for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":11434"') do (
    set PID=%%a
    goto :found
)

echo [WARNING] No process found on port 11434
echo Ollama might not be running
goto :start

:found
echo [INFO] Found Ollama process: PID %PID%
echo.
echo [INFO] Killing process %PID%...
taskkill /F /PID %PID%

if %errorlevel% equ 0 (
    echo [OK] Process killed
) else (
    echo [ERROR] Failed to kill process
    echo Try running this script as Administrator
    pause
    exit /b 1
)

:start
echo.
echo [INFO] Starting Ollama...
echo.
echo Waiting 3 seconds...
timeout /t 3 /nobreak >nul

start "Ollama Service" /min cmd /c "ollama serve"

echo [INFO] Waiting for Ollama to start (10 seconds)...
timeout /t 10 /nobreak >nul

echo.
echo [INFO] Verifying Ollama is running...
curl -s http://localhost:11434/api/tags >nul 2>&1

if %errorlevel% equ 0 (
    echo [OK] Ollama is running!
    echo.
    echo Installed models:
    ollama list
) else (
    echo [WARNING] Ollama started but not responding yet
    echo Wait a few more seconds and try again
)

echo.
echo ============================================================
echo OLLAMA RESTARTED
echo ============================================================
echo.
echo Ollama is now running in a separate window
echo To stop: Task Manager ^> Find ollama.exe ^> End Task
echo.

pause
