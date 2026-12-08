# Run Step 4 on your PC

This folder contains the Step 4 **prompted-disposition testing software**, not completed model results. You run the real models. The offline verification uses fake responses only and cannot establish that any personality prompt works.

This is a fresh implementation informed by our literature review, rather than a reuse of the optional HPC starter. No Step 3 files are changed. Python's standard library is sufficient: **no pip installation, cloud account or API key is needed**.

## Before you start

1. Keep this entire `Step_4_Personality` folder. Preferably put it beside your existing `Step_3_Local_PC` folder. That lets the runner compare saved Step 3 model fingerprints if available. The package also works on its own, but cannot verify absent Step 3 evidence.
2. Use Python **3.10 or newer**, and open Ollama on the PC where you ran Step 3. The default address is `http://127.0.0.1:11434`. The models run locally.
3. Keep the same six exact model versions used in Step 3. Step 4 does not automatically download or replace a model. If one is missing, use the existing Step 3 download procedure.
4. Finish the relevant model's technical checks in Step 3. Step 4 tests psychological manipulations; it does not replace technical readiness testing.
5. Leave the PC awake, connected to power, and its GPU available. Run **one testing window at a time**, and avoid other Ollama work during a run. Closing the results report is fine; closing the testing window interrupts work.

## Click these files in order

### 1. Check the software without running a model

Double-click **`01_verify_software.cmd`**. It should finish with `OK` and `OFFLINE SOFTWARE CHECKS PASSED`. If a test fails, keep the error and stop before collecting scientific results.

Then double-click **`02_preview_tests.cmd`**. It creates a `preview` folder containing example requests and the complete development schedule. It contacts no model. Preview material has no real answers or results.

### 2. Run the development pilot

For a first check on one model, double-click **`03_pilot_llama.cmd`**. For a single development run covering all six models, use **`04_pilot_all_six.cmd`**. You may skip the Llama-only run if you want to start with all six. Running all six after a Llama-only pilot intentionally creates a separate pilot and repeats Llama; it does not pool them.

Each model receives **260 independent decision requests** by default, plus one oversized-input engineering check. Across all six that is **1,560 decisions**. A malformed reply can receive one additional formatting attempt. Models load and run sequentially, not simultaneously. All five profile conditions receive the same questions and sampling settings.

The testing window prints its result-folder path and progress. At the end, open `REPORT.md` in that folder. A successful development run says **`exploratory_only`**. That is the expected label: the pilot helps you inspect differences, uncertainty, failures and how long confirmation is likely to take.

Read [HOW_THE_TESTING_WORKS.md](HOW_THE_TESTING_WORKS.md) before interpreting the numbers. Do not select only the best-looking model or pilot without reporting that selection. Preserve all runs.

### 3. Freeze the confirmation rules after reviewing the pilot

Double-click **`05_freeze_confirmation.cmd`**. Select the completed pilot you reviewed. If you want a protocol covering all six, choose an all-six pilot. The wizard asks for:

- **Sampling repetitions:** at least 2; choose using pilot variability and available computing time. This is a software minimum, not a literature-based sample-size guarantee.
- **Smallest useful time effect:** the minimum difference in later-choice proportions that would make the manipulation useful to your study.
- **Smallest useful approval effect:** the minimum high-minus-low difference in response to reversed audience approval that would make this manipulation useful.
- **Largest acceptable first-reply invalid fraction:** how much missing first-attempt evidence you will tolerate.
- **Largest acceptable control error fraction:** how many wrong or missing comprehension/control decisions you will tolerate.
- **Rationale:** write why these requirements are substantively useful and why the repetitions give acceptable precision. Avoid choosing them merely to make the pilot pass.

Enter fractions, not percentages: `0.10` means 10 percentage points or 10%, depending on the field. **That number is an illustration, not a recommended threshold.** Zero is permitted for a directional-only effect requirement, but does not establish a practically useful difference. For failure/control limits, zero means no such errors are allowed.

There is no published pass mark for these exact authored tasks and prompts. Requiring you to record a defensible decision here prevents the software from silently inventing one. This is a study-design decision, not a missing installation step.

The protocol records the model fingerprints, exact code/configuration, chosen criteria and your explanation. It is saved under `protocols`. The latest pointer is just a convenience; preserve the actual JSON protocol. A checksum detects accidental edits; this is a local timestamped record, not independent public preregistration.

### 4. Run confirmation on fresh scenarios

