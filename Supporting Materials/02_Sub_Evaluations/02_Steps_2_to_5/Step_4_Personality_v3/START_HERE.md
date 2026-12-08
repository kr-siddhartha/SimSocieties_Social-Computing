# Step 4 v3: what to run

Everything belongs in:
`C:\Users\Anvay 4\iCloudDrive\Desktop\Social Computing\SimSocieties_New_Version\Step_4_Personality_v3`

Use the scripts **inside v3**. Their numbers have different meanings from v2. V1 and v2 stay unchanged.

## Run this first

1. Open this v3 folder.
2. Double-click **01_verify_software.cmd**. Expect the offline tests to finish with **OK**.
3. Double-click **02_preview_tests.cmd**. This creates preview files without contacting a model.
4. Open Ollama and keep it running.
5. Double-click **03_check_gpu.cmd**. Expect **GPU and local Ollama probe passed**.
6. Double-click **04_screen_target_models.cmd**. It runs Llama, Qwen and Phi sequentially, 1,296 decisions each.
7. When 04 finishes, use **10_read_or_rebuild_report.cmd**, choose the **bridge** run and read its REPORT.md. The full absolute result path is also printed at the end of 04.

**Pause for review after 04.** Share the bridge report/results in this chat before committing to more calls. A weak result is useful diagnostic evidence; do not repeatedly rerun the screen to obtain a better result.

## Complete flow

| Script | What it does | Model decisions |
|---|---|---:|
| 01_verify_software | Offline software tests with synthetic responses in temporary folders | 0 |
| 02_preview_tests | Counts and examples of the development requests | 0 |
| 03_check_gpu | NVIDIA check and one clearly labelled technical Ollama probe | 0 scientific; 1 technical |
| 04_screen_target_models | Same cases for original/v2/clarified wording; Llama, Qwen, Phi | 1,296 each; 3,888 total |
| 05_diagnose_target_models | Clarified traits alone, combined and neutral; two task presentations | 2,160 each; 6,480 total |
| 06_check_reference_models | V2/clarified wording for Ministral, Granite, Gemma | 2,592 each; 7,776 total |
| 07_freeze_confirmation | Record reviewed choices, exclusions and reasons; lock a plan | 0 |
| 08_run_confirmation | Fresh scenarios for the selected target models only | 9,288 per selected model |
| 09_resume_interrupted_run | Choose an existing incomplete v3 run and finish its remaining decisions | Remaining decisions only |
| 10_read_or_rebuild_report | Choose, rebuild and open a report from saved decisions | 0 |
| 11_show_saved_runs | List v3 runs and their locations | 0 |
| 12_check_gpu_and_resume | One technical GPU probe, then resume an incomplete v3 run | Remaining decisions + 1 technical |

The development stages total **18,144 scientific decisions**. Confirmation is **9,288 / 18,576 / 27,864** for one / two / three retained targets. These counts are resource choices, not a power guarantee. Reports and GPU checks add time beyond generation.

If development is worth pursuing after 04, run **05**, then **06**, then inspect each report with **10**. **Pause for review again before 07.** The reference models are diagnostics; v3 does not automatically replace their v2 configurations.

## What happens in 07?

07 requires all three development stages to be complete, with matching code and model versions. For each target it asks:

- `1`: original disposition wording
- `2`: v2 disposition wording
- `3`: clarified v3 wording
- `0`: exclude that model from v3 confirmation

Enter a reason for every selection or exclusion. Choose after reviewing the relevant results. There is no automatic winner. You can also record a practical-use criterion; leaving that blank explicitly records exploratory directional evidence only.

The original/v2 options reuse their **disposition sentences on the common v3 tasks**; they are not exact replays of the earlier experiments. Selecting different instructions for different models compares model-plus-prompt configurations, rather than isolating the underlying model effect.

If all three are excluded, no confirmation plan is created. Stop and discuss replacements. If a plan already exists, rerunning 07 reuses it without asking for new settings or silently creating another plan.

After freezing, use **08 once**. Do not edit code or configuration. Confirmation uses fresh cases and can be resumed, but cannot be restarted on the same holdout to seek a better outcome.

## What should the screen show?

The console prints the model, saved count/total, prompt variant, profile and task family. For example:
`Qwen3.5 9B: 100/1296 clarified P2 approval`

This means 100 decisions are saved for that model. It does not mean 100 correct answers. At the end, expect **completed**, a REPORT.md path, and status.json with both `status` and `report_status` equal to `completed`.

A completed run can have scientifically weak or reversed personality effects. Completion means the scheduled work and report finished.

## If it stops

- **Ordinary interruption / Ollama timeout:** restore Ollama, run 09 and select that same stage/run.
- **GPU unavailable or CPU-only execution:** restore GPU access first. Use 12, then select the original incomplete run. The program mechanically archives ineligible replies with audit receipts before scoring; accepted decisions remain intact.
- **Report generation failed after decisions completed:** use 10. It rebuilds reports without repeating decisions.
- **Stale v3 lock after a crash:** a lock is archived automatically only when its recorded process is no longer running. A live process blocks another window.
- **Changed code, settings, model digest or Ollama version:** stop and review the mismatch. Do not delete the evidence or bypass the check.

09 and 12 only list v3 runs. They do not resume or modify v2. Do not start a second experiment window while one is running. Keep the PC awake; turning off the display is fine, but actual sleep suspends execution.

## Installation

Use the Python and Ollama installations that ran v2. Python 3.10+ is supported. All six registered model downloads should already exist. **PyTorch and pip installs are not required.** No model is downloaded, fine-tuned or replaced by this package.

All new evidence is written under this v3 folder. The program reads matching Step 3 model locks from the sibling project folder, when present, and leaves them unchanged.
