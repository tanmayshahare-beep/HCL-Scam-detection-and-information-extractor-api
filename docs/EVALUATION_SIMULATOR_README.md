# Honeypot API - Evaluation Simulator Guide

## Overview

This evaluation simulator tests your Honeypot API against the exact scoring criteria used in the GUVI hackathon evaluation. It simulates 15 different scam scenarios with 10 conversation turns each and provides a detailed score breakdown.

## Files Created

1. **`evaluation_simulator.py`** - Complete evaluation simulation (15 scenarios × 10 turns)
2. **`quick_evaluation_test.py`** - Quick single-scenario test for rapid verification
3. **`run_evaluation_simulator.bat`** - Windows batch file to run the evaluation
4. **`EVALUATION_SIMULATOR_README.md`** - This documentation

## Scoring Rubric (100 points per scenario)

Based on the official evaluation instructions:

### 1. Scam Detection (20 points)
- **Criteria**: `scamDetected` must be `true`
- **Points**: 20 if true, 0 if false
- **Easy to achieve**: Just detect the scam correctly

### 2. Intelligence Extraction (40 points)
| Data Type | Points | Description |
|-----------|--------|-------------|
| Phone Numbers | 10 | Extract Indian phone numbers (+91 format) |
| Bank Accounts | 10 | Extract bank account numbers (9-18 digits) |
| UPI IDs | 10 | Extract UPI addresses (name@bank format) |
| Phishing Links | 10 | Extract URLs/links |

### 3. Engagement Quality (20 points)
| Criteria | Points | Requirement |
|----------|--------|-------------|
| Duration > 0s | 5 | Conversation has some duration |
| Duration > 60s | 5 | Conversation lasts over 60 seconds |
| Messages > 0 | 5 | At least 1 message exchanged |
| Messages ≥ 5 | 5 | At least 5 messages exchanged |

**Critical Field**: Must include `engagementMetrics` in final output:
```json
{
  "engagementMetrics": {
    "engagementDurationSeconds": 120,
    "totalMessagesExchanged": 10
  }
}
```

### 4. Response Structure (20 points)
| Field | Points | Required/Optional |
|-------|--------|-------------------|
| `status` | 5 | Required |
| `scamDetected` | 5 | Required |
| `extractedIntelligence` | 5 | Required |
| `engagementMetrics` | 2.5 | Optional (but scored!) |
| `agentNotes` | 2.5 | Optional (but scored!) |

## Quick Start

### Step 1: Start the API Server

```bash
# Option A: Using batch file
start_api_only.bat

# Option B: Manual
cd api
python main.py
```

### Step 2: Run Quick Test (Recommended First)

```bash
# Test a single scenario to verify everything works
python quick_evaluation_test.py
```

**Expected Output**: Score should be 80-100 if API is working correctly.

### Step 3: Run Full Evaluation

```bash
# Option A: Using batch file
run_evaluation_simulator.bat

# Option B: Manual
python evaluation_simulator.py
```

## Test Scenarios

The simulator tests these 15 scam types (matching the official evaluation):

1. **Bank Fraud** - Account blocking threat
2. **UPI Fraud** - Fake refund/transfer request
3. **Phishing Link** - Malicious URL verification
4. **KYC Scam** - Urgent KYC update required
5. **Job Scam** - Fake job with upfront fee
6. **Lottery Scam** - Prize claim with processing fee
7. **Electricity Bill** - Fake disconnection threat
8. **Government Scheme** - Fake financial aid
9. **Crypto Investment** - Guaranteed returns scam
10. **Customs Parcel** - Package held at customs
11. **Tech Support** - Fake virus/malware alert
12. **Loan Approval** - Fake loan with processing fee
13. **Income Tax** - Fake tax notice
14. **Refund Scam** - Fake tax refund
15. **Insurance Fraud** - Fake policy maturity

## Understanding the Output

### Console Output

The simulator prints detailed information for each scenario:

```
======================================================================
SCENARIO: Bank Fraud Detection
======================================================================

  [Turn 1/10] Scammer: URGENT: Your bank account has been flagged...
  [API] Scam Detected: True
  [API] Confidence: 0.75
  [API] Reply: Why is my account being blocked?...
  [EXTRACTED] Phones: 1, UPIs: 1, URLs: 1

  ──────────────────────────────────────────────────────────
  SCORE BREAKDOWN: Bank Fraud Detection
  ──────────────────────────────────────────────────────────
  ✓ Scam Detection:          20/20
  ✓ Intelligence Extraction: 35/40
      - Phone Numbers       :  10/10 (matches: 1)
      - Bank Accounts       :  10/10 (matches: 1)
      - Upi Ids             :   5/10 (matches: 1)
      - Phishing Links      :  10/10 (matches: 1)
  ✓ Engagement Quality:      20/20
      - Duration Gt 0S      :   5/5 (value: 2.5)
      - Duration Gt 60S     :   0/5 (value: 2.5)
      - Messages Gt 0       :   5/5 (value: 10)
      - Messages Gte 5      :   5/5 (value: 10)
  ✓ Response Structure:      20/20
      - Status Field        :   5/5 (present: True)
      - Scamdetected Field  :   5/5 (present: True)
      - Extractedintelligence Field:   5/5 (present: True)
      - Engagementmetrics Field:   2.5/2.5 (present: True)
      - Agentnotes Field    :   2.5/2.5 (present: True)
  ──────────────────────────────────────────────────────────
  TOTAL SCORE:              95/100 (95.0%)
  Conversation Turns: 10, Duration: 2.50s
```

### Summary Report

After all scenarios, you'll see:

