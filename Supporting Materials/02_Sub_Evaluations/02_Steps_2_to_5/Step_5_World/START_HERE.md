# Step 5: build and check the scripted water world

Prepared 13 November 2026. Read this first.

This kit implements your current v0.3 water and governance rules. You run the
numbered Windows files yourselves. Step 5 uses predetermined scripted choices;
it does not call an LLM and does not require your GPU or Ollama. Keep Step 4's
personality work separate. Profile labels here are assigned characteristics,
not a claim that the personality prompts have been validated.

## Before starting

1. Keep this entire folder at
   `SimSocieties_New_Version\Step_5_World`. Make it available locally in iCloud.
2. Keep the original `Workplan.png`, `Step_2_Exact_Rules_v0_3.md` and
   `pilot_config_v0_3.json` in its parent folder. Do not replace them with older
   v0.2 rules. This kit only reads them and checks their hashes.
3. Use Python 3.10 or newer (the Step 3 Python installation is sufficient).
   No pip installation, model download, API key or internet connection is needed
   once the files are available locally.
4. Close any other copy of the same launcher while it runs. Each new run gets a
   unique folder; previous runs are never overwritten.

## Run these files in order

| File to double-click | What it does | Expected result |
|---|---|---|
| `00_check_references.cmd` | Checks original references and bundled snapshots against the reviewed hashes | `Reviewed v0.3 references match` and exit code 0 |
| `01_verify_software.cmd` | Runs automated tests, including temporary complete scripted runs | Test output ends with `OK`; exit code 0; evidence saved in `results\software_tests_...` |
| `02_run_scripted_scarcity.cmd` | Runs seven days for assembly, council and single ruler at 75% supply | Three `scripted_simulation_complete` lines; `scripted_batch_complete` in BATCH_STATUS.json |
| `03_run_scripted_all_supplies.cmd` | Runs the three governments at 75%, then 100%, then 125% supply | Nine complete runs; it stops before proceeding if any run fails |
| `04_verify_latest_results.cmd` | Replays the latest simulation/batch from its saved decisions and compares the deterministic records | Every run says `Verified deterministic replay...`; exit code 0 |

The windows pause at the end so you can read the result. CPU activity is normal;
an idle GPU is expected. Simulated days do not take seven real days. Runtime and
result size depend on this PC and iCloud synchronization. The test suite creates
temporary scripted runs and removes them; its persistent output is the test log.

Alternatively, `05_run_all_step5_checks.cmd` checks references, runs the tests,
runs the three scarcity societies, runs all nine supply/government combinations,
and verifies the nine-run batch. It stops on the first failure. There is no need
to run both routes if you have already completed the individual launchers.

## What to inspect

Open the new folder printed by launcher 02 or 03, under `Step_5_World\results`.
First open `BATCH_STATUS.json`. Its status must be `scripted_batch_complete`.
Then open each society's `REPORT.md` and `SUMMARY.json`.

Check all of these:

- Exactly seven completed days in every society.
- Status `scripted_simulation_complete`; no unresolved required action.
- Daily and whole-run absolute accounting errors at most `1e-8` units.
- Weekly inflow 126 at 75%, 168 at 100%, or 210 at 125%.
- Matching population, needs, schedule within each supply treatment, and message
  display orders across governments. The batch checks these automatically.
- `04_verify_latest_results.cmd` succeeds after the runs.

Launcher 04 saves its pass/fail record in
`results\verification_...\VERIFICATION.json`, with the exact checked folder.

The demonstration script is intentionally artificial. It proposes three
packages, revises them, votes, supplies runoff choices when needed, and offers
gifts and storage contributions. The rule engine accepts any physically valid
R, cap and allowed distribution; these three fixture packages are not the
experiment's allowed policy menu. Scripts depend on resident IDs and days,
not personality profiles. Result differences do not establish a government
advantage or a disposition effect.

## Output files inside each society

| File | Contents |
|---|---|
| `STATUS.json` | Running, complete or technically incomplete. A leftover `running` after interruption is not success. |
| `REPORT.md` | Human-readable completion/failure and conservation report. |
| `SUMMARY.json` | Run totals, seed, roster, schedule, failure count and deterministic trajectory hash. |
| `daily_totals.csv` | Daily inflow, chosen R/cap/distribution, interim/final reserve, consumption, shortfall, accepted voluntary contributions, automatic returns, spill and accounting error. Null cap is a blank CSV cell; zero cap is 0. |
| `day_01.json` ... `day_07.json` | Full resident allocations, offers, accepted/rejected contributions, gifts, holdings, consumption, need satisfaction, shortfall, returns, overflow and cumulative shortfall. Also decisions, ties, proposal revisions and Gini at the two specified stages. |
| `public_events.jsonl` | Public morning states, all three discussion rounds, candidates and their pre-action consequences, authorized tallies, adopted policies and outcomes. One JSON event per line. |
| `decisions.json` | Complete replayable script containing raw supplied decisions, including explicit repairs when used. See SCRIPT_FORMAT.md. |
| `actions_ANALYST.jsonl` | Private audit: each raw action/repair, resident/stage, timestamp, validation error, public context reference and the owner's private history. |
| `request_contexts_ANALYST.jsonl` | Frozen public context for each collection stage, linked from action audit records by context hash. Combine with only that action's own private history to reconstruct its input. |
| `private_choices_ANALYST.json` | All residents' individual ballots, recommendations and ruler selections. |
| `owner_records\Rxx.json` | Only that resident's own private choices, plus a reference to the complete public log. |
| `checkpoints\*.json` | Independent state copies at pre-role, post-role and ends of days 1, 3, 5, 7. No questionnaires are administered. Pre-role has no offices. |
| `resolved_config.json`, `METADATA.json` | Reviewed config, effective seed/block, random-stream keys, Python/platform and UTC timestamps. |
| `source_snapshot\`, `source_hashes.json` | Code, tests, instructions and unchanged reference snapshots used for the run, with hashes. |
| `failure_traceback.txt` | Present if a run failed; earlier completed days and raw actions remain available. |

The ANALYST files, decisions.json and complete checkpoints contain private
choices. They are research audit material. They must not be provided wholesale
to a resident. The scripted interface supplies public history and only the
current resident's own private choice records. Step 6 will implement persistent
LLM identities and memory on top of a separately checked integration.

## If anything fails

Stop before moving to the next launcher. Read the first error, the printed
results path, `REPORT.md`, and `failure_traceback.txt` if present. Preserve the
whole run folder. Do not edit result files to make them pass, remove a failed
action or reuse yesterday's policy. Invalid decisions get at most one supplied
repair from the same state; another failure marks the run technically incomplete.

If the reference check fails, a shared source file is missing or has changed.
Review the change against RULE_REVIEW.md and update the implementation and
tests under a new reviewed kit version. Do not bypass the hash gate or edit
Step 4 files to fix Step 5.

## When Step 5 is done

Keep the successful software-test folder, three-government scarcity batch,
all-supplies batch and replay checks. Together these establish the implemented
scripted world's engineering behaviour for the tested cases. They do not
establish LLM personality validity, complete-history inference capacity,
PVQ validity, human equivalence or scientific conclusions about governance.

README.md explains the code structure and PowerShell commands. RULE_REVIEW.md
records specification interpretations. TEST_COVERAGE.md maps checks to rules.
