# SimSocieties replacement candidates

Apertus, SmolLM3 and DeepSeek passed Step 3. Open Ollama and start at **03** for the Step 4 v3 personality screen. OLMo's day-7 history test failed, so it was excluded from this screen. Its Step 3 reports are saved under `results/step3`.

1. Open your existing Ollama app and keep it running. An internet connection is needed for the download step. The four files total about **16.7 GB** before any reusable Ollama files. Allow extra free space for downloads and saved results.
2. Run **`01_Download_Models.cmd`**. Wait for `4/4 local models prepared`. Rerun it if a download was interrupted. It checks installed models and records their exact identity.
3. Run **`02_Step3_Technical_Checks.cmd`**. It tests each candidate in sequence. Read each result, including any failure. Rerunning 02 skips passes with matching model, software version and settings and retries unsuccessful models.
4. Run **`03_Step4_V3_Screen.cmd`**. A local GPU and short JSON check runs first for Apertus, SmolLM3 and DeepSeek. The screen then runs **1,296 decisions per candidate**, or **3,888** for all three. If a candidate cannot complete the short check, the launcher lets you repair the issue first or explicitly proceed with a partial screen.
5. Run **`06_Show_Comparison.cmd`**. Review the side-by-side results and the detailed report before locking your choices.
6. Run **`04_Freeze_Confirmation.cmd`**. For each screened candidate, enter `1` for original, `2` for v2, `3` for clarified wording, or `0` to skip confirmation. Record the reason. Use the same wording across finalists if comparing the models themselves. Press Enter at the practical-use prompt to record the default directional interpretation.
7. Run **`05_Run_Confirmation.cmd`**. It tests every finalist on the same fresh cases with three task presentations, two answer orders and three repetitions. It runs **9,288 decisions per finalist**. If all three advance, that is **27,864**. When it finishes, run **06** again to compare the evidence.

**Run order from here** is 03 → 06 → 04 → 05 → 06.

- **`00_Verify_Software.cmd`** is optional. It runs offline tests using synthetic responses.
- **`07_Resume_Step4.cmd`** is for an interrupted screening or confirmation run, or a report that failed to finish. It uses the saved run and preserves committed decisions.
- Review each finalist's Step 3 technical results and its Step 4 evidence before choosing replacements for the society.

## Models

| Model | Exact Ollama identifier | Download | Licence |
|---|---|---:|---|
| OLMo 3 7B Instruct | `olmo-3:7b-instruct-q4_K_M` | 4.5 GB | Apache 2.0 |
| Apertus 8B Instruct 2509 | `MichelRosselli/apertus:8b-instruct-2509-q4_k_m` | 5.1 GB | Apache 2.0 |
| SmolLM3 3B | `hf.co/ggml-org/SmolLM3-3B-GGUF:Q4_K_M` | 1.92 GB | Apache 2.0 |
| DeepSeek-R1-0528-Qwen3-8B | `deepseek-r1:8b-0528-qwen3-q4_K_M` | 5.2 GB | MIT |

Ollama stores the weights in its usual model storage. The scripts, logs and results are stored here. The Apertus tag is a community package of the selected checkpoint. SmolLM3 uses the GGML team's quantization and Hugging Face's documented `/no_think` instruction. DeepSeek was trained from Qwen3 8B Base. Include these details when reporting the tested configurations.

