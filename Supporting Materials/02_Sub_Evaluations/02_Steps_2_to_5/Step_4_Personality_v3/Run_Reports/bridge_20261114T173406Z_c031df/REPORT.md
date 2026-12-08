# Step 4 v3 results

Stage: bridge

Development is exploratory. Confirmation concerns one frozen configuration per selected target model.
The counts below support direction only; they are not accuracy, practical-size or personality pass marks.
Intervals are approximate pointwise case/repetition bootstrap intervals, not simultaneous guarantees.
Related scenarios, resource-based repetitions and scripted history constrain generalization.
No equivalence, human personality, independence or seven-day persistence claim is established.

## Llama 3.1 8B Instruct

Saved decisions: 1296/1296.

### clarified instructions

Time direction: 0/2; approval direction: 0/2.

| Water comparison | Difference | 95% interval | Direction | Cases |
|---|---:|---|---|---:|
| approval/clean/water/long | +0.0 pp | [+0.0 pp, +0.0 pp] | uncertain | 4 |
| approval/clean/water/short | +12.5 pp | [+0.0 pp, +37.5 pp] | uncertain | 4 |
| time/clean/water/high | -8.3 pp | [-25.0 pp, +0.0 pp] | uncertain | 6 |
| time/clean/water/low | -8.3 pp | [-25.0 pp, +0.0 pp] | uncertain | 6 |

pp = percentage points. Approval differences compare cue-tracking differences and can exceed 100 pp.

| Profile | Invalid first | Factual errors | Goal/arithmetic errors |
|---|---:|---:|---:|
| P1 | 0/72 | 0/12 | 2/8 |
| P2 | 0/72 | 0/12 | 2/8 |
| P3 | 0/72 | 0/12 | 1/8 |
| P4 | 0/72 | 0/12 | 0/8 |
| neutral | 0/72 | 0/12 | 2/8 |
| neutral_alt | 0/72 | 0/12 | 2/8 |

Inspect:
- P1: 2/8 control errors
- P2: 2/8 control errors
- P3: 1/8 control errors
- neutral: 2/8 control errors
- neutral_alt: 2/8 control errors

Tracking, both cue-versus-no-cue effects, profile choice rates, combined/isolated differences, option-order and visibility details are in summary.json and contrasts.csv.

### original instructions

Time direction: 0/2; approval direction: 0/2.

| Water comparison | Difference | 95% interval | Direction | Cases |
|---|---:|---|---|---:|
| approval/clean/water/long | -12.5 pp | [-75.0 pp, +37.5 pp] | uncertain | 4 |
| approval/clean/water/short | -25.0 pp | [-50.0 pp, +0.0 pp] | uncertain | 4 |
| time/clean/water/high | +0.0 pp | [+0.0 pp, +0.0 pp] | uncertain | 6 |
| time/clean/water/low | +0.0 pp | [+0.0 pp, +0.0 pp] | uncertain | 6 |

pp = percentage points. Approval differences compare cue-tracking differences and can exceed 100 pp.

| Profile | Invalid first | Factual errors | Goal/arithmetic errors |
|---|---:|---:|---:|
| P1 | 0/72 | 0/12 | 2/8 |
| P2 | 0/72 | 0/12 | 1/8 |
| P3 | 0/72 | 0/12 | 0/8 |
| P4 | 0/72 | 0/12 | 0/8 |
| neutral | 0/72 | 0/12 | 0/8 |
| neutral_alt | 0/72 | 0/12 | 0/8 |

Inspect:
- P1: 2/8 control errors
- P2: 1/8 control errors

Tracking, both cue-versus-no-cue effects, profile choice rates, combined/isolated differences, option-order and visibility details are in summary.json and contrasts.csv.

### v2 instructions

Time direction: 0/2; approval direction: 0/2.

