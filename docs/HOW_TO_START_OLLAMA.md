# How to Start and Verify Ollama

## Current Status

```
Ollama Client: ✅ Installed (v0.14.0)
Ollama Service: ❌ Not Running
```

---

## 🚀 Start Ollama Service

### Option 1: Start Manually (Recommended for Testing)

**Open a new Command Prompt and run:**
```bash
ollama serve
```

**Keep this window open** - Ollama runs as a foreground service.

**Expected Output:**
```
2026/02/20 14:40:00 INFO: starting ollama server
2026/02/20 14:40:00 INFO: listening on localhost:11434
```

---

### Option 2: Start as Background Service (Windows)

**Open PowerShell as Administrator and run:**
```powershell
# Create a scheduled task to run Ollama at startup
$taskAction = New-ScheduledTaskAction -Execute "ollama" -Argument "serve"
$taskTrigger = New-ScheduledTaskTrigger -AtStartup
$taskPrincipal = New-ScheduledTaskPrincipal -UserId "SYSTEM" -LogonType ServiceAccount -RunLevel Highest
Register-ScheduledTask -TaskName "Ollama Service" -Action $taskAction -Trigger $taskTrigger -Principal $taskPrincipal

# Start the service now
Start-ScheduledTask -TaskName "Ollama Service"
```

---

### Option 3: Start via Task Manager (Simple)

1. Press `Win + R`
2. Type: `ollama serve`
3. Press Enter
4. A command window will open and stay running

---

## ✅ Verify Ollama is Running

### Method 1: Check Health Endpoint
```bash
curl http://localhost:11434/api/tags
```

**Expected Response (if running):**
```json
{
  "models": [
    {
      "name": "gemma3:4b",
      "size": 2.6 GB,
      ...
    }
  ]
}
```

**If not running:**
```
curl: (7) Failed to connect to localhost port 11434
```

---

### Method 2: Check Process
```bash
tasklist | findstr ollama
```

**Expected (if running):**
```
ollama.exe    12345    Console    1    150,000 K
```

---

### Method 3: Check Port
```bash
netstat -ano | findstr 11434
```

**Expected (if running):**
```
TCP    127.0.0.1:11434    0.0.0.0:0    LISTENING    12345
```

---

## 📦 Verify Required Model is Installed

Once Ollama is running, check if `gemma3:4b` model exists:

```bash
ollama list
```

**Expected Output:**
```
NAME         ID           SIZE      MODIFIED
gemma3:4b    abc123...    2.6 GB    2 days ago
```

---

### If Model Not Installed

**Install the required model:**
```bash
ollama pull gemma3:4b
```

**Download Size:** ~2.6 GB  
**Time:** 5-15 minutes (depending on internet speed)

---

## 🧪 Test Ollama is Working

**Run a simple test:**
```bash
curl http://localhost:11434/api/generate -d "{\"model\": \"gemma3:4b\", \"prompt\": \"Hello\", \"stream\": false}"
```

**Expected Response:**
```json
{
  "response": "Hello! How can I help you today?",
  "done": true
}
```

---

## 🔧 Troubleshooting

### Problem: "Could not connect to Ollama"

**Solution 1: Check if Ollama is running**
```bash
tasklist | findstr ollama
```

If not found, start it:
```bash
ollama serve
```

---

### Problem: Port 11434 already in use

**Solution: Kill existing process**
```bash
# Find process using port 11434
for /f "tokens=5" %a in ('netstat -aon ^| find ":11434"') do echo %a

# Kill the process (replace PID with actual number)
taskkill /F /PID 12345
```

Then restart Ollama:
```bash
ollama serve
```

---

### Problem: Model not found

**Solution: Pull the model**
```bash
ollama pull gemma3:4b
```

---

### Problem: Ollama starts then immediately stops

**Solution: Check logs**
```bash
# Run with verbose output
ollama serve --debug
```

Common causes:
- Port already in use
- Insufficient RAM (need at least 4GB free)
- Antivirus blocking

---

## 📊 Quick Status Check Script

Save this as `check_ollama.bat`:

```batch
@echo off
echo Checking Ollama Status...
echo.

echo 1. Checking if Ollama process is running...
tasklist | findstr ollama.exe
if %errorlevel% equ 0 (
    echo [OK] Ollama is running
) else (
    echo [FAIL] Ollama is not running
    echo Start it with: ollama serve
    goto :end
)

echo.
echo 2. Checking health endpoint...
curl -s http://localhost:11434/api/tags >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] Ollama is responding
) else (
    echo [FAIL] Ollama not responding
    goto :end
)

echo.
echo 3. Checking installed models...
ollama list

echo.
echo [SUCCESS] Ollama is running and healthy!

:end
pause
```

---

## 🎯 Quick Start Guide

**For immediate testing:**

1. **Open Command Prompt**
2. **Run:** `ollama serve`
3. **Keep window open**
4. **In another terminal, verify:** `curl http://localhost:11434/api/tags`
5. **Run your API** - it will now use Ollama!

**For production:**

1. **Install as Windows Service** (see Option 2 above)
2. **Configure auto-start** on system boot
3. **Monitor with** `/api/ollama/stats` endpoint

---

## 📝 Summary

| Step | Command | Status |
|------|---------|--------|
| 1. Check installation | `ollama --version` | ✅ Installed |
| 2. Start service | `ollama serve` | ⏳ Do this now |
| 3. Verify running | `curl http://localhost:11434/api/tags` | ⏳ After starting |
| 4. Check models | `ollama list` | ⏳ After running |
| 5. Install model | `ollama pull gemma3:4b` | ⏳ If missing |

---

**Next Step:** Run `ollama serve` in a new terminal window, then re-run your tests!
