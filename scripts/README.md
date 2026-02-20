# Scripts Directory

This directory contains batch scripts for starting various components of the Honeypot API system.

## Startup Scripts

### Core Services

**start_ollama.bat**
- Starts Ollama AI service
- Verifies Ollama is running
- Offers to download gemma3:4b model if missing
- Shows installed models

**restart_ollama.bat**
- Kills existing Ollama process
- Starts fresh Ollama instance
- Verifies service is running

### API Services

**start_api_only.bat**
- Starts the main Honeypot API
- Runs on http://localhost:5000

**start_api_with_ngrok.bat**
- Starts API with ngrok tunnel
- Exposes local API to internet
- Useful for external testing

**start_chat.bat**
- Starts interactive chat interface
- For manual conversation testing

### Gateway Services

**start_email_responder.bat**
- Starts email responder service
- Handles email-based honeypot

**start_sms_gateway.bat**
- Starts SMS gateway service
- Handles SMS-based honeypot

**start_msg91_gateway.bat**
- Starts MSG91 SMS gateway
- For production SMS handling

### Testing

**run_evaluation_simulator.bat**
- Runs full evaluation suite
- 15-scenario comprehensive test

## Usage

Double-click any `.bat` file to run, or execute from command line:

```bash
# Start Ollama
scripts\start_ollama.bat

# Start API
scripts\start_api_only.bat

# Restart Ollama (if needed)
scripts\restart_ollama.bat
```

## Requirements

- **Ollama scripts**: Require Ollama installed (`ollama --version`)
- **API scripts**: Require Python 3.10+ and dependencies
- **Gateway scripts**: Require respective API keys configured

## Troubleshooting

**Ollama won't start:**
- Check if already running: `tasklist | findstr ollama`
- Kill existing: `taskkill /F /IM ollama.exe`
- Run `restart_ollama.bat`

**API won't start:**
- Check port 5000 is free: `netstat -ano | findstr 5000`
- Ensure dependencies installed: `pip install -r requirements.txt`
