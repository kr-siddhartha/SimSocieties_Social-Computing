# Step 3 local model report

Status: **software_checks_passed_not_gpu_tested**
Mode: `verify_finish`
Started (UTC): 2026-11-12T13:15:36.002457+00:00

Saved model attempts: 0; valid attempts: 0; repair attempts: 0.

This is engineering evidence only. It does not validate personality prompts, psychological measurement, human similarity, or governance conclusions.
A bounded synthetic context test does not establish complete seven-day full-history feasibility.

## Notes

- Offline software tests use synthetic server replies. They do not download models, connect to Ollama, or run GPU inference.

## Files

- `calls/`: exact requests, raw model replies, validation and per-call runtime state.
- `call_metrics.csv`: token counts, durations and validation results.
- `gpu_samples.csv`: periodic GPU measurements when available.
- `metadata.json`: hardware, software, model digest and model details.
- `source_snapshot/`: exact source used for this run.
- `status.json`: completion/failure/interruption state.
