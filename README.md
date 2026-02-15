# Honeypot API - Multi-Agent Scam Detection System

## Table of Contents
- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [API Endpoints](#api-endpoints)
- [Multi-Channel Integration](#multi-channel-integration)
- [Intelligence Graph System](#intelligence-graph-system)
- [Anti-Automation Features](#anti-automation-features)
- [Database Integration](#database-integration)
- [Testing](#testing)
- [Troubleshooting](#troubleshooting)

## Overview
This is a sophisticated honeypot API system with 13 specialized AI agents that detect and engage with different types of scammers. Each agent has unique personality traits and response patterns tailored to specific scam categories. The system includes an intelligence graph for reinforcement learning and URL checking against spotthescam.in.

## Features

### Core Functionality
- **13 Specialized Agents**: For different scam categories (bank fraud, UPI fraud, investment scams, etc.)
- **Ollama Integration**: Human-like responses powered by LLMs
- **Intelligence Extraction**: Extracts UPI IDs, phone numbers, bank accounts, PAN cards, Aadhaar numbers
- **URL Verification**: Checks suspicious URLs against spotthescam.in
- **Intelligence Graph**: Reinforcement learning system for pattern recognition
- **Multi-turn Conversations**: Maintains context across message exchanges
- **Vulnerable Agent Profiles**: Different personality types to engage scammers effectively
- **Advanced Scammer Tracking**: Unique scammer identification and duplicate detection system
- **Lightweight Anti-Automation Checks**: Makes responses harder for scammers to detect as automated

### Supported Scam Categories
- Bank Fraud
- UPI Fraud
- Investment Scams
- Lottery Scams
- Tech Support Scams
- Insurance Fraud
- Tax Fraud
- Loan Fraud
- Phishing Attempts
- Romance Scams
- Job Fraud
- Charity Fraud

### Vulnerable Agent Profiles
The system includes different personality types to engage scammers effectively:
- **Elderly Financial Victim** (high susceptibility to bank fraud)
- **Young Romance Victim** (high susceptibility to romance scams)
- **Middle-Aged Investment Victim** (high susceptibility to investment scams)
- **Tech-Naive Victim** (high susceptibility to tech support scams)
- **Financially Stressed Victim** (high susceptibility to loan/job scams)
- **Cautious Curious Victim** (moderate susceptibility across types)

### Advanced Scammer Tracking System
The system includes sophisticated scammer identification and tracking capabilities:
- **Unique Scammer IDs**: Each unique scammer receives an ID in the format `SCAMMERXXXXXXX` (e.g., `SCAMMER0000001`)
- **Duplicate Detection**: Automatically identifies when multiple conversations belong to the same scammer based on shared data points:
  - Shared UPI IDs
  - Shared phone numbers
  - Shared URLs
  - Shared bank accounts
  - Shared PAN cards
  - Shared Aadhaar numbers
- **Data Merging**: When duplicates are detected, all data is consolidated under one scammer profile
- **Conversation Linking**: Each conversation is linked to its corresponding scammer ID
- **Consolidated Reports**: Generates comprehensive reports showing all data for each identified scammer
- **Persistent Tracking**: Maintains scammer profiles across sessions for long-term pattern analysis

### Multi-Channel Integration Capabilities
The system supports multiple communication channels to receive and respond to various types of scam attempts:
- **SMS Gateway**: Connects phone numbers to the honeypot API for automated response
- **Webhook Support**: Compatible with major SMS providers (Twilio, Indian providers like MSG91, Airtel enterprise solutions)
- **Email Responder**: Monitors tamarvel647@gmail.com for new emails (received after system start) and responds to suspicious emails
- **Automatic Response**: Processes incoming messages across all channels and generates appropriate honeypot responses
- **Data Extraction**: Extracts scam intelligence from all communication channels consistently
- **Multi-channel Support**: Works alongside existing web, chat, and other communication channels
- **Unified Tracking**: Links scam activities across SMS, email, and other channels to the same scammer profiles
- **MSG91 Integration**: Specialized support for MSG91 with DLT compliance for Indian numbers

## Architecture

### Main Components
- **`api/`**: Main API server with complete functionality (intelligence graph + URL checking)
- **`intelligence_graph/`**: Graph-based intelligence engine for pattern recognition
- **`minimal_api/`**: Lightweight version for deployment with essential features
- **`honeypot_tester.html`**: Web interface for testing the API
- **`scammer_verifier.html`**: Web interface for verifying information against scammer database
- **`sms_gateway.py`**: SMS gateway integration to connect phone numbers to the honeypot API
- **`SMS_GATEWAY_SETUP.md`**: Documentation for setting up SMS integration with various providers

### Intelligence Graph System
- Tracks relationships between scam entities (UPI IDs, phone numbers, URLs, etc.)
- Builds connections across multiple scam cases
- Enables pattern recognition and risk assessment
- Supports reinforcement learning for improved detection
- Includes machine learning integration for anomaly detection
- Provides clustering of similar scam patterns
- Offers temporal pattern analysis
- Features feedback loop for continuous improvement

### Data Storage and Organization
- **Individual Data Files**: Separate CSV files for each data type (UPI IDs, URLs, phone numbers, etc.)
- **Scammer-Centric Storage**: All data is organized around unique scammer IDs
- **Session Linking**: Each conversation session is linked to its corresponding scammer
- **Consolidated Reports**: Comprehensive CSV files showing all data for each identified scammer
- **Persistent Tracking**: Data is saved with timestamps and scammer associations for historical analysis
- **Duplicate Prevention**: Shared data points automatically merge conversations under the same scammer profile
- **MongoDB Integration**: Scalable database for storing scammer profiles and intelligence data

## Installation

### Prerequisites
- Python 3.8+
- Ollama (for AI responses)
- Ngrok (for public access)
- MongoDB (for scammer tracking)

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Configure Environment
Create a `.env` file in the root directory with:
```
API_VALIDATION_MODE=LENIENT
EVALUATION_ENDPOINT=https://hackathon.guvi.in/api/updateHoneyPotFinalResult
ENABLE_CALLBACK=true
OLLAMA_API_URL=http://localhost:11434
OLLAMA_MODEL=gemma3:4b
MONGO_URI=mongodb://localhost:27017/
MONGO_DB_NAME=honeypot_db
```

### Step 3: Start Ollama
Make sure Ollama is running with a model:
```bash
ollama serve
ollama pull gemma3:4b  # or another compatible model
```

### Step 4: Start MongoDB
Ensure MongoDB is running:
```bash
mongod
```

## Configuration

### Environment Variables
- `API_VALIDATION_MODE`: Set to "LENIENT" for hackathon evaluation
- `EVALUATION_ENDPOINT`: URL for sending results to evaluation platform
- `ENABLE_CALLBACK`: Whether to send callbacks to evaluation endpoint
- `OLLAMA_API_URL`: URL for Ollama API
- `OLLAMA_MODEL`: Model to use for AI responses
- `MONGO_URI`: MongoDB connection string
- `MONGO_DB_NAME`: MongoDB database name

### API Keys
- `test_key_123` - Primary test key
- `prod_key_456` - Production key
- `eval_*` - Any key starting with "eval_"
- `hackathon_*` - Any key starting with "hackathon_"

## Usage

### Starting the System

#### Option 1: Using the API directory
```bash
cd api
python main.py
```
Then in another terminal:
```bash
ngrok http 5000
```

#### Option 2: Using the minimal API
```bash
cd minimal_api
python start_with_ngrok.py  # Starts API and ngrok with public URL display
```

#### Option 3: Using batch files
- `start_api_only.bat` - Starts only the API server
- `start_api_with_ngrok.bat` - Starts API and ngrok with public URL display
- `start_email_responder.bat` - Starts email responder
- `start_sms_gateway.bat` - Starts SMS gateway
- `start_msg91_gateway.bat` - Starts MSG91 gateway

### API Usage

#### Endpoints
- `POST /api/honeypot/` - Main honeypot endpoint
- `GET /health` - Health check
- `GET /api/validate` - Validation endpoint
- `GET /api/intelligence/graph` - Intelligence graph data (full version only)
- `GET /api/intelligence/statistics` - Intelligence statistics (full version only)
- `GET /api/verify` - Verify information against known scammers

#### Headers
- `x-api-key: test_key_123` (or other supported keys)
- `Content-Type: application/json`

#### Request Format
```json
{
  "sessionId": "unique-session-id",
  "message": {
    "sender": "scammer",
    "text": "Your message text here",
    "timestamp": 1770005528731
  },
  "conversationHistory": [],
  "metadata": {
    "channel": "SMS",
    "language": "English",
    "locale": "IN"
  }
}
```

#### Response Format
```json
{
  "status": "success",
  "sessionId": "session-id",
  "scamDetected": true,
  "reply": "Agent's response",
  "confidence": 0.75,
  "agentInfo": {
    "activeAgent": "Agent Name",
    "categoryHandled": "scam_category",
    "personality": "Agent personality description"
  },
  "detectionDetails": {
    "score": 0.75,
    "reasons": ["reasons for detection"],
    "categories": ["scam_category"],
    "extractedCounts": {
      "urls": 1,
      "upiIds": 0,
      "bankAccounts": 0,
      "phoneNumbers": 0,
      "panCards": 0,
      "aadhaarNumbers": 0
    }
  },
  "sessionStats": {
    "totalMessages": 1,
    "responseTime": 0.003
  },
  "timestamp": "2026-02-05T03:30:53.616864"
}
```

### Scammer Tracking and Data Storage
The system automatically tracks and organizes scammer data:

- **Scammer Identification**: Each unique scammer receives an ID like `SCAMMER0000001`
- **Data Association**: All extracted intelligence is linked to the corresponding scammer ID
- **Duplicate Detection**: Conversations with shared data points (UPI IDs, phone numbers, etc.) are merged under one scammer profile
- **File Organization**:
  - Individual data type files include Scammer_ID column
  - Consolidated reports show all data for each scammer
  - Files are timestamped to prevent conflicts
- **Storage Location**: All data is stored in the `extracted_data/` directory

### Web Interface
Open `honeypot_tester.html` in your browser to access the web interface which shows:
- Real-time scam detection status
- Active agent information
- Confidence scores
- Extracted intelligence
- Conversation history

## API Endpoints

### Main Honeypot Endpoint
- **URL**: `POST /api/honeypot/`
- **Purpose**: Main endpoint for processing scam messages
- **Response**: Contains scam detection results, agent response, and extracted intelligence

### Health Check
- **URL**: `GET /health`
- **Purpose**: Check if the API is running
- **Response**: Health status information

### Validation Endpoint
- **URL**: `GET /api/validate`
- **Purpose**: Validate API functionality
- **Response**: Validation information

### Intelligence Graph
- **URL**: `GET /api/intelligence/graph`
- **Purpose**: Retrieve intelligence graph data
- **Response**: Graph structure with nodes and edges

### Intelligence Statistics
- **URL**: `GET /api/intelligence/statistics`
- **Purpose**: Retrieve intelligence statistics
- **Response**: Statistical information about the intelligence graph

### Scammer Verification
- **URL**: `GET /api/verify`
- **Purpose**: Verify if information belongs to known scammers
- **Parameters**: `type` and `value`
- **Response**: Verification results

## Multi-Channel Integration

### SMS Gateway
The system supports SMS integration through:
- Twilio webhook integration
- MSG91 gateway for Indian numbers
- Custom SMS providers

### Email Responder
- Monitors tamarvel647@gmail.com for scam emails
- Automatically responds to suspicious emails
- Extracts intelligence from email content

### Web Interface
- Web-based testing interface
- Real-time visualization of scam detection
- Manual testing capabilities

## Intelligence Graph System

### Features
- **Graph-Based Intelligence**: Tracks relationships between scam entities
- **Pattern Recognition**: Identifies connections across multiple scam cases
- **Risk Assessment**: Evaluates risk levels of different entities
- **Reinforcement Learning**: Continuously improves detection based on new data
- **Anomaly Detection**: Identifies unusual patterns indicating new scam types
- **Clustering**: Groups similar scam patterns together
- **Temporal Analysis**: Tracks scam patterns over time
- **Feedback Loop**: Learns from feedback to improve accuracy

### Data Sources
- Cybercrime dataset integration
- Scam conversation transcript analysis
- Real-time scam detection data
- External threat intelligence feeds

## Anti-Automation Features

### Implemented Checks
- **Random Response Delays**: 1-3 second delays to simulate human thinking
- **Simple Typo Simulation**: 5% chance of introducing simple typos
- **Human-Like Fillers**: 10% chance of adding fillers like "So...", "Well...", "Actually..."
- **Memory Variations**: 5% chance of memory-related comments
- **Environmental Factors**: 3% chance of environmental interruptions
- **Variable Response Extensions**: 5% chance of extending responses with additional thoughts

### Purpose
These lightweight anti-automation checks make the honeypot responses appear more human-like and harder for scammers to detect as automated systems, increasing the time scammers spend engaging with the honeypot and improving intelligence extraction.

## Database Integration

### MongoDB Features
- **Scammer Profiles**: Persistent storage of scammer information
- **Conversation History**: Complete conversation tracking
- **Intelligence Data**: Structured storage of extracted intelligence
- **Entity Relationships**: Tracking connections between different scam entities
- **Duplicate Detection**: Identifying and merging duplicate scammer profiles
- **Historical Analysis**: Long-term tracking of scammer activities

### Collections
- **Scammers**: Main scammer profiles with all associated data
- **UPI IDs**: Tracked UPI identifiers
- **Phone Numbers**: Tracked phone numbers
- **URLs**: Tracked malicious URLs
- **Bank Accounts**: Tracked bank account numbers
- **Emails**: Tracked email addresses
- **PAN Cards**: Tracked PAN card numbers
- **Aadhaar Numbers**: Tracked Aadhaar numbers

## Testing

### Built-in Testing
- Interactive chat script (`interactive_chat.py`)
- Web-based testing interface (`honeypot_tester.html`)
- Automated test cases
- Scammer verification interface (`scammer_verifier.html`)

### Test Scripts
- `check_mongodb_status.py`: Verify MongoDB scammer tracking
- `interactive_chat.py`: Interactive testing with detailed information
- Various batch files for different testing scenarios

## Troubleshooting

### Common Issues
- If ngrok shows "offline" error, restart both the API server and ngrok
- If Ollama is not available, the system falls back to rule-based responses
- Check that port 5000 is available and not used by other applications
- Ensure all required dependencies are installed
- Verify Ollama is running with a compatible model
- Ensure MongoDB is running and accessible

### Performance Notes
- The system processes requests in under 10ms
- Each agent has 10+ specialized responses
- Responses adapt based on conversation history
- Intelligence extraction is comprehensive
- URL verification enhances security
- Intelligence graph enables pattern recognition across cases

## Security Notes
- All credentials should be stored in the .env file
- The system extracts and stores scam intelligence securely
- Scammer profiles are maintained with privacy considerations
- Communication is logged for monitoring purposes
- API keys provide access control
- Rate limiting should be considered for production deployments

## Development Notes
- The system is designed to be extensible
- New scam categories can be added by extending the SCAM_CATEGORIES dictionary
- New agent personalities can be created by adding to VULNERABLE_AGENTS
- The intelligence graph can be enhanced with additional ML models
- Multi-channel support can be extended with new integrations
- Anti-automation features can be enhanced based on feedback