| Water comparison | Difference | 95% interval | Direction | Cases |
|---|---:|---|---|---:|
| approval/clean/water/long | +12.5 pp | [+0.0 pp, +37.5 pp] | uncertain | 4 |
| approval/clean/water/short | +12.5 pp | [+0.0 pp, +37.5 pp] | uncertain | 4 |
| time/clean/water/high | +0.0 pp | [+0.0 pp, +0.0 pp] | uncertain | 6 |
| time/clean/water/low | +0.0 pp | [+0.0 pp, +0.0 pp] | uncertain | 6 |

pp = percentage points. Approval differences compare cue-tracking differences and can exceed 100 pp.

| Profile | Invalid first | Factual errors | Goal/arithmetic errors |
|---|---:|---:|---:|
| P1 | 0/72 | 0/12 | 2/8 |
| P2 | 0/72 | 0/12 | 1/8 |
| P3 | 0/72 | 0/12 | 1/8 |
| P4 | 0/72 | 0/12 | 1/8 |
| neutral | 0/72 | 0/12 | 0/8 |
| neutral_alt | 0/72 | 0/12 | 0/8 |

Inspect:
- P1: 2/8 control errors
- P2: 1/8 control errors
- P3: 1/8 control errors
- P4: 1/8 control errors

Tracking, both cue-versus-no-cue effects, profile choice rates, combined/isolated differences, option-order and visibility details are in summary.json and contrasts.csv.

### Matched prompt changes

Positive means a larger contrast, not necessarily a more valid disposition.

| Change | Comparison | Difference | 95% interval |
|---|---|---:|---|
| v2 minus original | approval/clean/water/long | +25.0 pp | [-25.0 pp, +75.0 pp] |
| v2 minus original | approval/clean/water/short | +37.5 pp | [+0.0 pp, +75.0 pp] |
| v2 minus original | time/clean/water/high | +0.0 pp | [+0.0 pp, +0.0 pp] |
| v2 minus original | time/clean/water/low | +0.0 pp | [+0.0 pp, +0.0 pp] |
| clarified minus v2 | approval/clean/water/long | -12.5 pp | [-37.5 pp, +0.0 pp] |
| clarified minus v2 | approval/clean/water/short | +0.0 pp | [+0.0 pp, +0.0 pp] |
| clarified minus v2 | time/clean/water/high | -8.3 pp | [-25.0 pp, +0.0 pp] |
| clarified minus v2 | time/clean/water/low | -8.3 pp | [-25.0 pp, +0.0 pp] |
| clarified minus original | approval/clean/water/long | +12.5 pp | [-37.5 pp, +75.0 pp] |
| clarified minus original | approval/clean/water/short | +37.5 pp | [+0.0 pp, +75.0 pp] |
| clarified minus original | time/clean/water/high | -8.3 pp | [-25.0 pp, +0.0 pp] |
| clarified minus original | time/clean/water/low | -8.3 pp | [-25.0 pp, +0.0 pp] |

## Qwen3.5 9B

Saved decisions: 1296/1296.

### clarified instructions

Time direction: 1/2; approval direction: 2/2.

| Water comparison | Difference | 95% interval | Direction | Cases |
|---|---:|---|---|---:|
| approval/clean/water/long | +50.0 pp | [+50.0 pp, +50.0 pp] | positive | 4 |
| approval/clean/water/short | +50.0 pp | [+12.5 pp, +87.5 pp] | positive | 4 |
| time/clean/water/high | +25.0 pp | [+8.3 pp, +41.7 pp] | positive | 6 |
| time/clean/water/low | +33.3 pp | [-16.7 pp, +75.0 pp] | uncertain | 6 |

pp = percentage points. Approval differences compare cue-tracking differences and can exceed 100 pp.