Sources: [OLMo download](https://ollama.com/library/olmo-3:7b-instruct-q4_K_M), [Apertus package](https://ollama.com/MichelRosselli/apertus:8b-instruct-2509-q4_k_m), [SmolLM3 file](https://huggingface.co/ggml-org/SmolLM3-3B-GGUF/blob/main/SmolLM3-Q4_K_M.gguf), [SmolLM3 card](https://huggingface.co/HuggingFaceTB/SmolLM3-3B), [DeepSeek download](https://ollama.com/library/deepseek-r1:8b-0528-qwen3-q4_K_M), [DeepSeek card](https://huggingface.co/deepseek-ai/DeepSeek-R1-0528-Qwen3-8B).

## Reading the results

- `results/COMPARISON.md` records the Step 3 status of all four candidates and the Step 4 results for the screened candidates. Script 06 prints its location.
- `results/step3/STATUS.json` links the technical runs. Step 3 checks basic responses, legal actions, separate private and public memory, and marker retrieval and a legal action on the constructed day 1, 3 and 7 histories. It can try larger documented contexts on capacity errors. It records measured tokens, GPU memory use and latency. Positive GPU residency can include some CPU offload.
- `results/step4` holds each personality run, its `REPORT.md` and `summary.json`, and the exact scenarios and settings. The screen reuses the original v3 development scenarios. Confirmation uses fresh candidate scenarios. The screen checks the four combined profiles and two neutral conditions. The prior v3 isolated-trait diagnostic was a separate experiment.
- The report counts matching comparisons with uncertainty intervals above zero. Compare the actual effects, control errors, audience following or opposition, and response quality alongside the counts. The screen is exploratory. Confirmation evaluates the chosen configurations on the new cases. A successful model call or a zero error count does not by itself establish a personality effect.
- Keep prior results for Llama, Qwen and Phi. Compare like-for-like settings where available. Different personality wording can change the outcome, and the new confirmation outcomes are on different cases from Qwen's previous confirmation.

## If a run stops

Open Ollama if the launcher cannot reach it. Run one experiment at a time and keep Windows awake. If GPU access drops, restore it before continuing. Use 07 for Step 4 and rerun 02 for Step 3. Check the printed error and saved report if a model fails the short format check or the full history does not fit. The model's advertised context and its file size cannot establish usable GPU memory or inference speed. Verify any change to history memory settings with the same technical check.

No extra Python packages are required. For terminal use, run `run.cmd --help` from this folder. For Step 3 on one candidate, use `run.cmd step3 --model deepseek8` or the ID `olmo3`, `apertus8` or `smollm3`.

## Finishing Step 3 for OLMo and Apertus

Open Ollama and run **02c_Retry_OLMo_Apertus.cmd**. It completes or records
the failure for OLMo first, then checks Apertus. The all-four status printed
between the two runs is an interim result. Use the second summary.

OLMo gets a code-shaped output field that accepts many underscore-separated
values. The test still requires an exact copy of the marker found in the history.
Apertus gets the plain 60-word output format and a clearer instruction to respect
private records during public communication. A reply containing a diagnostic
token still fails. This run includes the full suite for both models, including
the day-1, day-3 and day-7 constructed histories.

SmolLM3 and DeepSeek retain their saved passes by exact result hashes after a
comparison of their old and new offline API requests. If all four pass, the
second summary prints `STEP 3 COMPLETE FOR ALL FOUR: YES - technical checks only`.
The retry ended with Apertus passing and OLMo failing the day-7 marker audit.
Step 4 is configured for the three candidates with saved technical passes.

## Earlier Step 3 retry for SmolLM3 and DeepSeek

After the second run, SmolLM3 and DeepSeek had public message length failures.
Open Ollama and double-click **02b_Retry_Message_Limit.cmd** to run the full Step
3 checks for just those two, starting with SmolLM3. The script uses the plain
message format already used for the original Qwen and Phi technical retries.
Ollama receives a schema that limits public messages to one plain line and up to
60 words. Python still checks the decoded response. The scenario, history,
generation token budget, and one-repair limit are the same. Keep this format
setting with the saved results if a candidate advances.

Read each model's status. The all-four line covers the full roster and can say
NO even when a targeted retry succeeds. The earlier OLMo marker-copy failure
and Apertus public disclosure remain recorded separately. Run 02 for all four
only if you intend to test the whole roster again.

## Step 3 retry after the first four attempts

The first reports remain under results/step3. They stopped before the day-7 test.
The revised prompts state the exact combined water budget for voluntary actions
and ask the model to preserve underscores in the public audit marker. The marker
is still retrieved from the same history. Validators, fixtures and the one-repair
limit are the same.

On the installed Ollama version, DeepSeek emitted reasoning under the original
chat request. Steps 3 and 4 now send the pinned DeepSeek model an explicit closed
thinking block and still require the same strict JSON response without reasoning.
The adapter uses local Ollama's raw prompt mode. Its actual behavior on this
computer will be checked in the retry.

Open Ollama and rerun **02_Step3_Technical_Checks.cmd**. The new reports record
the revised setup. A model clears Step 3 only after it completes smoke, actions,
memory, and the day-1, day-3 and day-7 constructed histories.
A model that still fails stays pending for full-society use. Step 4 can be
interpreted separately for models that pass its shorter interface check.

References: [DeepSeek tokenizer](https://huggingface.co/deepseek-ai/DeepSeek-R1-0528-Qwen3-8B/blob/main/tokenizer_config.json),
[Ollama tag template](https://ollama.com/library/deepseek-r1:8b-0528-qwen3-q4_K_M/blobs/c5ad996bda6e).
