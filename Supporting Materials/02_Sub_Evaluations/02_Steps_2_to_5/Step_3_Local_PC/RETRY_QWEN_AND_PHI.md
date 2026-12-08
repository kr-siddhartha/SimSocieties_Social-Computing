# Retry Qwen and Phi to finish Step 3

Prepared 13 November 2026. These instructions are the current next action for your saved results. The older numbered instructions remain for reference.

## What stopped before

- **Qwen3.5 9B:** an action reply had 71 words. Its one repair still had 70 words.
- **Phi-4-mini:** a memory-test reply had 76 words. Its repair repeated the same 76-word reply.

The maximum is 60 words. These were genuine failed checks. Neither model reached the stronger history tests in those runs, so we do not yet know whether both will pass them.

Llama, Ministral, Granite and Gemma already passed the technical checks. Their original results remain intact.

## What changed in the code

For **Qwen and Phi only**, `response_limits.py` adds a JSON-schema pattern to the public `message` field. It asks Ollama to constrain generation to zero to 60 words in one plain line, with single spaces and no embedded double quotes or backslashes. The prompt explains that format and asks for a shorter 45-word target. The original 60-word maximum remains the actual limit.

The program independently checks the returned text too. An overlong or malformed reply still fails if the runtime ignores the pattern. A completed reply is never cut down, replaced or accepted over the limit. The same single repair is allowed; there are no extra attempts. Smoke responses must still be nonempty. Policy fields, free policy choices, identities, dispositions, private-memory isolation, history contents, generation settings and context/capacity rules stay the same.

Each retried model starts its complete smoke, action, memory and 1/3/7-day constructed-history checks from the beginning. This produces a coherent new run under the revised format rather than combining a partial failed run with a later run. The old failures stay saved separately.

The four passing models keep their original prompts and response formats. Offline regression checks compare their complete synthetic API request transcripts against the previous runner. An explicit compatibility receipt, `config/step3_evidence_compatibility.json`, records their old result locations, exact result-file hashes, model digests and the current source/settings fingerprint. The status script can retain these four unaffected passes without claiming that they were rerun. Editing source/settings again invalidates that receipt. It cannot accept an old Qwen or Phi pass.

**Methods note for the project:** the Qwen/Phi format adapter is a model-specific interface change. Record it in the methods and keep it fixed across all governments, repetitions and later experiment stages. Do not directly pool pre-update and post-update formatting-failure rates. Step 3 is a technical screening exercise; the later pilot must check the final interfaces in the real simulator.

## Exactly what to run now

1. Save any other work and keep the PC awake. Open **Ollama** from the Start menu and leave it running.
2. In this `Step_3_Local_PC` folder, double-click **`14_retry_qwen_and_phi.cmd`**. Use only one model-test window at a time.
3. Do not type prompts or model questions. The script sends them automatically. It runs **Qwen first, then Phi**. If Qwen fails, its failure is saved and Phi is still checked.
4. Wait until both models finish and the window asks you to press a key. Large history checks can take substantially longer than short action checks. Each request retains the existing 60-minute timeout.
5. Double-click **`11_show_final_step3_status.cmd`** to see the saved results for all six models.

The new retry button uses the models already installed. **It does not download them again**, and it does not test the other four models. If one of these two already passed this updated procedure with the same installed model digest, it is skipped on a later retry. If a model is missing or its digest changed, the run stops for that model and records the problem rather than substituting a version.

You do not need to repeat buttons 09, 10, 12 or 13 for this retry. Button 12 is an optional offline software check. `finish_run.cmd` remains a helper used by the numbered buttons; there is no need to double-click it alone.

PowerShell alternative, opened in this folder:

```powershell
.\14_retry_qwen_and_phi.cmd
.\11_show_final_step3_status.cmd
```

## Where the new results go

Fresh timestamped folders are created automatically:

```text
results/
  qwen35_9b/full_<new timestamp>_<id>/
  phi4_mini/full_<new timestamp>_<id>/
  FINAL_STEP3_STATUS.json
```

Open **`READ_THIS_RESULT.md`** inside each newest model folder first. The exact requests, original replies, repairs, validation decisions, timing, token counts, GPU observations, configuration and source snapshots are also saved. The revised profile is recorded as `plain_message_max60_v1` in the new result and metadata.

The old failed folders remain:

- `results/qwen35_9b/full_20261112T132743Z_1b693980/`
- `results/phi4_mini/full_20261112T134632Z_9773445c/`

## When is Step 3 finished?

Only when button 11 shows **all six models as `technical_ready`** and prints:

```text
STEP 3 COMPLETE FOR ALL SIX: YES - technical checks only
```

If either model fails again, Step 3 remains incomplete. Read its new result; a history-capacity or retrieval failure is a different issue from the earlier length failures. This update is prepared and tested offline, but its actual model results depend on your GPU run.

A Step 3 pass means the selected model interfaces passed technical tests, including constructed full-history fixtures. It does not mean that 24 agents have lived through the real seven-day experiment. Step 4 checks the dispositions; building and testing the full society comes later.

## Implementation references

Ollama accepts a JSON schema through the request's `format` field: [Ollama structured outputs](https://docs.ollama.com/capabilities/structured-outputs). The pattern uses anchored groups, explicit character classes and bounded repetition from the supported grammar subset, avoiding shorthand whitespace classes and lookarounds: [upstream JSON-schema grammar converter](https://github.com/ggml-org/llama.cpp/blob/master/common/json-schema-to-grammar.cpp). The local validator remains authoritative if a particular installed runtime does not enforce a constraint.
