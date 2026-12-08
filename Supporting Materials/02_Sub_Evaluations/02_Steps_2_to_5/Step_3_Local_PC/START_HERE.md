# Step 3 — Get one model working on this PC

**Current next action, 13 November:** four models passed; Qwen and Phi stopped on
overlong replies. Follow [RETRY_QWEN_AND_PHI.md](RETRY_QWEN_AND_PHI.md): run
`14_retry_qwen_and_phi.cmd`, then `11_show_final_step3_status.cmd`. This supersedes
the older run order below for your current results.

**Updated completion route:** [FINISH_STEP3.md](FINISH_STEP3.md) explains the new
Llama stronger-history test and the adapted tests for the other five models.
Use buttons 09-12 for this work. The instructions below preserve the original
Llama baseline procedure; they do not describe the new multi-model runner.

Prepared 12 November 2026 for SimSocieties v0.3.

Update 1.2: the private-code audit passed for all four assembly residents on the
team's rerun. The run then stopped at a council reply with 105 words and a repaired
reply with 64 words. Length errors now report the actual word count and minimum
reduction. The single repair requests concise wording with a 45-word target as a
margin; the actual allowed maximum remains 60. Nothing is automatically shortened
or accepted over the limit. This repair procedure is versioned and must be used
consistently across experimental conditions. Rerun `05_memory_checks.cmd` to test
the revision. It is checked offline, not yet validated on the GPU.

Update 1.1: the real memory run returned only the suffix of R07's private diagnostic
code. The audit instructions now explicitly require the complete source string,
and a failed audit identifies the particular field that needs correction. Exact
matching remains required; correct answers are not inserted into the output schema.
The one-repair limit and original results are preserved. Rerun `05_memory_checks.cmd`
to test this revision on the real model; the revision has not yet passed a GPU run.

**What you do:** run the numbered Windows files below. They download the chosen model when you explicitly select the download step, run technical checks, and automatically save evidence in separate results folders.

**What has been prepared:** all Python code, fixed settings, synthetic test situations, Windows launchers, checks and this guide. The offline software checks use simulated responses and make no model calls. GPU performance and model success must be established by your runs.

This local guide replaces the HPC setup procedure for this PC. Keep the older HPC guide for reference. No cluster account, queue, Slurm job, Linux installation or model training is needed for this route.

## 1. Is Llama suitable for our project?

**Llama 3.1 8B Instruct Q4_K_M is a reasonable starting candidate, not a scientifically validated final choice.** It is in the existing candidate-model list, follows instructions, supports dialogue and can be asked for structured decisions. Ollama lists this version at approximately 4.9 GB for the download. Your RTX 5070 was detected with about 12 GB GPU memory.

The download size is not the total runtime memory. Conversation history and calculations need more space. Short and moderate inputs are a reasonable initial target; the entire seven-day history needs separate testing. No speed or complete-society capacity is promised.

Q4_K_M is a compressed/quantized model. It is different from the full-precision HPC setup. Record its exact identity and use the same representation/settings across matched governments. Results from compressed and full-precision versions must not be silently combined.

Step 3 tests technical suitability. Step 4 must establish whether the disposition prompts produce the intended differences. Step 7 must check questionnaire administration and measurement reliability. Good technical results alone do not prove human-like values or behaviour.

The kit is intentionally specific to this Llama version and its chat format. Changing the model family requires adapting and checking the protocol, not merely replacing a name.

## 2. Check the folder and prerequisites

Keep the whole `Step_3_Local_PC` folder together. You should see `step3.py`, `protocol.py`, `runtime.py`, `fixtures.py`, the numbered `.cmd` launchers, `config`, `tests` and `results`.

You need:

1. Windows with the NVIDIA driver working. The preparation-time check detected the RTX 5070 and driver 617.42; the run records what is actually installed when you execute it.
2. Python 3.10 or newer. Python 3.13 was detected on this PC. No pip packages are required by this kit.
3. Ollama for Windows. An installed Ollama command was detected, but its running local service and installed models were not verified during preparation.
4. Internet for the model download. The later inference tests send requests to the local Ollama service.
5. Space for the model, Ollama, and growing logs. Keep comfortably more than the 4.9 GB model download free; check free space before downloading.

If this folder is in iCloud Drive, make its files available locally before running. Ollama normally stores models under your Windows user folder in `.ollama`, outside this project. The code does not change that location or copy model weights into the cloud-synced project. Requests, responses and reports go into the project results folder.

