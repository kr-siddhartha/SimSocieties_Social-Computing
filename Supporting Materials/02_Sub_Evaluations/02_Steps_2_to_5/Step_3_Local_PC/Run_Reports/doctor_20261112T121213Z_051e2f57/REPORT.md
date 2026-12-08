# Step 3 local model report

Status: **failed**
Mode: `doctor`
Started (UTC): 2026-11-12T12:12:13.421325+00:00

Saved model attempts: 0; valid attempts: 0; repair attempts: 0.

This is engineering evidence only. It does not validate personality prompts, psychological measurement, human similarity, or governance conclusions.
A bounded synthetic context test does not establish complete seven-day full-history feasibility.

## What stopped the run

Model is not downloaded. Run 02_download_model.cmd, then repeat 01_check_setup.cmd. Required model: llama3.1:8b-instruct-q4_K_M

## Notes


## Files

- `calls/`: exact requests, raw model replies, validation and per-call runtime state.
- `call_metrics.csv`: token counts, durations and validation results.
- `gpu_samples.csv`: periodic GPU measurements when available.
- `metadata.json`: hardware, software, model digest and model details.
- `source_snapshot/`: exact source used for this run.
- `status.json`: completion/failure/interruption state.