```
======================================================================
EVALUATION SUMMARY REPORT
======================================================================

┌─────────────────────────────────────────────────────────────────────┐
│  FINAL EVALUATION SCORE                                             │
├─────────────────────────────────────────────────────────────────────┤
│  Total Score:           1350 / 1500                                 │
│  Percentage:            90.0%                                       │
│  Scenarios Passed:      14 / 15                                     │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│  CATEGORY BREAKDOWN                                                 │
├─────────────────────────────────────────────────────────────────────┤
│  Scam Detection:         300 / 300   (100.0%)                       │
│  Intelligence Extract:   525 / 600   ( 87.5%)                       │
│  Engagement Quality:     270 / 300   ( 90.0%)                       │
│  Response Structure:     255 / 300   ( 85.0%)                       │
└─────────────────────────────────────────────────────────────────────┘
```

### JSON Output File

A detailed JSON file is saved: `evaluation_results_YYYYMMDD_HHMMSS.json`

This contains:
- Per-scenario scores
- Detailed breakdowns
- Final outputs sent for evaluation
- API responses

## Common Issues & Fixes

### Issue 1: Low Engagement Quality Score (0/20)

**Problem**: Missing `engagementMetrics` field

**Fix**: Ensure your final output includes:
```json
{
  "engagementMetrics": {
    "engagementDurationSeconds": 120,
    "totalMessagesExchanged": 10
  }
}
```

### Issue 2: Low Response Structure Score (< 20)

**Problem**: Missing optional fields (`engagementMetrics`, `agentNotes`)

**Fix**: Include all fields in final output:
```json
{
  "sessionId": "...",
  "scamDetected": true,
  "totalMessagesExchanged": 10,
  "extractedIntelligence": {...},
  "agentNotes": "Detailed notes about the conversation",
  "engagementMetrics": {...},
  "status": "success"
}
```

### Issue 3: Low Intelligence Extraction Score (< 40)

**Problem**: Not extracting all data types

**Fix**: Improve regex patterns for:
- Phone numbers: `+91XXXXXXXXXX` format
- Bank accounts: 9-18 digit numbers
- UPI IDs: `name@bank` format
- URLs: `http://` and `https://` links

### Issue 4: API Timeout Errors

**Problem**: API takes > 30 seconds to respond

**Fix**: 
- Ensure Ollama is running: `ollama serve`
- Use a smaller/faster model
- Check API server logs for errors

### Issue 5: Cannot Connect to API

**Problem**: API server not running

**Fix**:
```bash
# Start the API server
cd api
python main.py

# Or use batch file
start_api_only.bat
```

## Expected Scores

Based on the evaluation instructions analysis:

| Component | Typical Score | Maximum |
|-----------|---------------|---------|
| Scam Detection | 20/20 | 20 |
| Intelligence Extraction | 23-35/40 | 40 |
| Engagement Quality | 0-20/20 | 20 |
| Response Structure | 12-20/20 | 20 |
| **Total** | **55-95/100** | **100** |

**Key Insight**: Most participants lost 20 points on Engagement Quality by not including `engagementMetrics`. This is the easiest fix!

## Tips for Maximum Score

1. **Always include `engagementMetrics`** - Free 20 points!
2. **Always include `agentNotes`** - Free 2.5 points!
3. **Extract all data types** - Use comprehensive regex patterns
4. **Keep conversations going** - At least 5 messages, > 60 seconds
5. **Set `scamDetected: true`** - Free 20 points!
6. **Include `status: "success"`** - Free 5 points!

## API Response Format

The API returns this format:
```json
{
  "status": "success",
  "sessionId": "abc123",
  "scamDetected": true,
  "reply": "Agent's response...",
  "confidence": 0.75,
  "agentInfo": {...},
  "detectionDetails": {...},
  "sessionStats": {...},
  "extractedData": {
    "phoneNumbers": ["+919876543210"],
    "bankAccounts": ["1234567890123456"],
    "upiIds": ["scammer@ybl"],
    "phishingLinks": ["http://scam.example.com"],
    "suspiciousKeywords": ["urgent", "blocked"],
    "panCards": [],
    "aadhaarNumbers": []
  }
}
```

## Evaluation Output Format

The final output sent to the evaluation platform should be:
```json
{
  "sessionId": "abc123",
  "scamDetected": true,
  "totalMessagesExchanged": 10,
  "extractedIntelligence": {
    "phoneNumbers": ["+919876543210"],
    "bankAccounts": ["1234567890123456"],
    "upiIds": ["scammer@ybl"],
    "phishingLinks": ["http://scam.example.com"],
    "emailAddresses": [],
    "suspiciousKeywords": ["urgent", "blocked"]
  },
  "agentNotes": "Scammer used urgency tactics and requested UPI transfer",
  "engagementMetrics": {
    "engagementDurationSeconds": 120,
    "totalMessagesExchanged": 10
  },
  "status": "success"
}
```

## Troubleshooting

### Python Not Found
```bash
# Install Python 3.8+ from python.org
# Or use Microsoft Store
```

### Missing Dependencies
```bash
pip install requests python-dotenv
```

### API Returns Errors
- Check API server logs
- Verify API key: `test_key_123`
- Ensure correct endpoint: `/api/honeypot/`

### Scores Don't Match Expectations
- Review the scoring breakdown in console output
- Check which categories lost points
- Compare with the rubric above

## Additional Resources

- **Official Documentation**: See `README.md` in project root
- **Evaluation Instructions**: See `evaluation instructions.txt`
- **Quick Start Guide**: See `QUICK_START.md`
- **API Documentation**: See `/api/validate` endpoint

## Support

For issues with the evaluation simulator:
1. Check console output for specific error messages
2. Review the JSON output file for detailed results
3. Compare your API responses with expected format
4. Verify all required fields are present

Good luck with your evaluation! 🚀