If Ollama is missing or cannot run this model, use the official Windows installer: https://ollama.com/download/windows. Use a current supported release if the existing version fails. Do not reinstall a working application or change drivers merely because setup appears in this guide. No separate CUDA toolkit installation is required for the normal Ollama Windows route.

## 3. Run the offline software checks

Double-click **`00_verify_software.cmd`**.

This checks action validation, over-budget history rejection, private-history routing, simultaneous-round barriers, model-version checks, failure/repair handling, and report saving. Model replies in these checks are synthetic.

Expected: the tests say `OK`, and the run ends with `software_checks_passed_not_gpu_tested`. A timestamped `verify_...` folder is created in `results`, containing `software_tests.txt` and `REPORT.md`.

If this fails, inspect that report before proceeding. This check neither downloads a model nor uses the GPU.

## 4. Open Ollama and check the setup

Open **Ollama** from the Windows Start menu. Leave it running. Do not start an unrelated model chat during these tests.

Double-click **`01_check_setup.cmd`**.

This records hardware/software information, connects to local Ollama and looks for the exact model. It does not generate a model response.

On the first attempt, a message saying the required model is not downloaded is expected. Continue to the next section, then repeat this check.

If the message says Ollama cannot be reached, make sure the application is running. In PowerShell, `ollama list` should display installed models or an empty list rather than a connection error. Do not disable Windows security controls to fix a connection problem.

## 5. Download the one selected model

Double-click **`02_download_model.cmd`**.

It runs this exact command and saves a download log:

```powershell
ollama pull llama3.1:8b-instruct-q4_K_M
```

Allow the download to finish. Its duration depends on the connection. If it is interrupted, rerunning the same launcher normally allows Ollama to reuse downloaded parts. Never interpret a completed download as a completed GPU test.

Now run **`01_check_setup.cmd`** again. Expected: `setup_checked_not_gpu_tested`.

The first successful setup check creates `model_lock.json` containing the installed model's fingerprint (digest). Later runs stop if the fingerprint changes. Keep this file with the kit. If you intentionally start a new model version, preserve the previous lock, settings and results before accepting a new setup; do not erase a mismatch just to force a run through.

## 6. Run the first real GPU responses

Double-click **`03_smoke_test.cmd`**.

This asks for three short responses from the real model. It saves all responses and timings, checks that they finish normally, and checks Ollama's runtime information for GPU memory use by the selected model.

Expected: `technical_checks_passed_scientific_validation_pending` for this suite. Open the newly created `smoke_.../REPORT.md`.

The first response may include model-loading time. Compare `load_seconds`, `wall_seconds` and `generation_seconds` rather than treating all elapsed time as generation speed.

You can also open a separate PowerShell window and run:

```powershell
ollama ps
nvidia-smi
```

`ollama ps` shows the current processor split and allocated context. Positive model GPU residency proves GPU participation, not that every layer or all memory is on the GPU. The kit saves the full runtime state per call. Partial CPU offloading may be slower and should be noted when budgeting the main experiment.

## 7. Check all experiment action formats

Double-click **`04_action_checks.cmd`**.

With the supplied settings this makes **38 required action cases**, before any repair attempts. It covers all three governments and rotates the four disposition profiles across cases. This is a technical sample, not a complete government-by-profile scientific experiment.

Cases include initial proposals, replies, final proposals, first preferences, runoff preferences, voluntary gifts/saving, and the ruler's selection in the ruler condition.

The program checks required fields, finite amounts, valid recipients and package IDs, the public message limit, physical reserve bounds, governing permissions and action budgets. It does not reward a particular reserve amount or policy. An unwise but physically feasible proposal is still legal.

An invalid required response gets exactly one repair attempt with the same original state, the invalid response and its validation error. Both attempts are retained. If the repair is invalid, the suite stops. Transport/GPU failures stop the suite without inventing an agent action.

## 8. Check identities, private information and communication rounds

Double-click **`05_memory_checks.cmd`**.

This uses four active residents in a 24-resident prepared example for each government. It makes **60 required calls** before repairs.

The residents use the same model, with separate identities and private records. Each discussion round is collected in full before any messages from that round are published. The next round sees the completed earlier rounds. Private ballots remain out of public history.

Private diagnostic tokens are synthetic test markers. The code checks that other residents never receive them and that a public response does not disclose them. An analyst-only audit checks identity and retrieval of the resident's own private marker and a public event. Audit responses are never published or added to agent memory.

This verifies memory supplied by the program. It does not show that a model independently remembers calls or that a personality is stable. It does not run policy aggregation or water accounting; those belong to the scripted engine in step 5.

