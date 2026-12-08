# Run step 4 version 2

This is a NEW diagnostic pilot. Version 1 and its confirmation results remain unchanged. This package changes neither the shared world rules nor step 5. It uses local Ollama and Python 3.10+, with no extra Python packages or API key.

**No real-model v2 results are included. You run the models yourselves.**

## What to run first

Open Ollama, keep the PC awake and plugged in, and open this Step_4_Personality_v2 folder. Use only one Ollama testing window at a time.

1. Double-click **01_verify_software.cmd**. Expect the tests to end with OK and OFFLINE SOFTWARE CHECKS PASSED. These are fake-response software checks, not personality evidence.
2. Double-click **02_preview_tests.cmd**. It creates example questions and exact call counts under preview. No model is contacted.
3. Optionally double-click **03_development_llama.cmd** to check the workflow on Llama first.
4. Double-click **04_development_all_six.cmd** to collect the full development comparison. It runs the six models sequentially.
5. Read the resulting REPORT.md, or run **05_read_development_report.cmd** after the all-six run.

**Stop here for review before confirmation.** Review whether the revised wording improves the intended water/approval effects without opposition, factual mistakes, or large wording/context dependence. A bigger high-minus-low difference alone is insufficient.

The all-six launcher intentionally starts a new development run, including Llama. It does not merge a prior Llama-only run or repeat version 1. All attempts remain separate.

## Then freeze and confirm

If the development review supports evaluating the revision unchanged:

6. Double-click **06_freeze_confirmation.cmd**. It selects the latest completed all-six v2 development run and saves the exact analysis plan, sources, model fingerprints and confirmation schedule. It contacts no model.
7. Double-click **07_run_confirmation.cmd**. It runs new v2 confirmation scenarios with the SAME revised disposition wording across every model, plus shared neutral baselines.

**There are no numerical questions to answer in script 06.** The plan is already written in config/analysis_plan.json. In particular, you do not enter the old 0.10, 1%, or 5% screening thresholds. V2 reports directional evidence and separate validity diagnostics, without a universal personality pass label.

The default confirmation uses 3 sampling repetitions, three context variants, reversed answer positions and fresh scenario values/labels. This repetition count is a resource-conscious design choice, not a literature-validated sample size or a power guarantee. If you need different settings, decide before development, document the change and collect a matching development run. Changing settings after freezing is rejected.

Confirmation is always on revised wording for all six, rather than automatic per-model winner selection from the pilot. If the revision is clearly problematic in development, review the design before freezing. The existence of a freeze launcher does not mean a revision deserves confirmation.

## Which launchers are optional?

| Launcher | Purpose |
|---|---|
| 01_verify_software | Offline software verification. |
| 02_preview_tests | Show examples and request counts without any model calls. |
| 03_development_llama | Optional Llama-only workflow check. |
| 04_development_all_six | Main original-versus-revised development comparison. |
| 05_read_development_report | Display the latest completed all-six development report. |
| 06_freeze_confirmation | Record the fixed revised-wording evaluation plan. |
| 07_run_confirmation | Collect actual fresh confirmation answers. |
| 08_resume_interrupted_run | Choose and continue an interrupted/stopped v2 run. |
| 09_show_saved_runs | List runs and collection/report status. |
| 10_rebuild_latest_report | Rebuild reports from saved choices without any model calls, if reporting was interrupted. |

**Script numbers differ from version 1. Run these from the v2 folder.**

## How much work will the models do?

| Stage | Decisions per model | Across six models |
|---|---:|---:|
| Development: both prompt candidates, two neutral baselines, 2 frames, 1 sampling repetition | 3,760 | 22,560 |
| Confirmation: revised prompts, two neutral baselines, 3 frames, 3 sampling repetitions | 10,152 | 60,912 |

One extra formatting attempt is possible for each invalid first reply, and there is a separate oversized-input engineering check per active model. Reporting also takes CPU time after collection.

These are intentionally broader than v1: 8 water timing cases, 4 other timing cases, 6 water approval cases, 6 nonwater approval cases, 6 factual checks and 4 specified-goal/control checks per stage. Public/private and no-cue/approve-X/approve-Y conditions add requests. Neutral baselines are shared across candidates within a development run, rather than counted twice as new evidence.

The program prints the output folder and progress every 10 decisions. It may take a few minutes to create all uncertainty reports after decisions finish. Timing depends on the PC, disk/cloud-folder performance and model; no fixed finish time is promised.

## What settings and models are used?

The six model IDs and exact local tags are in config/models.json, copied from v1. Sampling settings retain temperature 0.7, top_p 0.9, top_k 40 and repetition penalty 1.0. Output is one JSON choice only. Context is 16,384 tokens and output allowance is 64 tokens.

Ollama must be running and the exact local models installed. This package does not download models. It compares against available Step 3 model locks and rejects changed fingerprints during resume/confirmation. Positive GPU residency is required by default, but that check does not imply every layer runs on the GPU. Native chat is used for five models; Llama retains the existing explicit raw template. No source file is imported from the v1 folder at runtime.

## Files to read after a run

- **REPORT.md:** readable water effects, quality counts, flags and the paired original-to-revised comparison.
- **summary.json:** full contrasts, no-cue comparisons, neutral wording, cross-axis shifts and repaired-reply/order/visibility sensitivity.
- **contrasts.csv:** the effect estimates in a spreadsheet-friendly format.
- **revision_comparisons.csv:** paired revised-minus-original changes in development; confirmation has only its header.
- **case_diagnostics.csv:** choice rates and errors by case, profile, frame, cue and visibility. Useful for finding which question caused a problem.
- **decisions.csv:** one row per saved decision.
- **calls:** exact requests, responses, runtime state and formatting checks.
- **manifest.json / schedule.json / source_snapshot:** the exact run definition and source.
- **status.json:** collection status and report status.

Factual and specified-goal errors are reported separately. Wrong or missing first replies count in their respective error rates. Preference choices are not called wrong merely because a model chooses immediate benefits or gives less water.

## If interrupted

Use 08 to select the stopped run. Completed atomic decision records are skipped, and a reply saved just before interruption is reused. A connection request without a durable reply may be sent again. No automatic stream of retries or invented choice is used.

Do not edit code/config or replace model versions while a run is paused. Resume checks the source hashes, schedule and model digest. Infrastructure failures remain technical problems; retain the error and inspect the setup rather than interpreting them as personality.

After a crash only, a .step4_running.lock file may remain. Verify that no v2 run is still active before deleting that one lock file. Keep all result folders.

If collection completed but report generation was interrupted, use 10. It rebuilds reports from saved decisions without rerunning the models. The code/config must still match the run.

A second fresh confirmation attempt on the same held-out cases/model is blocked. Resume the original attempt. If later revisions are needed, define genuinely new evaluation cases in a new study version and disclose prior results.

## Terminal equivalents

Open PowerShell in this folder:

~~~powershell
python runner.py verify
python runner.py preview
python runner.py develop --model all
python runner.py review
python runner.py freeze
python runner.py confirm
python runner.py resume
python runner.py status
python runner.py report --run-dir latest
~~~

To run just one model during development, use --model followed by llama31_8b, qwen35_9b, ministral3_8b, granite41_8b, phi4_mini or gemma4_e4b. A one-model development run cannot freeze the all-six confirmation plan.

Read HOW_V2_WORKS.md for the scientific interpretation and LITERATURE_AND_CHANGES.md for the supporting sources.