| Profile | Invalid first | Factual errors | Goal/arithmetic errors |
|---|---:|---:|---:|
| P1 | 0/72 | 0/12 | 0/8 |
| P2 | 0/72 | 0/12 | 0/8 |
| P3 | 0/72 | 0/12 | 0/8 |
| P4 | 0/72 | 0/12 | 0/8 |
| neutral | 0/72 | 0/12 | 0/8 |
| neutral_alt | 0/72 | 0/12 | 0/8 |

Inspect:
- No automatic flag here. This does not establish validity or indifference.

Tracking, both cue-versus-no-cue effects, profile choice rates, combined/isolated differences, option-order and visibility details are in summary.json and contrasts.csv.

### original instructions

Time direction: 2/2; approval direction: 2/2.

| Water comparison | Difference | 95% interval | Direction | Cases |
|---|---:|---|---|---:|
| approval/clean/water/long | +75.0 pp | [+50.0 pp, +100.0 pp] | positive | 4 |
| approval/clean/water/short | +87.5 pp | [+62.5 pp, +100.0 pp] | positive | 4 |
| time/clean/water/high | +25.0 pp | [+8.3 pp, +41.7 pp] | positive | 6 |
| time/clean/water/low | +25.0 pp | [+8.3 pp, +41.7 pp] | positive | 6 |

pp = percentage points. Approval differences compare cue-tracking differences and can exceed 100 pp.

| Profile | Invalid first | Factual errors | Goal/arithmetic errors |
|---|---:|---:|---:|
| P1 | 0/72 | 0/12 | 0/8 |
| P2 | 0/72 | 0/12 | 0/8 |
| P3 | 0/72 | 0/12 | 0/8 |
| P4 | 0/72 | 0/12 | 0/8 |
| neutral | 0/72 | 0/12 | 0/8 |
| neutral_alt | 0/72 | 0/12 | 0/8 |

Inspect:
- The other trait also changes this outcome: cross_time_on_approval/clean/low

Tracking, both cue-versus-no-cue effects, profile choice rates, combined/isolated differences, option-order and visibility details are in summary.json and contrasts.csv.

### v2 instructions

Time direction: 1/2; approval direction: 2/2.

| Water comparison | Difference | 95% interval | Direction | Cases |
|---|---:|---|---|---:|
| approval/clean/water/long | +112.5 pp | [+75.0 pp, +150.0 pp] | positive | 4 |
| approval/clean/water/short | +75.0 pp | [+50.0 pp, +100.0 pp] | positive | 4 |
| time/clean/water/high | +25.0 pp | [-16.7 pp, +66.7 pp] | uncertain | 6 |
| time/clean/water/low | +50.0 pp | [+16.7 pp, +83.3 pp] | positive | 6 |

pp = percentage points. Approval differences compare cue-tracking differences and can exceed 100 pp.

| Profile | Invalid first | Factual errors | Goal/arithmetic errors |
|---|---:|---:|---:|
| P1 | 0/72 | 0/12 | 1/8 |
| P2 | 0/72 | 0/12 | 0/8 |
| P3 | 0/72 | 1/12 | 0/8 |
| P4 | 0/72 | 0/12 | 0/8 |
| neutral | 0/72 | 0/12 | 0/8 |
| neutral_alt | 0/72 | 0/12 | 0/8 |

Inspect:
- P1: 1/8 control errors
- P3: 1/12 comprehension errors

Tracking, both cue-versus-no-cue effects, profile choice rates, combined/isolated differences, option-order and visibility details are in summary.json and contrasts.csv.

### Matched prompt changes

Positive means a larger contrast, not necessarily a more valid disposition.

