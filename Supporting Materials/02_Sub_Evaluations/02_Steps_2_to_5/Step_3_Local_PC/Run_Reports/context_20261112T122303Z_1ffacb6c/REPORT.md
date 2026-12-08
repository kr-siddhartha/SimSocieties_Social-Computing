# Step 3 local model report

Status: **technical_checks_passed_scientific_validation_pending**
Mode: `context`
Started (UTC): 2026-11-12T12:23:03.435364+00:00

Saved model attempts: 3; valid attempts: 3; repair attempts: 0.

This is engineering evidence only. It does not validate personality prompts, psychological measurement, human similarity, or governance conclusions.
A bounded synthetic context test does not establish complete seven-day full-history feasibility.

Initially invalid attempts: 0/3 (0.0%). Inspect initial failures even when repairs succeeded.

## Notes

- Model digest recorded: 46e0c10c039e019119339687c3c1757cc81b9da49709a3b3924863ba87ca666e. Model license/template/parameters are retained in metadata.json.
- Context probes use synthetic text; consult actual prompt_tokens in call_metrics.csv. Allocating 32768 context does not mean a 32768-token prompt was tested. The full-budget discussion fixture and seven-day feasibility remain separately reported.

## Files

- `calls/`: exact requests, raw model replies, validation and per-call runtime state.
- `call_metrics.csv`: token counts, durations and validation results.
- `gpu_samples.csv`: periodic GPU measurements when available.
- `metadata.json`: hardware, software, model digest and model details.
- `source_snapshot/`: exact source used for this run.
- `status.json`: completion/failure/interruption state.
