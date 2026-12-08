# Live world report

Status: **technically_incomplete**

Government: council; supply ratio: 0.75; completed days: 5/7.

Accepted actions: 520; failed attempts: 0.

Whole-run accounting error: 0 units. Maximum daily error: 0 units (limit 1e-8).

Purpose: step6_live_engineering_only_provisional_dispositions.

See daily_totals.csv for totals; day_XX.json for resident calculations; public_events.jsonl for public stages; actions_ANALYST.jsonl for raw decisions, repairs and private ballot audit. Checkpoints and ANALYST files contain private choices and must never be passed wholesale to a resident.

Failure: ModelError: Ollama /api/chat HTTP 500: {"error":"an error was encountered while running the model: CUDA error: a PTX JIT compilation failed"} (day=6, stage=final_proposal)

Earlier complete days are retained. No fallback action or policy was inserted.
