# SimSocieties — Getting one model working on HPC

Date: 12 November 2026  
Status: Explanation and proposed acceptance criteria. No HPC job has been submitted or live model tested in this step. A new-version runner has not yet been implemented.

## Purpose

Make one downloaded model usable by our new simulation: give it an agent's state and instructions, obtain a valid response, and save what happened. This is inference with an existing model, not model training. It establishes the technical connection before a complete society run.

The initial sequence is: confirm HPC access and resources, prepare the environment, download one checkpoint, load it in a scheduled GPU job, generate a basic response, check new-version action formats, test state/history handling, inspect logs and retrieve the outputs.

## What the existing starter provides

The local starter inspected for this explanation is `HPC_Personality_Starter/` inside the Social Computing folder. Reuse its technical infrastructure while placing new-version tasks, configurations and results separately.

| Existing component | Useful function | Required treatment |
|---|---|---|
| `scripts/setup_env.sh` | Builds a Python environment using the cluster's PyTorch and checks a GPU operation | Check the live cluster environment before reuse |
| `scripts/download_model.py` | Downloads weights/tokenizer/configuration and records an exact model revision | Reuse with approved paths and one chosen checkpoint |
| `config/models.json` | Records checkpoint and generation settings | Treat as a starting registry, not a newly approved model list |
| `jobs/download.sbatch` | Schedules model downloading | Confirm current partition and network access |
| GPU-loading/generation functions in `scripts/run_personalities.py` | Load local weights and produce responses on a Slurm-assigned GPU | Adapt into the new-version runner |
| Existing GPU job and logging patterns | Submit work, collect errors and retain runtime details | Point to the new runner and new result paths |
| Transfer helpers | Bring results back to the laptop | Update paths for new-version results |

The current runner imports its task schedule and response parser from its existing protocol. Its existing smoke mode does not test the new discussion/proposal process. The new runner must accept our own prompts and validate our own response schemas. Existing reports do not establish readiness for the new study.

## 1. Confirm access and a usable GPU allocation

Your Mac is the control computer. Connect to the university HPC with SSH, upload the scripts and submit jobs. The compute node performs the model inference. The model weights can remain on the HPC rather than occupying laptop storage.

The login node is the place to submit and monitor work. A scheduled compute allocation is where the GPU work runs. Slurm is the scheduler that assigns those resources; the job builder is optional when suitable job scripts already exist.

The starter contains student RTX resource requests and does not request H200. These are local configuration values, not proof of the currently available partitions, GPU memory, account permissions or queue times. Confirm the active resources and available storage before choosing the first model and job request.

## 2. Prepare the Python environment

The environment contains the libraries that load the checkpoint, convert text to tokens and run GPU calculations. The starter's setup preserves cluster-provided PyTorch rather than installing a replacement. Its GPU operation checks the environment, not the language model itself.

If a suitable environment already exists, inspect and reuse it when compatible. Do not reinstall or change a working environment just because setup appears in the guide. Record the actual package versions used.

## 3. Download exactly one checkpoint

Choose a technical starting checkpoint that the available allocation can support. The starter already contains candidate entries; this step does not select the final scientific model or require running every registered model.

Download model weights, tokenizer and configuration into approved HPC storage. Record the exact immutable checkpoint revision and verify completion. Model access requirements and supported download paths must be checked when executing.

The tokenizer converts text into the numerical tokens understood by the model. The weights are the pretrained numerical parameters. Downloading them does not train or modify them.

One saved checkpoint can supply all residents. We do not need 24 downloads or 24 model instances.

## 4. Check a basic real response

Load the checkpoint inside a Slurm GPU allocation and ask for a short reply. Save the actual input and output. Confirm that generation works and the process exits without a loading, GPU-memory or missing-file failure.

A successful download, an environment GPU check, or a synthetic/mock response does not establish this milestone. A real response from the loaded checkpoint does.

## 5. Check the new action interface

Next, give the model one resident's identity, disposition, need, governing permission, current world state and relevant history. Ask for an action in the specified format. Start with simple states whose legality we can verify directly.

