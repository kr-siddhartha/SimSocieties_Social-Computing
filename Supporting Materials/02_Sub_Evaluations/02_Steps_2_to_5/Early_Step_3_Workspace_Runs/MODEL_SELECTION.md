# Final six-model selection: Llama plus five

Confirmed 12 November 2026. This replaces the previous list: Llama remains included, and Microsoft Phi-4-mini-instruct replaces OLMo at the user's request. Selection is final for pilot preparation; scientific inclusion remains conditional on the technical and measurement checks.

| Model | Provider | Weight licence | Approximate Q4_K_M download | Agents |
|---|---|---|---:|---:|
| [Llama 3.1 8B Instruct](https://ollama.com/library/llama3.1:8b-instruct-q4_K_M) | Meta | Llama 3.1 Community | 4.92 GB | 4 |
| [Qwen3.5 9B](https://ollama.com/library/qwen3.5:9b-q4_K_M) | Qwen | Apache 2.0 | 6.6 GB | 4 |
| [Ministral 3 8B Instruct](https://ollama.com/library/ministral-3:8b-instruct-2512-q4_K_M) | Mistral AI | Apache 2.0 | 6.0 GB | 4 |
| [Granite 4.1 8B](https://ollama.com/library/granite4.1:8b-q4_K_M) | IBM | Apache 2.0 | 5.3 GB | 4 |
| [Phi-4-mini-instruct 3.8B](https://ollama.com/library/phi4-mini:3.8b-q4_K_M) | Microsoft | MIT | 2.5 GB | 4 |
| [Gemma 4 E4B Instruct](https://ollama.com/library/gemma4:e4b-it-q4_K_M) | Google DeepMind | Apache 2.0 | 6.6 GB | 4 |
| **Total** | **Six distinct families** | | **About 32 GB** | **24** |

Exact runtime references and upstream model cards are in `config/recommended_six_models.json`. Download sizes are rounded disk sizes from the linked listings, not total GPU memory estimates. Additional disk use depends on reuse of installed files.

## Rationale and licences

This keeps the tested Llama starting model and five other distinct families with instruction/chat capabilities. Microsoft Phi-4-mini is a smaller 3.8B model than the other candidates; acknowledge this size difference when comparing agents and do not attribute every difference solely to provider or model family. Gemma's E4B label means effective parameters; its language weights contain about 7.5B parameters.

This is a practical research selection, not a demonstrated ranking on SimSocieties. Report differences in training, architecture, size and quantization when interpreting results.

All six permit free local use subject to their licence terms. Llama has a custom Meta open-weight licence; four others have Apache-2.0 weight licences, and Microsoft Phi has an MIT licence. Describe the set as free locally runnable open-weight models. Do not describe all six as Apache/MIT licensed or assume all training data and procedures are fully open.

## Agent assignment and execution

Assign four residents per model, one for each disposition profile, making 24 residents. Match this composition across governments and balance office assignments across independent repeated blocks. Four interacting residents per model are not four independent society replications.

Use text-only inputs for every model. Pilot recorded non-thinking modes where officially supported; model reasoning mode is distinct from the long/short-term resident disposition.

Load one model at a time on the RTX 5070 and process its four resident requests separately. Save each resident's history in the program. Publish a discussion round only after all 24 responses are collected.

## Current software and test status

The original `step3.py` remains Llama-specific. The new **`finish_step3.py`** now implements the completion route for all six: explicit legacy Llama prompts, native Ollama per-model chat rendering for the other five, per-model version locks, disabled truncation/shifting and real-model checks. See **[FINISH_STEP3.md](FINISH_STEP3.md)**. The implementation has been checked offline; each model's actual GPU results still determine readiness.

Llama passed the real GPU smoke and action checks. Its revised memory run completed all 60 cases with two successful repairs, including 12 audits across three governments. See [the successful memory report](results/memory_20261112T124619Z_1231b905/REPORT.md). No repeat of script 05 is currently needed.

The stronger history test is now prepared in `finish_step3.py` and `history_fixtures.py`. It uses the runtime's native tokenization, verifies oversized-input rejection, explicitly disables input truncation and context shifting, and records actual processed token counts. It exercises 1/3/7-day constructed fixtures, including the full 504-message discussion budget, with beginning/middle/end retrieval and legal actions. It does not silently remove events. Its real-model result is pending your run of button 09 for Llama and button 10 for the other five. Repeating the old script 06 is unnecessary for this extension.

For the other five models, the adapted setup, smoke, action, privacy/history and stronger capacity code is ready for the team to run. The selection update does not itself download models or run inference. The full 24-agent seven-day experiment belongs to the later simulator and end-to-end pilot. Follow the overall workplan for the disposition and measurement checks before interpreting the repeated main-study experiments.
