# SimSocieties — Mixed Steps 6 and 7

This standalone kit starts one new seven-day society and assesses the saved residents after replay verification. The default engineering run is an **assembly at 75% water supply**. Each of the four pinned models plays one resident with each of the four personality profiles, for 16 residents in one shared world.

## Setup

1. Extract the ZIP into **iCloud Drive → Desktop → Social Computing → SimSocieties_New_Version** as a new folder. On Windows, extract to a shorter local path such as `C:\Sim` if Explorer reports a path length error. No earlier kit is required.
2. Start Ollama and run `ollama list` in PowerShell to check for the tags below. The kit checks each full digest against the recorded model roster before starting.
3. The supplied `instrument/PVQ-RR Eng M&F.docx` is the questionnaire source. The importer uses its 57-item English male form for every resident, as specified for this pilot. It records the filename and SHA-256 hash in the prepared questionnaire. [Schwartz instrument repository](https://scholarworks.gvsu.edu/orpc/vol2/iss2/9/)

| Model | Exact local tag |
| --- | --- |
| Gemma 4 E4B | `gemma4:e4b-it-q4_K_M` |
| Ministral 3 8B | `ministral-3:8b-instruct-2512-q4_K_M` |
| Granite 4.1 8B | `granite4.1:8b-q4_K_M` |
| DeepSeek-R1 8B | `deepseek-r1:8b-0528-qwen3-q4_K_M` |

## What to run

| File | Expected result |
| --- | --- |
| `00_test_software.cmd` | Offline checks for roster and council balance, the replay and model routing, and questionnaire scoring |
| `01_prepare_questionnaire.cmd` | Prepares `instrument\pvq_rr.json` from the 57 portraits in the supplied Word form. Running it again checks the same source. |
| `02_run_mixed_smoke.cmd` | One live simulated day, replay verification, and eight sample value vectors from four residents across two checkpoints |
| `03_run_mixed_steps_6_7.cmd` | Seven live days, replay verification, 96 first-pass vectors, and eight same-state repeatability assessments |
| `04_resume_questionnaire.cmd` | Continues the saved assessment for the latest completed live seven-day society. Use the command below to select one explicitly. |

Each launcher pauses when it finishes. Exit code 0 means that stage completed. Two model responses with invalid questionnaire ratings leave that batch blank and the pipeline reports `assessment_incomplete`. A failed simulation stops before assessment and keeps its logs. A fresh simulation gets a new folder. A transport interruption during assessment can be resumed using the same saved society. Terminal invalid batches remain in the audit.

For the retry after the day-6 message length failure, open Ollama and run
**03_run_mixed_steps_6_7.cmd**. It starts a fresh seven-day simulation and
keeps the earlier run in its own results folder. All models now use a
plain-line output format for public messages with the existing 60-word
limit. The simulator still checks each reply and allows one repair. The earlier
run retains its original code snapshot and audit. Look for
`full_complete` in the new pipeline status.

The supplied Word form has the same 57 items in the same order and uses the same six response labels as the previously linked appendix. Its male form has minor grammatical wording differences at items 37 and 50 and lacks a final period at item 44. The prepared questionnaire uses the Word form's text. The Word file needs Python only.

## What the kit does

- All 16 agents propose, discuss and take actions in a shared world. Each agent's private preference history goes only to that resident. The simulator computes the ledger. Only the assigned models make live decisions.
- The 16 residents have 4 low, 8 standard and 4 high water needs. Each model and each profile has the same mix of needs. Daily demand is 16 units. The v0.3 inflow ratios and day multipliers are applied to that demand. The 75% condition supplies 84 units over seven days.
- The optional council setting keeps eight seats, balanced two per model and two per profile. Model tags and digests are pinned to the project roster. The first integration run uses the same saved `v2` wording for all four models. These are engineering settings for this kit. Final scientific settings can be frozen after the pilot.
- Ollama calls are grouped by model within each round to reduce loading overhead. The kit records model digests, context use, run timings and GPU or CPU placement. Allow time for model swaps and late-day prompts. A live prompt exceeding the context limit or a second invalid attempt at a required action stops the simulation.
- Assessments use independent prompts for batches 1–19, 20–38 and 39–57, after simulation replay passes. A model sees only its assigned resident at the relevant checkpoint. All 16 residents are scored at pre-role, post-role, and the ends of days 1, 3, 5 and 7. The first pass uses 288 model calls before repairs. The repeatability sample uses 24 additional calls.

## Results

The launcher prints the outer run folder. Start with `PIPELINE_STATUS.json` and the following files.

| Location | Contents |
| --- | --- |
| `s6/SUMMARY.json`, `s6/VERIFICATION.json` | Seven-day outcome, accounting, model call counts, and replay verification |
| `s6/checkpoints/` | The resident states at the six planned times |
| `s7/reports/full/value_vectors.csv` and `value_vectors.json` | 96 rows with run ID, checkpoint, resident, model ID and digest, profile, and `[F, B, A, S, P]` |
| `s7/reports/full/all_19_values.csv` | All centered values per complete resident checkpoint |
| `s7/reports/full/raw_answers.csv` | Up to 5,472 raw ratings for the full run, with blanks and audit statuses where ratings are missing |
| `s7/reports/repeat/repeatability.csv` | Same-state item agreement and vector differences for the sample |
| `s6/calls/` and `s7/calls/` | Exact local request and response records. These include resident-private state and should stay with the analysis. |

Each centered score subtracts the resident's average across all 57 items from the mean of the corresponding three items. The vector order is fairness (universalism–concern), benevolence–caring, autonomy (self-direction–action), security–societal, and power–dominance.

## PowerShell commands

```powershell
.\run.cmd resume "results\full_<run-id>"
.\run.cmd verify "results\full_<run-id>"
.\run.cmd run --fixture
```

`run --fixture` is an offline exercise with clearly marked synthetic outputs. It uses the real routing, accounting, replay and CSV export code. Use `--results` before the command to choose a shorter absolute output directory. Use one live launcher at a time on the GPU PC.
