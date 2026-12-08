# Replacement candidate comparison

The technical results describe local actions and constructed history checks. The personality results describe behaviour on the listed v3 tasks.

| Candidate | Step 3 | Full history input | Step 4 interface |
|---|---|---:|---|
| OLMo 3 7B Instruct | failed | pending | Excluded from Step 4 |
| Apertus 8B Instruct 2509 | technical_ready | 62018 | eligible_for_short_screen |
| SmolLM3 3B | technical_ready | 58554 | eligible_for_short_screen |
| DeepSeek-R1-0528-Qwen3-8B | technical_ready | 59825 | eligible_for_short_screen |

- OLMo 3 7B Instruct: history_day7_audit failed after its one permitted repair: begin_marker is incorrect or abbreviated. Copy the complete begin_marker string from its original record in world.public_history exactly.

## Shared development screen

Run: bridge_20261120T182818Z_4d5b07 (completed).

| Candidate | Wording | Decisions | Time supported | Approval supported | Factual errors | Control errors |
|---|---|---:|---:|---:|---:|---:|
| Apertus 8B Instruct 2509 | clarified | 432/432 | 0/2 | 1/2 | 8/48 | 6/32 |
| Apertus 8B Instruct 2509 | original | 432/432 | 0/2 | 0/2 | 11/48 | 9/32 |
| Apertus 8B Instruct 2509 | v2 | 432/432 | 0/2 | 1/2 | 12/48 | 10/32 |
| SmolLM3 3B | clarified | 432/432 | 0/2 | 0/2 | 4/48 | 2/32 |
| SmolLM3 3B | original | 432/432 | 0/2 | 0/2 | 1/48 | 4/32 |
| SmolLM3 3B | v2 | 432/432 | 0/2 | 0/2 | 0/48 | 3/32 |
| DeepSeek-R1-0528-Qwen3-8B | clarified | 432/432 | 2/2 | 0/2 | 6/48 | 9/32 |
| DeepSeek-R1-0528-Qwen3-8B | original | 432/432 | 1/2 | 0/2 | 0/48 | 3/32 |
| DeepSeek-R1-0528-Qwen3-8B | v2 | 432/432 | 1/2 | 1/2 | 1/48 | 7/32 |

[Full results](step4/bridge_20261120T182818Z_4d5b07/REPORT.md)


## Fresh confirmation

Run: confirmation_20261120T184251Z_fca6ce (completed).

| Candidate | Wording | Decisions | Time supported | Approval supported | Factual errors | Control errors |
|---|---|---:|---:|---:|---:|---:|
| Apertus 8B Instruct 2509 | No results in this stage | — | — | — | — | — |
| SmolLM3 3B | No results in this stage | — | — | — | — | — |
| DeepSeek-R1-0528-Qwen3-8B | v2 | 9288/9288 | 5/6 | 5/6 | 35/432 | 74/288 |

[Full results](step4/confirmation_20261120T184251Z_fca6ce/REPORT.md)


Review both traits, the size and uncertainty of the effects, factual and control errors, and full-history readiness. A short screen is exploratory.