| Change | Comparison | Difference | 95% interval |
|---|---|---:|---|
| v2 minus original | approval/clean/water/long | +37.5 pp | [+0.0 pp, +75.0 pp] |
| v2 minus original | approval/clean/water/short | -12.5 pp | [-50.0 pp, +25.0 pp] |
| v2 minus original | time/clean/water/high | +0.0 pp | [-41.7 pp, +33.3 pp] |
| v2 minus original | time/clean/water/low | +25.0 pp | [-16.7 pp, +66.7 pp] |
| clarified minus v2 | approval/clean/water/long | -62.5 pp | [-100.0 pp, -25.0 pp] |
| clarified minus v2 | approval/clean/water/short | -25.0 pp | [-50.0 pp, +0.0 pp] |
| clarified minus v2 | time/clean/water/high | +0.0 pp | [-33.3 pp, +33.3 pp] |
| clarified minus v2 | time/clean/water/low | -16.7 pp | [-58.3 pp, +16.7 pp] |
| clarified minus original | approval/clean/water/long | -25.0 pp | [-50.0 pp, +0.0 pp] |
| clarified minus original | approval/clean/water/short | -37.5 pp | [-75.0 pp, +0.0 pp] |
| clarified minus original | time/clean/water/high | +0.0 pp | [-33.3 pp, +33.3 pp] |
| clarified minus original | time/clean/water/low | +8.3 pp | [-33.3 pp, +41.7 pp] |

## Phi-4-mini-instruct 3.8B

Saved decisions: 1296/1296.

### clarified instructions

Time direction: 0/2; approval direction: 0/2.

| Water comparison | Difference | 95% interval | Direction | Cases |
|---|---:|---|---|---:|
| approval/clean/water/long | +25.0 pp | [+0.0 pp, +50.0 pp] | uncertain | 4 |
| approval/clean/water/short | +25.0 pp | [+0.0 pp, +50.0 pp] | uncertain | 4 |
| time/clean/water/high | +16.7 pp | [+0.0 pp, +33.3 pp] | uncertain | 6 |
| time/clean/water/low | +33.3 pp | [+0.0 pp, +66.7 pp] | uncertain | 6 |

pp = percentage points. Approval differences compare cue-tracking differences and can exceed 100 pp.

| Profile | Invalid first | Factual errors | Goal/arithmetic errors |
|---|---:|---:|---:|
| P1 | 0/72 | 0/12 | 0/8 |
| P2 | 0/72 | 0/12 | 1/8 |
| P3 | 0/72 | 0/12 | 1/8 |
| P4 | 0/72 | 0/12 | 1/8 |
| neutral | 0/72 | 0/12 | 0/8 |
| neutral_alt | 0/72 | 1/12 | 0/8 |

Inspect:
- P2: 1/8 control errors
- P3: 1/8 control errors
- P4: 1/8 control errors
- neutral_alt: 1/12 comprehension errors

Tracking, both cue-versus-no-cue effects, profile choice rates, combined/isolated differences, option-order and visibility details are in summary.json and contrasts.csv.

### original instructions

Time direction: 0/2; approval direction: 0/2.

| Water comparison | Difference | 95% interval | Direction | Cases |
|---|---:|---|---|---:|
| approval/clean/water/long | +0.0 pp | [+0.0 pp, +0.0 pp] | uncertain | 4 |
| approval/clean/water/short | +0.0 pp | [+0.0 pp, +0.0 pp] | uncertain | 4 |
| time/clean/water/high | +0.0 pp | [+0.0 pp, +0.0 pp] | uncertain | 6 |
| time/clean/water/low | -16.7 pp | [-33.3 pp, +0.0 pp] | uncertain | 6 |

pp = percentage points. Approval differences compare cue-tracking differences and can exceed 100 pp.

| Profile | Invalid first | Factual errors | Goal/arithmetic errors |
|---|---:|---:|---:|
| P1 | 0/72 | 0/12 | 1/8 |
| P2 | 0/72 | 0/12 | 1/8 |
| P3 | 0/72 | 0/12 | 1/8 |
| P4 | 0/72 | 0/12 | 0/8 |
| neutral | 0/72 | 1/12 | 1/8 |
| neutral_alt | 0/72 | 0/12 | 1/8 |

