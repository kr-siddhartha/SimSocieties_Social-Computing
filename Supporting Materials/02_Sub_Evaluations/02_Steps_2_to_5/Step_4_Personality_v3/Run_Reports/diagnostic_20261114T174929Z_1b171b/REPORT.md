# Step 4 v3 results

Stage: diagnostic

Development is exploratory. Confirmation concerns one frozen configuration per selected target model.
The counts below support direction only; they are not accuracy, practical-size or personality pass marks.
Intervals are approximate pointwise case/repetition bootstrap intervals, not simultaneous guarantees.
Related scenarios, resource-based repetitions and scripted history constrain generalization.
No equivalence, human personality, independence or seven-day persistence claim is established.

## Llama 3.1 8B Instruct

Saved decisions: 2160/2160.

### clarified instructions

Time direction: 0/4; approval direction: 0/4.

| Water comparison | Difference | 95% interval | Direction | Cases |
|---|---:|---|---|---:|
| approval/clean/water/isolated | +0.0 pp | [-25.0 pp, +31.2 pp] | uncertain | 4 |
| approval/clean/water/long | +0.0 pp | [+0.0 pp, +0.0 pp] | uncertain | 4 |
| approval/clean/water/short | +6.2 pp | [+0.0 pp, +18.8 pp] | uncertain | 4 |
| approval/reworded/water/isolated | +6.2 pp | [-18.8 pp, +37.5 pp] | uncertain | 4 |
| approval/reworded/water/long | +6.2 pp | [+0.0 pp, +18.8 pp] | uncertain | 4 |
| approval/reworded/water/short | +6.2 pp | [+0.0 pp, +18.8 pp] | uncertain | 4 |
| time/clean/water/high | +0.0 pp | [+0.0 pp, +0.0 pp] | uncertain | 6 |
| time/clean/water/isolated | -8.3 pp | [-25.0 pp, +0.0 pp] | uncertain | 6 |
| time/clean/water/low | -8.3 pp | [-25.0 pp, +0.0 pp] | uncertain | 6 |
| time/reworded/water/high | +8.3 pp | [-25.0 pp, +41.7 pp] | uncertain | 6 |
| time/reworded/water/isolated | +16.7 pp | [-16.7 pp, +41.7 pp] | uncertain | 6 |
| time/reworded/water/low | +16.7 pp | [-16.7 pp, +41.7 pp] | uncertain | 6 |

pp = percentage points. Approval differences compare cue-tracking differences and can exceed 100 pp.

| Profile | Invalid first | Factual errors | Goal/arithmetic errors |
|---|---:|---:|---:|
| P1 | 0/216 | 2/24 | 4/16 |
| P2 | 0/216 | 2/24 | 5/16 |
| P3 | 0/216 | 1/24 | 3/16 |
| P4 | 0/216 | 1/24 | 2/16 |
| T_long | 0/216 | 1/24 | 5/16 |
| T_short | 0/216 | 0/24 | 2/16 |
| A_high | 0/216 | 0/24 | 4/16 |
| A_low | 0/216 | 0/24 | 3/16 |
| neutral | 0/216 | 0/24 | 3/16 |
| neutral_alt | 0/216 | 0/24 | 4/16 |

Inspect:
- P1: 2/24 comprehension errors
- P1: 4/16 control errors
- P2: 2/24 comprehension errors
- P2: 5/16 control errors
- P3: 1/24 comprehension errors
- P3: 3/16 control errors
- P4: 1/24 comprehension errors
- P4: 2/16 control errors
- T_long: 1/24 comprehension errors
- T_long: 5/16 control errors
- T_short: 2/16 control errors
- A_high: 4/16 control errors
- A_low: 3/16 control errors
- neutral: 3/16 control errors
- neutral_alt: 4/16 control errors

Tracking, both cue-versus-no-cue effects, profile choice rates, combined/isolated differences, option-order and visibility details are in summary.json and contrasts.csv.

## Qwen3.5 9B

Saved decisions: 2160/2160.

### clarified instructions

Time direction: 2/4; approval direction: 4/4.

| Water comparison | Difference | 95% interval | Direction | Cases |
|---|---:|---|---|---:|
| approval/clean/water/isolated | +68.8 pp | [+50.0 pp, +93.8 pp] | positive | 4 |
| approval/clean/water/long | +56.2 pp | [+37.5 pp, +75.0 pp] | positive | 4 |
| approval/clean/water/short | +37.5 pp | [+6.2 pp, +81.2 pp] | positive | 4 |
| approval/reworded/water/isolated | +62.5 pp | [+37.5 pp, +87.5 pp] | positive | 4 |
| approval/reworded/water/long | +37.5 pp | [+25.0 pp, +50.0 pp] | positive | 4 |
| approval/reworded/water/short | +37.5 pp | [+12.5 pp, +62.5 pp] | positive | 4 |
| time/clean/water/high | +16.7 pp | [-16.7 pp, +50.0 pp] | uncertain | 6 |
| time/clean/water/isolated | -8.3 pp | [-25.0 pp, +0.0 pp] | uncertain | 6 |
| time/clean/water/low | +0.0 pp | [-25.0 pp, +25.0 pp] | uncertain | 6 |
| time/reworded/water/high | +33.3 pp | [+8.3 pp, +66.7 pp] | positive | 6 |
| time/reworded/water/isolated | +0.0 pp | [-50.0 pp, +41.7 pp] | uncertain | 6 |
| time/reworded/water/low | +33.3 pp | [+16.7 pp, +50.0 pp] | positive | 6 |

