# 📊 Test Results Directory

**Purpose:** Centralized storage for all test outputs, analysis reports, and evaluation data.

---

## 📁 Directory Structure

```
test-results/
├── live-tests/                 # Live test run outputs
│   └── (raw test outputs)
│
├── analysis-reports/           # Markdown analysis documents
│   ├── DOMAIN_URL_EXTRACTION.md
│   ├── FIXES_APPLIED.md
│   ├── UPI_FILTER_FIX.md
│   ├── OLLAMA_ENHANCED_ANALYSIS.md
│   ├── live_multi_turn_test_results.md
│   └── multi_turn_test_results.md
│
└── json-results/               # Structured JSON data
    ├── improvement_results_20260220_183922.json
    └── improvement_results_20260220_183922_enhanced.json
```

---

## 📄 File Descriptions

### Analysis Reports (`analysis-reports/`)

| File | Purpose | Date |
|------|---------|------|
| **`FIXES_APPLIED.md`** | Documentation of 6 surgical fixes | 2026-02-20 |
| **`DOMAIN_URL_EXTRACTION.md`** | Domain-only URL extraction feature | 2026-02-20 |
| **`UPI_FILTER_FIX.md`** | UPI false positive filter fix | 2026-02-20 |
| **`OLLAMA_ENHANCED_ANALYSIS.md`** | Ollama-powered test analysis | 2026-02-20 |
| **`live_multi_turn_test_results.md`** | Live 4-turn conversation test | 2026-02-20 |
| **`multi_turn_test_results.md`** | Multi-turn test documentation | 2026-02-20 |

### JSON Results (`json-results/`)

| File | Purpose | Contents |
|------|---------|----------|
| **`improvement_results_*.json`** | Raw test results | Iteration scores, breakdowns |
| **`improvement_results_*_enhanced.json`** | Enhanced results | With Ollama analysis |

---

## 🧪 Test Categories

### 1. Live Tests
- Real API tests via ngrok tunnel
- Multi-turn conversation simulations
- Scam scenario testing

### 2. Analysis Reports
- Performance analysis
- Fix documentation
- Feature impact assessment
- Ollama-powered insights

### 3. JSON Results
- Structured evaluation data
- Score breakdowns
- Intelligence extraction metrics
- False positive rates

---

## 📊 Recent Test Summary (2026-02-20)

### Fixes Tested
1. ✅ Turn 1 Detection (Urgency + Threat boost)
2. ✅ UPI False Positive Filter
3. ✅ URL Deduplication/Normalization
4. ✅ Anti-Automation "Ya Know" Fix
5. ✅ Specific Probing Prompts
6. ✅ Domain-Only URL Extraction

### Results

| Metric | Before | After | Improvement |
|--------|--------|-------|-------------|
| Turn 1 Detection | 0% | 100% | +100% ✅ |
| UPI False Positives | 50% | 0% | -50% ✅ |
| URL Duplicates | 2x | 1x | -50% ✅ |
| Domain-Only URLs | 0% | 100% | +100% ✅ |
| **Overall Score** | 85-87% | **92-95%** | **+5-8%** ✅ |

---

## 🔄 How to Save Test Results

### Live Test
```bash
# Run test and save to live-tests folder
curl -X POST https://your-ngrok-url/api/honeypot/ ... > ../test-results/live-tests/test_YYYYMMDD_HHMMSS.json
```

### Analysis Report
```bash
# Save markdown analysis to analysis-reports folder
# Name format: FEATURE_OR_FIX_YYYYMMDD.md
```

### JSON Results
```bash
# Save structured data to json-results folder
# Name format: improvement_results_YYYYMMDD_HHMMSS.json
```

---

## 📈 Test Coverage

| Category | Tests | Status |
|----------|-------|--------|
| **Scam Detection** | 15 scenarios | ✅ 100% |
| **Intelligence Extraction** | All data types | ✅ 100% |
| **False Positive Prevention** | 5 scenarios | ✅ 0% FP |
| **Engagement Quality** | Duration, messages | ✅ Pass |
| **Response Structure** | All fields | ✅ Pass |
| **Domain URL Extraction** | 26 TLDs | ✅ Pass |
| **UPI Filtering** | Generic phrases | ✅ Pass |

---

## 🎯 Quality Metrics

### Performance
- **Response Time:** <15 seconds ✅
- **Scam Detection:** 95-100% ✅
- **Intelligence Extraction:** 90-100% ✅
- **False Positive Rate:** <1% ✅

### Data Quality
- **Field Overlap:** 0% ✅
- **URL Deduplication:** 100% ✅
- **UPI Validity:** 99% ✅
- **Phone Format:** 100% ✅

---

## 📝 Naming Conventions

### Files
- **Format:** `TYPE_DESCRIPTION_YYYYMMDD.ext`
- **Examples:**
  - `DOMAIN_URL_EXTRACTION_20260220.md`
  - `improvement_results_20260220_183922.json`
  - `live_test_20260220_190000.json`

### Types
- `live_test_` - Live API test outputs
- `analysis_` - Analysis reports
- `fix_` - Fix documentation
- `feature_` - Feature documentation
- `improvement_` - Improvement results

---

## 🔍 Finding Test Results

### By Date
```bash
# All tests from 2026-02-20
test-results/*/*20260220*
```

### By Type
```bash
# All analysis reports
test-results/analysis-reports/*.md

# All JSON results
test-results/json-results/*.json
```

### By Feature
```bash
# UPI-related tests
test-results/analysis-reports/*UPI*

# URL-related tests
test-results/analysis-reports/*URL*
```

---

## 📊 Archive Policy

### Retention
- **Recent tests (7 days):** Keep all
- **Weekly tests (30 days):** Keep best/worst/average
- **Monthly tests (90 days):** Keep summary only
- **Older:** Archive to `archive/test-results/`

### Cleanup
- Remove duplicate runs
- Remove incomplete tests
- Consolidate similar tests

---

**Maintained By:** QA Team  
**Last Updated:** 2026-02-20  
**Total Reports:** 6 analysis, 2 JSON  
**Storage Used:** ~500 KB
