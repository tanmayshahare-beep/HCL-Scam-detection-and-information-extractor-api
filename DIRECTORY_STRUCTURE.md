# 📁 Honeypot API - Project Directory Structure

**Last Updated:** 2026-02-20  
**Version:** 2.1

---

## 🗂️ Directory Structure

```
honeypot-api-project/
│
├── 📄 README.md                          # Main project documentation
├── 📄 requirements.txt                   # Python dependencies
├── 📄 .env.example                       # Environment variables template
├── 📄 .gitignore                         # Git ignore rules
│
├── 🚀 api/                               # MAIN API SERVER (Production)
│   ├── main.py                           # Primary entry point
│   ├── core/                             # Core configuration & security
│   ├── models/                           # Pydantic schemas
│   ├── routes/                           # API routes
│   ├── services/                         # Business logic services
│   └── utils/                            # Utility functions
│
├── 🧠 intelligence_graph/                # Graph-based intelligence engine
│   ├── graph_engine.py                   # Core graph logic
│   ├── dataset_integration.py            # Cybercrime dataset integration
│   ├── transcript_analysis.py            # Scam transcript analysis
│   └── ollama_agent.py                   # Ollama integration
│
├── 📡 sms_gateway.py                     # SMS webhook integration
├── 📧 email_responder.py                 # Email monitoring & response
├── 📨 msg91_gateway.py                   # MSG91 SMS gateway (India)
│
├── 🗄️ backups/                           # BACKUP & ARCHIVE
│   └── old_main_versions/                # Historical API versions (22 files)
│
├── 📊 test-results/                      # TEST RESULTS & ANALYSIS
│   ├── live-tests/                       # Live test run outputs
│   ├── analysis-reports/                 # Markdown analysis reports
│   │   ├── DOMAIN_URL_EXTRACTION.md
│   │   ├── FIXES_APPLIED.md
│   │   ├── UPI_FILTER_FIX.md
│   │   ├── OLLAMA_ENHANCED_ANALYSIS.md
│   │   └── *.md (other reports)
│   └── json-results/                     # JSON test results
│       └── improvement_results_*.json
│
├── 🧪 tests/                             # TEST SCRIPTS & TOOLS
│   ├── interactive_chat.py               # Interactive testing
│   ├── evaluation_simulator.py           # Evaluation simulation
│   ├── check_mongodb_status.py           # MongoDB checker
│   └── *.py (other test scripts)
│
├── 🌐 web-interfaces/                    # WEB INTERFACES
│   ├── scammer_verifier.html             # Scammer verification UI
│   └── honeypot_tester.html              # API testing interface
│
├── 🛠️ bin/                               # EXECUTABLE SCRIPTS
│   ├── start_api_only.bat
│   ├── start_api_with_ngrok.bat
│   ├── start_chat.bat
│   ├── start_email_responder.bat
│   ├── start_msg91_gateway.bat
│   └── *.bat (other batch files)
│
├── 📚 docs/                              # DOCUMENTATION
│   ├── README.md                         # Docs index
│   ├── QUICK_START.md                    # Quick start guide
│   ├── COMPLETE_FEATURE_DOCUMENTATION.md # Full feature docs
│   ├── MSG91_SETUP.md                    # MSG91 integration guide
│   ├── SMS_GATEWAY_SETUP.md              # SMS gateway setup
│   └── *.md (other documentation)
│
├── ⚙️ config/                            # CONFIGURATION
│   └── examples/                         # Config examples
│
├── 📁 extracted_data/                    # EXTRACTED INTELLIGENCE (CSV)
│   ├── scammer_XXXXXXX/                  # Per-scammer data
│   └── consolidated_*.csv                # Consolidated reports
│
├── 📁 data_storage_backup/               # DATA BACKUPS
│
├── 📁 logs/                              # LOG FILES
│
├── 📁 archive/                           # ARCHIVED DATA
│   └── Dataset_CyberCrime_Sean.csv       # Cybercrime dataset
│
├── 📁 minimal_api/                       # LIGHTWEIGHT API VERSION
│   └── *.py (minimal deployment files)
│
└── 📁 ok/                                # MISCELLANEOUS
    └── (temporary/test files)
```

---

## 📋 Directory Descriptions

### Core Application

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| **`api/`** | Main production API server | `main.py` (2800+ lines) |
| **`api/core/`** | Configuration, security | `config.py`, `security.py` |
| **`api/models/`** | Data schemas | `schemas.py` (Pydantic) |
| **`api/routes/`** | API endpoints | `intelligence_graph_routes.py` |
| **`api/services/`** | Business logic | `agent.py`, `scam_detector.py`, `ollama_client.py` |
| **`api/utils/`** | Utilities | `enhanced_extractor.py`, `mongo_utils.py` |
| **`intelligence_graph/`** | Graph intelligence | `graph_engine.py` |

### Integration Layer