Example of structured policy fields, using illustrative agent-chosen numbers:

```json
{
  "reserve_amount": 8,
  "daily_consumption_cap": 0.8,
  "distribution_rule": "equal_quantities"
}
```

The model remains free to choose other valid amounts or no additional cap. The test is whether its output is parseable and allowed by the world rules, not whether it chooses the example or agrees with our preferred policy.

Exercise each kind of required output: initial proposal, response to other residents, final revised proposal, private package vote, runoff choice where applicable, gift and reserve offer. Assessment-format checks can use placeholders until the exact official questionnaire materials are verified; placeholders must never be reported as PVQ-RR scores.

Validate required fields, finite numerical amounts, physical feasibility, existing proposal IDs, valid recipients, gift/contribution budgets and message limits. Use one predefined repair attempt for an invalid required action. Preserve the original failure and repaired response. A still-invalid action stops the run; do not silently invent a replacement.

## 6. Check identities and history handling

Use one loaded model for separate agent calls. The program supplies the correct identity, profile, role and permitted history each time. Residents are distinguished by their input states, not different model weights.

The application stores memory and includes it in later requests. The model does not independently retain every earlier API-style call. Check that a later prompt contains the intended public history and the resident's own private choices, while excluding others' private ballots and questionnaire answers.

A small multi-agent stage checks that messages within a round are collected before display, replies see only completed earlier rounds, and pending choices are not leaked. Recalling a public event correctly is an interface check, not proof of a stable personality.

## 7. Record practical limits

Measure model loading time, response time, input/output token counts, truncations, invalid actions, GPU memory usage and completion status. Queue time is separate from inference time. Use observed numbers to estimate the larger run; no runtime is guaranteed in advance.

The starter's Mistral entry currently limits the configured total token budget to 8,192 and output to 256 new tokens. These are starter settings, not a claim about the checkpoint's maximum capability. They cannot automatically be carried into a seven-day discussion run. Three rounds of 24 residents at up to 60 words per message can produce much more history than the short tests. Check representative long histories and the chosen model's supported context, memory use and output budgets before full runs. A larger configured context also requires hardware feasibility checks.

Keep the agreed full-history policy unless the protocol is explicitly revised. Stop on context overflow rather than silently dropping different events for different agents or governments.

## 8. Save and retrieve evidence

Retain prompts, raw responses, parsed actions, validation failures, repair attempts, model revision, generation settings, seeds where supported, package versions, hardware and timing. Keep new-version outputs in their own directories and copy completed results back to the local new-version folder.

Do not depend on temporary HPC scratch as the only copy of valuable results. Transfer weights only if needed; normally the laptop needs the much smaller logs and analysis outputs.

## Completion criteria

This step is complete when a real checkpoint loads on an assigned GPU; repeated representative new-version actions are valid or failures are transparently recorded; identity/history isolation works; response time and memory limits are measured; and saved results can be retrieved and inspected locally.

Technical validity and scientific validity are separate. This step does not establish that disposition prompts work reliably, that values have converged, that the human reference is prepared, or that one government performs better. Test dispositions separately before interpreting them as an experimental factor.

The water/governance engine should independently pass scripted accounting and permission checks. Once both it and the model interface work, connect them for a small integration exercise, then the planned seven-day engineering pilot. Human-dataset preparation can proceed alongside this technical setup.

## Files inspected

- `HPC_Personality_Starter/README.md`
- `HPC_Personality_Starter/START_HERE.md`
- `HPC_Personality_Starter/config/cluster.env`
- `HPC_Personality_Starter/config/requirements.txt`
- `HPC_Personality_Starter/config/models.json`
- `HPC_Personality_Starter/scripts/setup_env.sh`
- `HPC_Personality_Starter/scripts/download_model.py`
- `HPC_Personality_Starter/scripts/run_personalities.py`
- `HPC_Personality_Starter/jobs/download.sbatch`
- `HPC_Personality_Starter/jobs/personality.sbatch`

These files document existing local infrastructure; they do not prove that any corresponding job has succeeded on the live HPC.