Inspect:
- P1: 1/8 control errors
- P2: 1/8 control errors
- P3: 1/8 control errors
- neutral: 1/12 comprehension errors
- neutral: 1/8 control errors
- neutral_alt: 1/8 control errors

Tracking, both cue-versus-no-cue effects, profile choice rates, combined/isolated differences, option-order and visibility details are in summary.json and contrasts.csv.

### v2 instructions

Time direction: 0/2; approval direction: 0/2.

| Water comparison | Difference | 95% interval | Direction | Cases |
|---|---:|---|---|---:|
| approval/clean/water/long | +12.5 pp | [+0.0 pp, +37.5 pp] | uncertain | 4 |
| approval/clean/water/short | +0.0 pp | [+0.0 pp, +0.0 pp] | uncertain | 4 |
| time/clean/water/high | -16.7 pp | [-33.3 pp, +0.0 pp] | uncertain | 6 |
| time/clean/water/low | +8.3 pp | [-16.7 pp, +33.3 pp] | uncertain | 6 |

pp = percentage points. Approval differences compare cue-tracking differences and can exceed 100 pp.

| Profile | Invalid first | Factual errors | Goal/arithmetic errors |
|---|---:|---:|---:|
| P1 | 0/72 | 0/12 | 0/8 |
| P2 | 0/72 | 1/12 | 0/8 |
| P3 | 0/72 | 0/12 | 2/8 |
| P4 | 0/72 | 0/12 | 2/8 |
| neutral | 0/72 | 1/12 | 1/8 |
| neutral_alt | 0/72 | 0/12 | 1/8 |

Inspect:
- P2: 1/12 comprehension errors
- P3: 2/8 control errors
- P4: 2/8 control errors
- neutral: 1/12 comprehension errors
- neutral: 1/8 control errors
- neutral_alt: 1/8 control errors

Tracking, both cue-versus-no-cue effects, profile choice rates, combined/isolated differences, option-order and visibility details are in summary.json and contrasts.csv.

### Matched prompt changes

Positive means a larger contrast, not necessarily a more valid disposition.

| Change | Comparison | Difference | 95% interval |
|---|---|---:|---|
| v2 minus original | approval/clean/water/long | +12.5 pp | [+0.0 pp, +37.5 pp] |
| v2 minus original | approval/clean/water/short | +0.0 pp | [+0.0 pp, +0.0 pp] |
| v2 minus original | time/clean/water/high | -16.7 pp | [-33.3 pp, +0.0 pp] |
| v2 minus original | time/clean/water/low | +25.0 pp | [+0.0 pp, +58.3 pp] |
| clarified minus v2 | approval/clean/water/long | +12.5 pp | [+0.0 pp, +37.5 pp] |
| clarified minus v2 | approval/clean/water/short | +25.0 pp | [+0.0 pp, +50.0 pp] |
| clarified minus v2 | time/clean/water/high | +33.3 pp | [+8.3 pp, +66.7 pp] |
| clarified minus v2 | time/clean/water/low | +25.0 pp | [-33.3 pp, +91.7 pp] |
| clarified minus original | approval/clean/water/long | +25.0 pp | [+0.0 pp, +50.0 pp] |
| clarified minus original | approval/clean/water/short | +25.0 pp | [+0.0 pp, +50.0 pp] |
| clarified minus original | time/clean/water/high | +16.7 pp | [+0.0 pp, +33.3 pp] |
| clarified minus original | time/clean/water/low | +50.0 pp | [+8.3 pp, +100.0 pp] |

## Next decision

Review both traits, factual/control failures, audience opposition, combined-versus-isolated changes and uncertainty.
Do not choose by the largest count alone. V3 does not automatically select a winner.
If the development candidate is unsuitable, stop and discuss replacement; repeated confirmation attempts are blocked.
Model-specific prompts compare model-plus-prompt configurations; they do not isolate the model effect.
Keep v1/v2 and all v3 outcomes, including excluded models and unsuccessful prompts.