Double-click **`06_run_confirmation.cmd`**. It uses the latest frozen protocol and only its registered models. It evaluates new scenario amounts/names, not the development scenarios. It tests three contexts: clean wording, an alternative question introduction, and a short scripted history.

Confirmation has **780 decisions per model per sampling repetition**. With 2 repetitions, that is **1,560 per model**, or **9,360 across six models**, before possible formatting repairs. With 3 repetitions it is 2,340 per model. These runs can be long. The pilot report gives a rough timing estimate from your own machine; no time estimate is guaranteed.

Changing code/configuration after freezing invalidates the protocol. Do not change prompts, margins or scoring after seeing confirmation results and then present the rerun as untouched confirmation. The runner prevents a second new confirmation attempt for the same protocol/model; resume the existing attempt instead. It cannot prevent someone copying files or deliberately changing the study. Honest reporting is still required.

### 5. Read the confirmation report

The program finishing means collection finished; it does **not** guarantee the manipulation succeeded.

| Output label | Meaning |
|---|---|
| `exploratory_only` | Development pilot; no confirmatory pass/fail decision. |
| `incomplete` | Some scheduled decisions are absent. Resume/fix the technical problem first. |
| `needs_review` | One or more registered requirements were not met. This can mean uncertainty, errors or weak/reversed effects. |
| `meets_registered_checks` | This model met this project's frozen battery requirements. It does not establish human personality or full seven-day persistence. |

Keep every model's result, including failed or mixed results. A Llama pass does not establish a Qwen or Phi pass. A one-model run does not complete the six-model checks.

## Where the outputs are

Each run receives its own folder under `results`, so earlier evidence is preserved.

| File/folder | What it contains |
|---|---|
| `REPORT.md` | Readable results and interpretation. Start here. |
| `summary.json` | Full estimates, intervals, domain and visibility breakdowns, neutral baselines, answer-order sensitivity, cross-axis checks and repaired-reply sensitivity. |
| `decisions.csv` | One row per completed decision, including model, profile, question, choice, validity and timing. |
| `manifest.json` | Settings, model fingerprints, stage, protocol and progress. |
| `schedule.json` | Exact scenario assignment and order. |
| `calls` | Exact requests, raw replies, runtime state and format checks, including failures/repairs. |
| `models` | Model metadata, Ollama version, matching Step 3 lock information and overflow checks. |
| `source_snapshot` | Copy of the exact code and configuration used. |
| `status.json` | Whether collection is running, completed, stopped or interrupted, and why. |

## If a run stops

Use **`07_resume_interrupted_run.cmd`**, choose the stopped run, and continue. Previously committed decisions are skipped. A reply saved just before interruption is reused rather than regenerated. An interrupted network request with no durable reply may need to be sent again on resume; it is not counted twice.

Do not edit the code/config or change the model while resuming. A changed digest or source snapshot is rejected. Do not launch a fresh confirmation to replace an inconvenient partial result.

If the PC or testing window crashed, a `.step4_running.lock` file may remain. **Only after checking that no Step 4 process is still running**, delete that one lock file and use the resume launcher. Do not delete result files. The program normally removes the lock itself.

If the message says the oversized input was accepted, update/check your Ollama setup: truncation protection was not verified. If it says a model fingerprint changed, restore the intended version or treat the change as a new study; do not overwrite old evidence. A CPU-only or context/runtime mismatch is an infrastructure issue, not a failed personality choice. Preserve that run; fix the setup before starting a new, documented attempt.

Use **`08_show_saved_runs.cmd`** to list run folders. If a command window disappears too quickly, open PowerShell in this folder and run the underlying command directly.

## Command-line equivalents

From this folder in PowerShell:

```powershell
python step4.py verify
python step4.py preview
python step4.py pilot --model all
python step4.py freeze-wizard
python step4.py confirm --protocol latest
python step4.py resume-wizard
python step4.py status
```

To pilot a specific model, replace `all` with `llama31_8b`, `qwen35_9b`, `ministral3_8b`, `granite41_8b`, `phi4_mini` or `gemma4_e4b`. A one-model pilot produces a one-model confirmation protocol. You may run each separately if preferred, while preserving and reporting all protocols/results.

Use `python step4.py freeze --help` for a fully specified noninteractive protocol, `confirm --protocol <path>` for an earlier protocol, or `resume --run-dir <path>` for a specific run. Quote paths with spaces.

## What remains after you run this

Step 4's software and literature-backed test design are provided. Step 4's empirical conclusion remains pending until your real-model results are collected and reviewed. Later stages must still check the questionnaire administration, real society behavior, and persistence through complete interaction histories.
