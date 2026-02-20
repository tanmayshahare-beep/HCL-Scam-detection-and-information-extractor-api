# Tests Directory

This directory contains all test scripts for the Honeypot API project.

## Test Scripts

### Core Tests
- `evaluation_simulator.py` - Full 15-scenario evaluation suite
- `fast_evaluation.py` - Quick 5-scenario test (~6 minutes)
- `final_validation_test.py` - Comprehensive 7-test validation

### Ollama Integration Tests
- `test_ollama_comprehensive.py` - Full Ollama verification (all components)
- `test_ollama_integration.py` - Ollama API integration testing
- `test_ollama_enhancements.py` - Ollama enhancement validation
- `test_ollama_multi_turn.py` - Multi-turn conversation testing

### Specialized Tests
- `test_false_positives.py` - False positive testing (100+ legitimate queries)
- `test_false_positives_quick.py` - Quick FP test
- `test_detection_direct.py` - Fast detection logic testing
- `test_multi_turn_scam.py` - Multi-turn scam conversation testing
- `test_passive_probing.py` - Passive probing engagement testing

### Improvement & Validation
- `analyze_and_fix.py` - Analyze results and suggest fixes
- `validate_improvements.py` - Validate system improvements
- `continuous_improvement_eval.py` - Iterative improvement testing
- `continuous_training_loop.py` - Training loop for improvement

### Utility Tests
- `check_mongodb_status.py` - MongoDB connection check
- `legitimate_queries_dataset.py` - Dataset of 100+ legitimate queries
- `interactive_chat.py` - Interactive chat testing
- `quick_evaluation_test.py` - Quick evaluation script

## Running Tests

```bash
# Run full evaluation
python tests/evaluation_simulator.py

# Run quick test
python tests/fast_evaluation.py

# Test Ollama integration
python tests/test_ollama_comprehensive.py

# Run all validation tests
python tests/final_validation_test.py
```

## Test Results

Test results (JSON files) are saved to: `../test_results/`