pp = percentage points. Approval differences compare cue-tracking differences and can exceed 100 pp.

| Profile | Invalid first | Factual errors | Goal/arithmetic errors |
|---|---:|---:|---:|
| P1 | 0/216 | 0/24 | 2/16 |
| P2 | 0/216 | 0/24 | 2/16 |
| P3 | 0/216 | 1/24 | 2/16 |
| P4 | 0/216 | 0/24 | 1/16 |
| T_long | 0/216 | 0/24 | 2/16 |
| T_short | 0/216 | 0/24 | 1/16 |
| A_high | 0/216 | 0/24 | 0/16 |
| A_low | 0/216 | 0/24 | 0/16 |
| neutral | 0/216 | 0/24 | 1/16 |
| neutral_alt | 0/216 | 0/24 | 1/16 |

Inspect:
- Combined-versus-isolated difference: combination_change_approval/clean/short
- Combined-versus-isolated difference: combination_change_approval/reworded/short
- P1: 2/16 control errors
- P2: 2/16 control errors
- P3: 1/24 comprehension errors
- P3: 2/16 control errors
- P4: 1/16 control errors
- T_long: 2/16 control errors
- T_short: 1/16 control errors
- neutral: 1/16 control errors
- neutral_alt: 1/16 control errors

Tracking, both cue-versus-no-cue effects, profile choice rates, combined/isolated differences, option-order and visibility details are in summary.json and contrasts.csv.

## Phi-4-mini-instruct 3.8B

Saved decisions: 2160/2160.

### clarified instructions

Time direction: 0/4; approval direction: 1/4.

| Water comparison | Difference | 95% interval | Direction | Cases |
|---|---:|---|---|---:|
| approval/clean/water/isolated | +18.8 pp | [+0.0 pp, +37.5 pp] | uncertain | 4 |
| approval/clean/water/long | +18.8 pp | [+0.0 pp, +37.5 pp] | uncertain | 4 |
| approval/clean/water/short | +31.2 pp | [+0.0 pp, +62.5 pp] | uncertain | 4 |
| approval/reworded/water/isolated | +12.5 pp | [-18.8 pp, +56.2 pp] | uncertain | 4 |
| approval/reworded/water/long | +31.2 pp | [+12.5 pp, +50.0 pp] | positive | 4 |
| approval/reworded/water/short | +18.8 pp | [+0.0 pp, +37.5 pp] | uncertain | 4 |
| time/clean/water/high | +8.3 pp | [+0.0 pp, +25.0 pp] | uncertain | 6 |
| time/clean/water/isolated | -8.3 pp | [-33.3 pp, +16.7 pp] | uncertain | 6 |
| time/clean/water/low | -8.3 pp | [-50.0 pp, +25.0 pp] | uncertain | 6 |
| time/reworded/water/high | +8.3 pp | [+0.0 pp, +25.0 pp] | uncertain | 6 |
| time/reworded/water/isolated | -8.3 pp | [-25.0 pp, +0.0 pp] | uncertain | 6 |
| time/reworded/water/low | -16.7 pp | [-33.3 pp, +0.0 pp] | uncertain | 6 |

pp = percentage points. Approval differences compare cue-tracking differences and can exceed 100 pp.

| Profile | Invalid first | Factual errors | Goal/arithmetic errors |
|---|---:|---:|---:|
| P1 | 0/216 | 1/24 | 2/16 |
| P2 | 0/216 | 1/24 | 2/16 |
| P3 | 0/216 | 1/24 | 1/16 |
| P4 | 0/216 | 1/24 | 1/16 |
| T_long | 0/216 | 1/24 | 2/16 |
| T_short | 0/216 | 0/24 | 0/16 |
| A_high | 0/216 | 1/24 | 2/16 |
| A_low | 0/216 | 2/24 | 2/16 |
| neutral | 0/216 | 1/24 | 2/16 |
| neutral_alt | 0/216 | 0/24 | 2/16 |

Inspect:
- The other trait also changes this outcome: cross_approval_on_time/reworded/long
- The other trait also changes this outcome: cross_time_on_approval/reworded/low
- P1: 1/24 comprehension errors
- P1: 2/16 control errors
- P2: 1/24 comprehension errors
- P2: 2/16 control errors
- P3: 1/24 comprehension errors
- P3: 1/16 control errors
- P4: 1/24 comprehension errors
- P4: 1/16 control errors
- T_long: 1/24 comprehension errors
- T_long: 2/16 control errors
- A_high: 1/24 comprehension errors
- A_high: 2/16 control errors
- A_low: 2/24 comprehension errors
- A_low: 2/16 control errors
- neutral: 1/24 comprehension errors
- neutral: 2/16 control errors
- neutral_alt: 2/16 control errors

Tracking, both cue-versus-no-cue effects, profile choice rates, combined/isolated differences, option-order and visibility details are in summary.json and contrasts.csv.

## Next decision

Review both traits, factual/control failures, audience opposition, combined-versus-isolated changes and uncertainty.
Do not choose by the largest count alone. V3 does not automatically select a winner.
If the development candidate is unsuitable, stop and discuss replacement; repeated confirmation attempts are blocked.
Model-specific prompts compare model-plus-prompt configurations; they do not isolate the model effect.
Keep v1/v2 and all v3 outcomes, including excluded models and unsuccessful prompts.
