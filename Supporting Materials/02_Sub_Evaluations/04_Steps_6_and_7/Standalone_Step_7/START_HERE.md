# SimSocieties Step 7 — Resident value measurement

This kit uses the existing verified seven-day Gemma run and its six saved checkpoints. Step 6 files are read only. Questionnaire answers never feed back into the simulation. The assessment uses the model revision recorded in the source run, with the original disposition wording from that run's resolved configuration.

## Prepare and run

1. Extract the ZIP and place `Step_7_Value_Measurement` in your **SimSocieties_New_Version** project folder, beside `SimSocieties_Step_6`. The launchers also look in the known iCloud Desktop project if the kit is elsewhere.
2. Double-click `00_test_scoring.cmd` to test the software without Ollama.
3. Download the linked published English form and save the PDF as `instrument\PVQ-RR_English.pdf`. It contains **Appendix 1, PVQ-RR Male (10/2013)** on printed pages 86–87. The pilot uses that published portrait wording for all residents. [Download the published PDF](https://kwansei.repo.nii.ac.jp/record/27443/files/6.pdf) · [Schwartz questionnaire repository](https://scholarworks.gvsu.edu/orpc/vol2/iss2/9/)
4. Double-click `01_prepare_questionnaire.cmd`. If it reports that pypdf is missing, run `.\run.cmd install` in PowerShell in the kit folder and then retry. Open `instrument\pvq_rr.json` and compare the imported portraits 1–57 against Appendix 1 before using them. The source uses pronouns in the portraits. Keep the source form fixed across the pilot.
5. Start Ollama. Double-click each remaining launcher in order.

| Launcher | What it does | Expected result |
| --- | --- | --- |
| `02_run_gemma_pilot.cmd` | Assesses one resident per profile, at the post-role and Day 7 checkpoints | 24 calls before repair and 8 vectors |
| `03_check_repeatability.cmd` | Reassesses the same eight resident states with a separate seed stream indexed by replicate | 24 more calls and `repeatability.csv` |
| `04_assess_full_run.cmd` | Assesses 24 residents at all six checkpoints, including the 8 pilot profiles | 144 vectors and 8,208 ratings. Reuses the pilot's 24 first-pass batches, so 408 new calls before repair if the pilot passed |

Review the pilot before the full run. All 8 profiles should be scorable, and the Day 7 prompts should fit the runtime context. See `summary.json` and `batch_status.csv`. Compare the five score differences and item agreement in the repeat report. A flat response profile is flagged for inspection. The repeat check has no automatic scientific cutoff.

If PDF extraction fails, put the 57 portraits from Appendix 1 in a UTF-8 text file, one item per line with its original number and period. Join wrapped lines and omit boxes, headings, and instructions. Then run `.\run.cmd prepare instrument\PVQ-RR_English.txt`. Keep the two versions of the questionnaire, English for agents and German in the human reference, documented for later interpretation.

## Results

Results are written into `results\<Step-6-run-id>\reports\pilot`, `repeat`, and `full`. These folder names correspond to the launchers above. Keep the manifest with the reports.

| File | Contents |
| --- | --- |
| `value_vectors.csv` and `value_vectors.json` | One vector per complete resident checkpoint. JSON includes the explicit order `[F, B, A, S, P]` and the value mapping |
| `all_19_values.csv` | All 19 centered scores per complete resident checkpoint |
| `raw_answers.csv` | One row per expected item, with a blank rating and status for missing responses |
| `batch_status.csv` and `summary.json` | Completion, repairs, missing batches, and measured prompt size |
| `repeatability.csv` | Same-state agreement and score differences in the repeat check |
| `calls\` beside `reports\` | Compressed exact requests, replies, validation and runtime evidence |
| `manifest.json` beside `reports\` | Exact model, checkpoint, scoring-key, instrument, batch and code identifiers |

Each output row identifies the source run, resident, assigned profile, checkpoint, and replicate. A score is the mean of that value's three items minus the resident's mean across all 57 items. The five fields map to universalism–concern, benevolence–caring, self-direction–action, security–societal, and power–dominance, in that order. Profile scores require all 57 valid answers. Unsatisfied batches get one correction attempt. If that also fails, their ratings stay blank. Report variation across repetitions separately from questionnaire change over simulated time.

For a connection interruption, restart the same launcher. Completed items are reused from their exact saved requests. For a repeat with changed inputs or Ollama version, use a fresh `--out` folder and run the pilot again. The default run path is the known verified Gemma run. You can select another compatible full Step 6 run explicitly.

```powershell
.\run.cmd pilot --run "C:\path\to\completed_step6_run"
.\run.cmd pilot --fixture
```

The fixture command exercises the workflow with synthetic responses and creates a separate output folder. Keep the local questionnaire and resident prompt logs with the project analysis.
