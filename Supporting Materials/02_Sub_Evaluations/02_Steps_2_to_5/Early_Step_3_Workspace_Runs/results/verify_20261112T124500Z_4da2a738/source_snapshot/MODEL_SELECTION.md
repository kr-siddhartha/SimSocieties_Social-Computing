# Six-model pilot selection and finishing step 3

Selected 12 November 2026. These are practical candidates for this experiment and PC, not demonstrated winners on SimSocieties or a global ranking of models.

## Recommended six

| Model | Weight licence | Approximate Q4_K_M download | Why include it |
|---|---|---:|---|
| [Qwen3.5 9B](https://huggingface.co/Qwen/Qwen3.5-9B) | Apache 2.0 | 6.6 GB | Current compact Qwen family with a hybrid architecture; use text only and a recorded non-thinking mode where supported. |
| [Ministral 3 8B Instruct](https://huggingface.co/mistralai/Ministral-3-8B-Instruct-2512) | Apache 2.0 | 6.0 GB | Mistral family; instruction and JSON support are relevant to structured decisions. Use text only. |
| [Granite 4.1 8B](https://huggingface.co/ibm-granite/granite-4.1-8b) | Apache 2.0 | 5.3 GB | IBM family; instruction following and structured output support. |
| [OLMo 3 7B Instruct](https://huggingface.co/allenai/Olmo-3-7B-Instruct) | Apache 2.0 | 4.5 GB | Ai2 family with open research materials; select Instruct rather than Think. |
| [Phi-4-mini-instruct](https://huggingface.co/microsoft/Phi-4-mini-instruct) | MIT | 2.5 GB | A compact Microsoft-family candidate; use Instruct rather than the separate reasoning checkpoint. |
| [Gemma 4 E4B Instruct](https://huggingface.co/google/gemma-4-E4B-it) | Apache 2.0 | 6.6 GB | Current compact Google family with instruction and system-prompt support. E4B is an effective parameter label; its language weights contain about 7.5B parameters. Use text only. |

Exact proposed runtime references and source URLs are in `config/recommended_six_models.json`. Download sizes refer to the runtime listings linked in the registry, rounded; they are not GPU memory estimates. Together these downloads are about 32 GB before existing-model reuse and logs. They are not all installed or tested by this recommendation.

The main criterion is a manageable, diverse research pilot: six families, general instruction variants, and permissively licensed weights. Phi is smaller than the others, so differences cannot be attributed purely to model family. Record model size, training and quantization as part of the interpretation.

The licences allow free local use subject to their terms. Availability of weights under Apache/MIT is different from complete openness of all training data and procedures. Do not claim all six meet a particular formal definition of open-source AI without a separate assessment.

Llama stays as our technical starting baseline. Its existing results remain useful. Its custom Meta licence differs from Apache/MIT, so it is not included in this six-model permissively licensed shortlist.

## Current software scope

The current `step3.py` still targets Llama only. **Do not put these six names into `local_model.json` and run it unchanged.** Each new model needs a verified native prompt format, tokenizer/context handling, generation settings and version lock. The recommendation registry does not implement these adapters and does not download or run a model.

Run one model at a time on the RTX 5070, and four separate resident requests for that model. Save residents' histories outside the model, then move to the next model. Publish a round only after all 24 residents have responded. This preserves the intended simultaneous-round procedure even when requests are computed sequentially.

## What remains for Llama

1. The memory audit was clarified in version 1.1 and passed for all four assembly residents on the real rerun. The run then failed at a council reply that remained above 60 words after repair. Version 1.2 provides counted length feedback and a conservative shortening target for the one permitted repair; the actual 60-word limit is unchanged. The old failed results are retained. Rerun `05_memory_checks.cmd`, then review the result before declaring that suite passed.
2. Existing context probes measured at most 5,381 actual input tokens, despite allocating a 32,768-token window. The large seven-day fixture was not sent. Implement exact tokenizer-based counting and test substantially longer representative inputs without dropping events; record the measured feasible limit. The current conservative byte guard remains in place until that work is verified. Rerunning the existing `06` alone does not resolve this limitation.
3. Complete the same real-model interface tests for each of the six selected candidates once their adapters are ready. Technical checks do not replace the later personality and questionnaire pilots.

The full 24-resident, seven-day experiment belongs to the later implemented simulator and end-to-end pilot. It is not required to pretend that step 3 already ran a complete society. Before that pilot, establish that its full-history procedure fits and runs affordably, or formally revise that procedure.

## Immediate next action

Keep Ollama running and rerun **`05_memory_checks.cmd`** with version 1.1. The revised instructions have been checked offline only; successful retrieval on the real model is not yet established. There is no need to redownload Llama or repeat the successful smoke/action tests solely for this audit wording change.
