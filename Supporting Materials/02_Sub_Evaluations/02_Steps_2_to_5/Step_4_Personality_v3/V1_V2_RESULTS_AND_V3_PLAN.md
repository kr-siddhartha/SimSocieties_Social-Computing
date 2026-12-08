# Why Step 4 v3 exists

This record uses the completed v1 and v2 confirmation runs, whose original files remain unchanged.

V1 used the original disposition sentences, 8 timing cases (4 points, 4 personal water), 4 approval cases and 2 controls. Confirmation used 10 repetitions, 3 task presentations, 5 profiles including neutral: 7,800 decisions/model, 46,800 total.

V1's registered project criteria required every primary interval's lower bound to exceed 0.10, invalid first responses at most 1%, and control errors at most 5%. These were project screening choices, not literature-established personality cutoffs.

V2 compared original/revised wording in development and confirmed the same revised wording across all six. It expanded water cases, added no-cue and alternate-neutral conditions, 6 factual and 4 control questions, and reported direction separately from diagnostic problems. Confirmation used 3 repetitions, 3 presentations and 6 profiles: 10,152 decisions/model, 60,912 total. It imposed no universal minimum-effect/error-rate pass threshold.

| Model | V1 registered result | V2 time supported | V2 approval supported | V2 factual/control errors for P1-P4 |
|---|---|---:|---:|---|
| Llama | Needs review | 0/6 | 0/6 | 45/432 factual; 67/288 control |
| Qwen | Met registered checks | 0/6 | 5/6 | 6/432 factual; 28/288 control |
| Ministral | Strong effects, control errors | 6/6 | 6/6 | 42/432 factual; 83/288 control |
| Granite | Two approval comparisons missed margin | 5/6 | 6/6 | 0/432 factual; 0/288 control |
| Phi | Weak approval and other uncertain effects | 1/6 | 1/6 | 12/432 factual; 37/288 control |
| Gemma | One approval comparison missed margin | 6/6 | 5/6 | 0/432 factual; 15/288 control |

Supported counts describe approximate directional intervals, not accuracy or validated pass marks. These versions changed several experimental components, so their counts are not directly interchangeable.

The exact model digests and main generation settings were the same across v1/v2. Prompt wording, scenarios, seeds, repetitions and evaluation rules changed. Qwen also had positive water-only time contrasts in v1; immediate replacement would ignore this diagnostic evidence.

V3 therefore starts with a small common-case prompt comparison for Llama, Qwen and Phi. It then isolates each trait and checks combined conditions for the clarified candidate. The other three models receive reference comparisons. No models are downloaded, replaced or fine-tuned automatically.

Keep successful and unsuccessful results. Choose a configuration or exclude a target after development review, record why, then use the fresh holdout once. If targeted v3 development remains unsuitable, discuss replacement rather than repeat confirmations until something looks favourable.

Granite and Gemma remain provisional engineering candidates. Ministral's strong separation still requires its error/opposition problems to be understood. No v2 model has been certified as human-like, independent on the two axes, or stable through seven days of real interaction.
