# SimSocieties Step 6 — Persistent model residents

Use this kit to verify that local model residents can discuss policies, vote and act over multiple rounds of the reviewed v0.3 water world. The default live run uses Gemma 4 E4B Instruct for all 24 residents in the assembly at 75% supply. Each resident has a stable identity, need, assigned disposition, office and history. The checked-in water and governance engine validates their actions.

## Run on the Windows GPU PC

1. Extract the ZIP to a short local path, such as `C:\Sim`, and open the extracted `Step_6_Persistent_Agents` folder. The reviewed rulebook and the code needed to run are included.
2. Make sure Python 3.10 or newer is installed and the Ollama app is running. Open PowerShell and run `ollama list`. If the exact Gemma tag is missing, run:

   ```powershell
   ollama pull gemma4:e4b-it-q4_K_M
   ```

3. Double-click these files in order and wait for each exit code to show **0** before moving on. The terminal stays open at the end.

| File | Work performed | Pass signal |
| --- | --- | --- |
| `01_test_software.cmd` | Runs the Step 5 regression suite and Step 6 tests using offline responses. | `OK` |
| `02_run_live_smoke.cmd` | Checks that the local runtime rejects oversized input and asks Gemma for nine real responses using scripted world states. Covers proposals, replies, first votes, runoff, ruler selection, transfers and a Day 2 history. | `live_smoke_complete` |
| `03_run_two_day_test.cmd` | Runs the full 24-person assembly for the first two days. Real model responses determine the observed history. The forecast still covers all seven days. | `live_engineering_complete`, with 2 completed days |
| `04_run_full_week.cmd` | Runs a new assembly from Day 1 through Day 7 at 75% supply. May take substantially longer as history grows. | `live_engineering_complete`, with 7 completed days |
| `05_verify_latest_live_run.cmd` | Replays the latest completed live run from its saved actions and verifies its model requests, replies, water ledger and checkpoints. Uses no model calls. | `Verified 7 days …` after a completed full week |

You can run launcher 05 after the two-day test as well. Use the printed results path to check that it selected the intended run. Each execution writes a timestamped folder under `results`.

## Read the results

| File | What to check |
| --- | --- |
| `STATUS.json` and `REPORT.md` | Completion, requested versus completed days, validated actions, failed attempts and conservation error. `technically_incomplete` and `running` require inspection. |
| `MODEL_RUN.json` | Exact model tag, digest, Ollama version, context, renderer, sampling and whether the installed digest matches the Step 3 record. A different digest is recorded as this run's engineering revision. |
| `MODEL_CALL_SUMMARY.json` | Calls and repairs, elapsed call time, placement and maximum prompt tokens per day. Compare measured prompt sizes and memory on Days 1 and 7. Ollama CPU/GPU residency is an allocation measurement. NVIDIA samples, when available, are taken at the start and end. |
| `daily_totals.csv` and `day_*.json` | Chosen packages, consumption, reserve, shortfall, individual transfers and water accounting. Absolute error should be at most `1e-8` units. |
| `public_events.jsonl` | Displayed proposals and replies, official decisions, authorized aggregate tallies and water outcomes. |
| `calls`, `actions_ANALYST.jsonl`, and `model_calls_ANALYST.jsonl` | Exact compressed API requests, response bodies, runtime metadata and the engine's accepted/rejected decisions. These files contain resident-private information. |
| `checkpoints` | Pre-role, post-role and scheduled Day 1, 3, 5 and 7 state copies for Step 7, when those days are completed. |
| `STEP6_VERIFICATION.json` | Saved replay result from launcher 05 or the explicit verify command. |

The same public snapshot goes to everyone in a stage. A resident receives only its own individual ballot records. Authorized aggregate tallies remain public under v0.3. In the single-ruler setting the tally of one makes the ruler's first preference inferable. Public events are rendered with a compact, deterministic layout. All public messages and daily event stages are carried forward. Ledger quantities shown in the prompt are rounded for readability, while the active resident's legal limits and the saved accounting use full precision. The verifier reconstructs the exact prompts from saved state and decisions.

## If a run stops

- For a failure before the first day, open `STEP6_ERROR.json` or `overflow_probe_result.json`. Start Ollama and check `ollama list` if localhost is unreachable. A smoke test gives the quickest live diagnosis after a setup fix.
- For an invalid model action, the engine asks once for a correction from the same snapshot. A second invalid reply marks the run incomplete. See `REPORT.md`, `failure_traceback.txt` and the last records in `model_calls_ANALYST.jsonl`.
- For a context or runtime error, keep the failed folder. The engine has no fallback action. Increase the configured context only if the model and the PC can support it, then run a new smoke test and start a new trajectory from Day 1. The kit preserves earlier outputs and does not resume a partially completed trajectory.
- If the renderer reaches Day 7 successfully, retain the complete seven-day run and verification receipt as Step 6 engineering evidence. The disposition prompts remain provisional. Step 7 adds assessment and Step 8 runs the matched three-government pilot.

## Optional commands from the kit folder

Run these in PowerShell. Use the real digest printed in `MODEL_RUN.json` when reproducing a specific installed revision.

```powershell
.\run.cmd fixture --days 2
.\run.cmd smoke --model qwen --context 65536
.\run.cmd live --days 2 --model qwen --government council
.\run.cmd live --days 7 --context 98304
.\run.cmd verify "results\<your-completed-run-folder>"
```

The alternate Qwen tag is `qwen3.5:9b-q4_K_M`. The `--expected-digest` option rejects a different installed revision. The fixture command exercises the full call interface with deterministic, synthetic replies and token metrics, so its runtime numbers have no performance meaning. All live defaults are in `model_settings.json`. Ollama’s chat API supplies structured model outputs and runtime counts. [Ollama chat API](https://docs.ollama.com/api/chat)