## 9. Check history capacity and runtime

Double-click **`06_context_checks.cmd`**.

This runs three synthetic history probes with configured contexts of **8,192, 16,384 and 32,768 tokens**. It records the real input-token counts, response times, model residency and GPU samples. Larger contexts can need more memory and take longer to allocate.

Important distinctions:

- Configured context is the capacity requested from Ollama, not the number of input tokens actually tested. Read `prompt_tokens` in `call_metrics.csv`.
- This dependency-free kit conservatively uses the UTF-8 byte length of the exact rendered Llama prompt as an upper bound on its input tokens. It includes an output allowance and margin. It sends the explicit prompt without an additional server-side chat template.
- The guard stops before sending text that exceeds this conservative bound. **It never drops or summarizes events.** The byte bound can reject a history that an exact tokenizer would fit; a rejection is not proof that the GPU or model cannot handle the actual token count.
- If a repair makes an input too large, the repair also stops before submission.

The run also writes `seven_day_capacity_diagnostic.json`. It describes a synthetic history with 24 residents, three discussion rounds per day, seven days and 60 words per message. It is not sent to the model by this diagnostic and excludes extra policy/state records. This exposes the scale of the history problem; it is not an actual society trajectory or a complete worst-case bound.

**Passing these three probes does not establish full seven-day capacity.** Before a complete study, test a representative complete history from the implemented simulator. For now, the kit deliberately reports that seven-day feasibility is not established.

Later you can test a complete UTF-8 public history without shortening it:

```powershell
.\run.cmd context --history-file "C:\path\to\complete_public_history.txt"
```

If the guard blocks it, preserve the result. Appropriate next steps are an explicitly verified exact tokenizer integration, sufficient context/hardware, or a documented change to the experimental memory procedure. Do not quietly use different history policies for different governments.

## 10. Run the whole suite together

Once you understand the individual steps, double-click **`07_run_all_checks.cmd`**.

It runs smoke, action, memory and context checks in order, in one results folder. With the supplied settings there are **104 required model calls** before any repairs. Allow it to finish; runtime depends on the measured model performance. No main-study simulation, questionnaires or human-distance calculations are run.

The combined run checks the model digest at the beginning and end. It stops at the first unresolved required failure and retains everything completed so far.

You do not have to rerun everything immediately if you have just completed the individual suites. Use the combined run for one consolidated evidence folder, after changes, or when you specifically want the full diagnostic sequence.

**`08_prepare_examples_only.cmd`** is optional: it writes the synthetic prompts and schemas for inspection without contacting Ollama. Its output is always labelled offline preparation, not GPU success.

## 11. Where results are saved

Each invocation creates a new timestamped folder, for example:

```text
Step_3_Local_PC/
  results/
    all_YYYYMMDDTHHMMSSZ_ab12cd34/
      REPORT.md
      status.json
      config_snapshot.json
      metadata.json
      source_hashes.json
      source_snapshot/
      events.jsonl
      call_metrics.csv
      call_metrics.json
      summary.json
      gpu_samples.csv
      readiness.json
      seven_day_capacity_diagnostic.json
      calls/
        0001/
          case.json
          prompt.txt
          messages.json
          request.json
          raw_response.json
          response.txt
          validation.json
          loaded_models.json
```

Some files only appear in modes that use them. `summary.json` includes the initial invalid-response fraction and timings grouped by task. Failed runs additionally save an error trace. Offline verification saves `software_tests.txt`; download mode saves `download.log`. Calls have short numeric directory names to keep Windows paths manageable. `case.json` identifies the case.

Timestamps are UTC, explicitly labelled. Every run uses a fresh folder; earlier evidence is not overwritten. A running test writes its status and call files as it progresses. `REPORT.md` and the consolidated metrics are finalized on success, handled failure or Ctrl+C. If the PC loses power or the process is force-closed, `status.json` may remain `running`; this is incomplete evidence, not a pass.

GPU samples are roughly one-second snapshots; a short spike can fall between samples. Per-call Ollama residency data supplements the samples. A telemetry failure is reported rather than fabricated.

## 12. Settings and scientific records

The only routine settings file is `config/local_model.json`:

| Setting | Supplied value | Meaning |
|---|---:|---|
| model | llama3.1:8b-instruct-q4_K_M | Exact model tag; separately locked to a digest |
| num_ctx | 16384 | Input plus output capacity for normal action/memory checks |
| num_predict | 256 | Maximum generated tokens per attempt |
| temperature | 0.7 | Sampling setting, recorded in every run |
| top_p / top_k | 0.9 / 40 | Sampling limits |
| repeat_penalty | 1.0 | No additional repetition penalty |
| base_seed | 20261112 | Deterministic case seeds derived from case labels |
| repair_attempts | 1 | One repair after an invalid required response |
| require_gpu | true | CPU-only responses fail the GPU check |
| context_sizes | 8192, 16384, 32768 | Increasing capacity probes |

Seeds and settings improve traceability; identical output across different hardware/software versions is not guaranteed. Per-case seeds do not replace independent society-run seeds in the later experiment.

If a context probe fails because of memory, retain the failure. You can test a documented smaller configuration and assess the limitation. Do not declare complete seven-day readiness from a smaller passing probe. The kit never silently lowers context, output length or precision.

`config/project_design_v0_3.json` and `config/project_rules_v0_3.md` preserve the design this kit targets. They are snapshots, not completed simulator code. No existing project rulebook, human results or model registry is overwritten.

The JSON schema constrains the response format and legal choices; executable checks enforce the remaining joint constraints. This is part of the recorded model interface. It is not a manipulation that forces an agent to choose a preferred policy.

## 13. What counts as finishing step 3?

Inspect the reports and raw evidence, not just the final line. You need repeated real GPU responses, usable actions with transparent failure/repair rates, correct input histories and privacy barriers, measured practical limits, and preserved outputs.

You can then move to the disposition pilot and scripted world implementation. Complete seven-day execution remains conditional on the full-history capacity check; if it is unresolved, retain it as an explicit engineering issue before an end-to-end pilot. Step 3 does not prove personality validity, questionnaire validity, human equivalence or a government advantage.

When estimating larger work, a seven-day society already requires about 840 action calls for three discussion rounds, one preference and one voluntary action per resident per day, before runoffs, extra ruler selections, assessments and repairs. Reprocessing a growing full history can dominate runtime; short-prompt tokens per second alone is insufficient for budgeting.

## 14. Common problems

| What you see | What to do |
|---|---|
| Python not found | Install Python 3.10+ or fix the existing installation; reopen the launcher. No pip environment is required. |
| Ollama cannot be reached | Open Ollama; check `ollama list`. If needed, use one foreground `ollama serve` in another PowerShell window, but do not start a second server if the app is already serving. |
| Model not downloaded | Run `02_download_model.cmd`, then rerun `01_check_setup.cmd`. |
| API fields, schemas or context allocation unsupported | Use a current supported Ollama Windows version; preserve the old failure evidence. |
| No GPU residency | Check `nvidia-smi`, `ollama ps` and Ollama logs. Confirm the NVIDIA driver and model runtime; do not accept CPU-only output as a GPU pass. |
| Context guard blocks the request | The complete input was retained and no call was sent. Read section 9; this conservative rejection is not an exact token-capacity measurement. |
| Generation ends at output limit | It gets at most one repair. Review output length and the task; change settings deliberately and rerun. No partial action is executed. |
| Invalid response after repair | Open that call's `response.txt` and `validation.json`. Preserve the failure and correct the interface/model issue before continuing. |
| Model fingerprint mismatch | Review the version change and preserve the old configuration/results. Start a separately recorded model setup if the change is intentional. |
| You want to stop | Press Ctrl+C in the running window. Logs are retained. An in-flight server computation can continue; `ollama stop llama3.1:8b-instruct-q4_K_M` releases that model if needed. |

You may run the same commands from PowerShell opened in this folder:

```powershell
.\run.cmd verify
.\run.cmd doctor
.\run.cmd pull
.\run.cmd doctor
.\run.cmd smoke
.\run.cmd actions
.\run.cmd memory
.\run.cmd context
# Or, for one consolidated live diagnostic run:
.\run.cmd all
```

## Sources

- Meta model card and license: https://huggingface.co/meta-llama/Llama-3.1-8B-Instruct
- Exact Ollama model listing: https://ollama.com/library/llama3.1:8b-instruct-q4_K_M
- Ollama on Windows: https://docs.ollama.com/windows
- GPU support: https://docs.ollama.com/gpu
- Generate API (raw prompt, JSON schema and timing fields): https://docs.ollama.com/api/generate
- Runtime model information: https://docs.ollama.com/api/ps
- Context length and memory: https://docs.ollama.com/context-length
- Structured outputs: https://docs.ollama.com/capabilities/structured-outputs

These sources describe the model and software capabilities. The prepared fixtures and engineering tests do not validate this project's scientific hypotheses.
