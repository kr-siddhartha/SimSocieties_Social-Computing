# Live world report

Status: **technically_incomplete**

Government: single_ruler; supply ratio: 0.75; completed days: 0/7.

Accepted actions: 20; failed attempts: 0.

Whole-run accounting error: 0 units. Maximum daily error: 0 units (limit 1e-8).

Purpose: step6_live_engineering_only_provisional_dispositions.

See daily_totals.csv for totals; day_XX.json for resident calculations; public_events.jsonl for public stages; actions_ANALYST.jsonl for raw decisions, repairs and private ballot audit. Checkpoints and ANALYST files contain private choices and must never be passed wholesale to a resident.

Failure: ModelError: Ollama /api/chat HTTP 500: {"error":"llama-server reported out-of-memory during startup: cudaMalloc failed: out of memory\nggml_backend_buft_alloc_buffer_n_default: failed to allocate CUDA0 buffer of size 6710886400\nllama_init_from_model: failed to initialize the context: failed to allocate buffer for kv cache"} (day=1, stage=reply)

Earlier complete days are retained. No fallback action or policy was inserted.
