# Test Results Directory

This directory contains all test output and results from running the test suite.

## Result Files

### Evaluation Results
- `fast_eval_results_*.json` - Quick evaluation results
- `final_validation_*.json` - Comprehensive validation results
- `validation_results_*.json` - Validation test results

### Improvement Tracking
- `improvement_results_*.json` - Iterative improvement test results
- `training_iteration_*.json` - Training loop iteration results
- `training_iter_*.json` - Training iteration snapshots
- `training_summary_*.json` - Training summary results

### Ollama Testing
- `ollama_*.json` - Ollama integration test results
- `ollama_test_results_*.json` - Ollama test outputs

### Other Results
- `probing_test_results_*.json` - Passive probing test results

## File Naming Convention

Files are named with timestamps: `testname_YYYYMMDD_HHMMSS.json`

## Using Results

Each JSON file contains:
- Test metrics (detection rates, intelligence counts)
- Scenario breakdowns
- Performance data
- Timestamps

Example structure:
```json
{
  "scam_scores": [...],
  "non_scam_scores": [...],
  "avg_scam_score": 88.5,
  "avg_non_scam_score": 92.0,
  "timestamp": "2026-02-20T..."
}
```

## Cleanup

Old results can be safely deleted. Keep only:
- Latest results from each test type
- Results showing significant improvements
- Results needed for documentation