| File | Purpose | Status |
|------|---------|--------|
| **`sms_gateway.py`** | SMS webhook handler | ✅ Production |
| **`email_responder.py`** | Email monitoring | ✅ Production |
| **`msg91_gateway.py`** | MSG91 integration (India) | ✅ Production |

### Testing & Validation

| Directory | Purpose | Contents |
|-----------|---------|----------|
| **`tests/`** | Test scripts | Python test tools, simulators |
| **`test-results/`** | Test outputs | Reports, JSON results |
| **`test-results/live-tests/`** | Live test runs | Real API test outputs |
| **`test-results/analysis-reports/`** | Analysis docs | Markdown reports |
| **`test-results/json-results/`** | JSON data | Structured test data |

### Documentation

| Directory | Purpose | Key Documents |
|-----------|---------|---------------|
| **`docs/`** | Project documentation | 24+ markdown files |
| **`docs/README.md`** | Documentation index | Links to all docs |
| **`docs/QUICK_START.md`** | Quick start guide | How to get started |
| **`docs/COMPLETE_FEATURE_DOCUMENTATION.md`** | Full features | Comprehensive guide |

### Backup & Archive

| Directory | Purpose | Contents |
|-----------|---------|----------|
| **`backups/old_main_versions/`** | Historical code | 22 old main.py versions |
| **`data_storage_backup/`** | Data backups | Historical data |
| **`archive/`** | Archived data | Cybercrime dataset |

### Utilities & Tools

| Directory | Purpose | Contents |
|-----------|---------|----------|
| **`bin/`** | Executable scripts | 8 batch files for quick start |
| **`web-interfaces/`** | Web UIs | HTML testing interfaces |
| **`config/examples/`** | Config templates | Example configurations |

### Data Storage

| Directory | Purpose | Format |
|-----------|---------|--------|
| **`extracted_data/`** | Extracted intelligence | CSV files |
| **`logs/`** | System logs | Log files |
| **`minimal_api/`** | Lightweight deployment | Python files |

---

## 🚀 Quick Start Commands

### Start API Server
```bash
# Using batch file (Windows)
bin\start_api_only.bat

# Or manually
cd api
python main.py
```

### Start with Ngrok (Public URL)
```bash
bin\start_api_with_ngrok.bat
```

### Run Tests
```bash
cd tests
python interactive_chat.py
python evaluation_simulator.py
```

### Check MongoDB
```bash
cd tests
python check_mongodb_status.py
```

---

## 📊 File Organization Summary

| Category | Count | Location |
|----------|-------|----------|
| **Production Code** | ~50 files | `api/`, `intelligence_graph/` |
| **Test Scripts** | ~15 files | `tests/` |
| **Documentation** | ~24 files | `docs/` |
| **Test Reports** | ~10 files | `test-results/analysis-reports/` |
| **Backup Versions** | 22 files | `backups/old_main_versions/` |
| **Batch Scripts** | 8 files | `bin/` |
| **Web Interfaces** | 2 files | `web-interfaces/` |

---

## 🔧 Recent Changes (2026-02-20)

### Organized Structure
- ✅ Moved old main versions to `backups/old_main_versions/`
- ✅ Organized test results into `test-results/` subdirectories
- ✅ Moved batch scripts to `bin/`
- ✅ Moved HTML interfaces to `web-interfaces/`
- ✅ Cleaned up root directory

### Key Reports Added
- `test-results/analysis-reports/FIXES_APPLIED.md` - Recent fixes documentation
- `test-results/analysis-reports/DOMAIN_URL_EXTRACTION.md` - URL extraction feature
- `test-results/analysis-reports/UPI_FILTER_FIX.md` - UPI false positive fix
- `test-results/analysis-reports/OLLAMA_ENHANCED_ANALYSIS.md` - Ollama analysis

---

## 📝 Best Practices

### For Developers
1. **Production code** goes in `api/` or `intelligence_graph/`
2. **Test scripts** go in `tests/`
3. **Test results** go in `test-results/`
4. **Documentation** goes in `docs/`
5. **Old versions** go in `backups/`

### For Testing
1. Run tests from `tests/` directory
2. Save results to `test-results/live-tests/`
3. Save analysis to `test-results/analysis-reports/`
4. Save JSON data to `test-results/json-results/`

### For Deployment
1. Use `api/main.py` for production
2. Use `minimal_api/` for lightweight deployment
3. Use `bin/*.bat` for quick starts
4. Configure via `.env` file (not committed)

---

## 🎯 Project Health

| Metric | Status |
|--------|--------|
| **Root Directory Files** | Clean (15 files) |
| **Organized Subdirectories** | 18 |
| **Backup Files Archived** | 22 old versions |
| **Test Results Organized** | ✅ Yes |
| **Documentation Accessible** | ✅ Yes |

---

**Maintained By:** Development Team  
**Last Review:** 2026-02-20  
**Next Review:** Before each major release
