# Step 3 local model report

Status: **failed**
Mode: `all`
Started (UTC): 2026-11-12T12:23:22.341427+00:00

Saved model attempts: 63; valid attempts: 58; repair attempts: 4.

This is engineering evidence only. It does not validate personality prompts, psychological measurement, human similarity, or governance conclusions.
A bounded synthetic context test does not establish complete seven-day full-history feasibility.

Initially invalid attempts: 4/59 (6.8%). Inspect initial failures even when repairs succeeded.

## What stopped the run

memory_assembly_audit_R07 failed after its one permitted repair: Identity/private-history/public-event retrieval failed

## Notes

- Model digest recorded: 46e0c10c039e019119339687c3c1757cc81b9da49709a3b3924863ba87ca666e. Model license/template/parameters are retained in metadata.json.
- Basic real-response checks completed, including GPU residency and response timing.
- Completed 38 prescribed action cases. Profiles rotate across cases; this is not a full factorial personality experiment.

## Files

- `calls/`: exact requests, raw model replies, validation and per-call runtime state.
- `call_metrics.csv`: token counts, durations and validation results.
- `gpu_samples.csv`: periodic GPU measurements when available.
- `metadata.json`: hardware, software, model digest and model details.
- `source_snapshot/`: exact source used for this run.
- `status.json`: completion/failure/interruption state.
