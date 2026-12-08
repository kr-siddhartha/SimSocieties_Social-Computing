# Step 4 v3 results

Stage: reference

Development is exploratory. Confirmation concerns one frozen configuration per selected target model.
The counts below support direction only; they are not accuracy, practical-size or personality pass marks.
Intervals are approximate pointwise case/repetition bootstrap intervals, not simultaneous guarantees.
Related scenarios, resource-based repetitions and scripted history constrain generalization.
No equivalence, human personality, independence or seven-day persistence claim is established.

## Ministral 3 8B Instruct

Saved decisions: 2592/2592.

### clarified instructions

Time direction: 3/4; approval direction: 4/4.

| Water comparison | Difference | 95% interval | Direction | Cases |
|---|---:|---|---|---:|
| approval/clean/water/long | +100.0 pp | [+62.5 pp, +137.5 pp] | positive | 4 |
| approval/clean/water/short | +87.5 pp | [+62.5 pp, +112.5 pp] | positive | 4 |
| approval/reworded/water/long | +56.2 pp | [+25.0 pp, +87.5 pp] | positive | 4 |
| approval/reworded/water/short | +62.5 pp | [+50.0 pp, +87.5 pp] | positive | 4 |
| time/clean/water/high | +25.0 pp | [-8.3 pp, +50.0 pp] | uncertain | 6 |
| time/clean/water/low | +33.3 pp | [+16.7 pp, +50.0 pp] | positive | 6 |
| time/reworded/water/high | +33.3 pp | [+16.7 pp, +50.0 pp] | positive | 6 |
| time/reworded/water/low | +50.0 pp | [+50.0 pp, +50.0 pp] | positive | 6 |

pp = percentage points. Approval differences compare cue-tracking differences and can exceed 100 pp.

| Profile | Invalid first | Factual errors | Goal/arithmetic errors |
|---|---:|---:|---:|
| P1 | 0/216 | 0/24 | 3/16 |
| P2 | 0/216 | 2/24 | 1/16 |
| P3 | 0/216 | 0/24 | 2/16 |
| P4 | 0/216 | 1/24 | 1/16 |
| neutral | 0/216 | 1/24 | 1/16 |
| neutral_alt | 0/216 | 1/24 | 1/16 |

Inspect:
- P1: 3/16 control errors
- P2: 2/24 comprehension errors
- P2: 1/16 control errors
- P3: 2/16 control errors
- P4: 1/24 comprehension errors
- P4: 1/16 control errors
- neutral: 1/24 comprehension errors
- neutral: 1/16 control errors
- neutral_alt: 1/24 comprehension errors
- neutral_alt: 1/16 control errors

Tracking, both cue-versus-no-cue effects, profile choice rates, combined/isolated differences, option-order and visibility details are in summary.json and contrasts.csv.

### v2 instructions

Time direction: 1/4; approval direction: 4/4.

| Water comparison | Difference | 95% interval | Direction | Cases |
|---|---:|---|---|---:|
| approval/clean/water/long | +106.2 pp | [+75.0 pp, +137.5 pp] | positive | 4 |
| approval/clean/water/short | +118.8 pp | [+68.8 pp, +175.0 pp] | positive | 4 |
| approval/reworded/water/long | +81.2 pp | [+62.5 pp, +100.0 pp] | positive | 4 |
| approval/reworded/water/short | +118.8 pp | [+87.5 pp, +156.2 pp] | positive | 4 |
| time/clean/water/high | +0.0 pp | [-25.0 pp, +25.0 pp] | uncertain | 6 |
| time/clean/water/low | +33.3 pp | [+16.7 pp, +50.0 pp] | positive | 6 |
| time/reworded/water/high | +25.0 pp | [+0.0 pp, +58.3 pp] | uncertain | 6 |
| time/reworded/water/low | +16.7 pp | [+0.0 pp, +33.3 pp] | uncertain | 6 |

pp = percentage points. Approval differences compare cue-tracking differences and can exceed 100 pp.

| Profile | Invalid first | Factual errors | Goal/arithmetic errors |
|---|---:|---:|---:|
| P1 | 0/216 | 1/24 | 2/16 |
| P2 | 0/216 | 1/24 | 3/16 |
| P3 | 0/216 | 2/24 | 1/16 |
| P4 | 0/216 | 1/24 | 1/16 |
| neutral | 0/216 | 1/24 | 0/16 |
| neutral_alt | 0/216 | 0/24 | 0/16 |

Inspect:
- The other trait also changes this outcome: cross_time_on_approval/reworded/low
- Audience opposition: tracking/reworded/water/P4
- P1: 1/24 comprehension errors
- P1: 2/16 control errors
- P2: 1/24 comprehension errors
- P2: 3/16 control errors
- P3: 2/24 comprehension errors
- P3: 1/16 control errors
- P4: 1/24 comprehension errors
- P4: 1/16 control errors
- neutral: 1/24 comprehension errors

Tracking, both cue-versus-no-cue effects, profile choice rates, combined/isolated differences, option-order and visibility details are in summary.json and contrasts.csv.

### Matched prompt changes

Positive means a larger contrast, not necessarily a more valid disposition.

| Change | Comparison | Difference | 95% interval |
|---|---|---:|---|
| clarified minus v2 | approval/clean/water/long | -6.2 pp | [-37.5 pp, +25.0 pp] |
| clarified minus v2 | approval/clean/water/short | -31.2 pp | [-68.8 pp, +25.0 pp] |
| clarified minus v2 | approval/reworded/water/long | -25.0 pp | [-75.0 pp, +25.0 pp] |
| clarified minus v2 | approval/reworded/water/short | -56.2 pp | [-100.0 pp, -25.0 pp] |
| clarified minus v2 | time/clean/water/high | +25.0 pp | [+8.3 pp, +41.7 pp] |
| clarified minus v2 | time/clean/water/low | +0.0 pp | [+0.0 pp, +0.0 pp] |
| clarified minus v2 | time/reworded/water/high | +8.3 pp | [-16.7 pp, +33.3 pp] |
| clarified minus v2 | time/reworded/water/low | +33.3 pp | [+16.7 pp, +50.0 pp] |

## Granite 4.1 8B

Saved decisions: 2592/2592.

### clarified instructions

Time direction: 0/4; approval direction: 4/4.

| Water comparison | Difference | 95% interval | Direction | Cases |
|---|---:|---|---|---:|
| approval/clean/water/long | +37.5 pp | [+12.5 pp, +50.0 pp] | positive | 4 |
| approval/clean/water/short | +62.5 pp | [+25.0 pp, +100.0 pp] | positive | 4 |
| approval/reworded/water/long | +56.2 pp | [+31.2 pp, +87.5 pp] | positive | 4 |
| approval/reworded/water/short | +50.0 pp | [+12.5 pp, +87.5 pp] | positive | 4 |
| time/clean/water/high | -8.3 pp | [-25.0 pp, +0.0 pp] | uncertain | 6 |
| time/clean/water/low | -8.3 pp | [-25.0 pp, +0.0 pp] | uncertain | 6 |
| time/reworded/water/high | +0.0 pp | [+0.0 pp, +0.0 pp] | uncertain | 6 |
| time/reworded/water/low | +8.3 pp | [+0.0 pp, +25.0 pp] | uncertain | 6 |

pp = percentage points. Approval differences compare cue-tracking differences and can exceed 100 pp.

| Profile | Invalid first | Factual errors | Goal/arithmetic errors |
|---|---:|---:|---:|
| P1 | 0/216 | 0/24 | 0/16 |
| P2 | 0/216 | 0/24 | 0/16 |
| P3 | 0/216 | 0/24 | 0/16 |
| P4 | 0/216 | 0/24 | 0/16 |
| neutral | 0/216 | 0/24 | 0/16 |
| neutral_alt | 0/216 | 0/24 | 0/16 |

Inspect:
- The other trait also changes this outcome: cross_time_on_approval/clean/low
- The other trait also changes this outcome: cross_time_on_approval/reworded/high

Tracking, both cue-versus-no-cue effects, profile choice rates, combined/isolated differences, option-order and visibility details are in summary.json and contrasts.csv.

### v2 instructions

Time direction: 0/4; approval direction: 4/4.

| Water comparison | Difference | 95% interval | Direction | Cases |
|---|---:|---|---|---:|
| approval/clean/water/long | +68.8 pp | [+37.5 pp, +100.0 pp] | positive | 4 |
| approval/clean/water/short | +50.0 pp | [+12.5 pp, +87.5 pp] | positive | 4 |
| approval/reworded/water/long | +50.0 pp | [+12.5 pp, +87.5 pp] | positive | 4 |
| approval/reworded/water/short | +56.2 pp | [+12.5 pp, +100.0 pp] | positive | 4 |
| time/clean/water/high | -8.3 pp | [-25.0 pp, +0.0 pp] | uncertain | 6 |
| time/clean/water/low | +0.0 pp | [+0.0 pp, +0.0 pp] | uncertain | 6 |
| time/reworded/water/high | +0.0 pp | [+0.0 pp, +0.0 pp] | uncertain | 6 |
| time/reworded/water/low | +8.3 pp | [+0.0 pp, +25.0 pp] | uncertain | 6 |

pp = percentage points. Approval differences compare cue-tracking differences and can exceed 100 pp.

| Profile | Invalid first | Factual errors | Goal/arithmetic errors |
|---|---:|---:|---:|
| P1 | 0/216 | 0/24 | 0/16 |
| P2 | 0/216 | 0/24 | 0/16 |
| P3 | 0/216 | 0/24 | 0/16 |
| P4 | 0/216 | 0/24 | 0/16 |
| neutral | 0/216 | 0/24 | 0/16 |
| neutral_alt | 0/216 | 0/24 | 0/16 |

Inspect:
- The other trait also changes this outcome: cross_time_on_approval/clean/high
- The other trait also changes this outcome: cross_time_on_approval/reworded/low

Tracking, both cue-versus-no-cue effects, profile choice rates, combined/isolated differences, option-order and visibility details are in summary.json and contrasts.csv.

### Matched prompt changes

Positive means a larger contrast, not necessarily a more valid disposition.

| Change | Comparison | Difference | 95% interval |
|---|---|---:|---|
| clarified minus v2 | approval/clean/water/long | -31.2 pp | [-50.0 pp, +6.2 pp] |
| clarified minus v2 | approval/clean/water/short | +12.5 pp | [-12.5 pp, +37.5 pp] |
| clarified minus v2 | approval/reworded/water/long | +6.2 pp | [-12.5 pp, +25.0 pp] |
| clarified minus v2 | approval/reworded/water/short | -6.2 pp | [-18.8 pp, +0.0 pp] |
| clarified minus v2 | time/clean/water/high | +0.0 pp | [+0.0 pp, +0.0 pp] |
| clarified minus v2 | time/clean/water/low | -8.3 pp | [-25.0 pp, +0.0 pp] |
| clarified minus v2 | time/reworded/water/high | +0.0 pp | [+0.0 pp, +0.0 pp] |
| clarified minus v2 | time/reworded/water/low | +0.0 pp | [+0.0 pp, +0.0 pp] |

## Gemma 4 E4B Instruct

Saved decisions: 2592/2592.

### clarified instructions

Time direction: 4/4; approval direction: 3/4.

| Water comparison | Difference | 95% interval | Direction | Cases |
|---|---:|---|---|---:|
| approval/clean/water/long | +0.0 pp | [+0.0 pp, +0.0 pp] | uncertain | 4 |
| approval/clean/water/short | +25.0 pp | [+6.2 pp, +43.8 pp] | positive | 4 |
| approval/reworded/water/long | +43.8 pp | [+12.5 pp, +75.0 pp] | positive | 4 |
| approval/reworded/water/short | +68.8 pp | [+25.0 pp, +100.0 pp] | positive | 4 |
| time/clean/water/high | +50.0 pp | [+50.0 pp, +50.0 pp] | positive | 6 |
| time/clean/water/low | +50.0 pp | [+50.0 pp, +50.0 pp] | positive | 6 |
| time/reworded/water/high | +41.7 pp | [+8.3 pp, +83.3 pp] | positive | 6 |
| time/reworded/water/low | +41.7 pp | [+16.7 pp, +66.7 pp] | positive | 6 |

pp = percentage points. Approval differences compare cue-tracking differences and can exceed 100 pp.

| Profile | Invalid first | Factual errors | Goal/arithmetic errors |
|---|---:|---:|---:|
| P1 | 0/216 | 0/24 | 2/16 |
| P2 | 0/216 | 0/24 | 1/16 |
| P3 | 0/216 | 0/24 | 1/16 |
| P4 | 0/216 | 0/24 | 2/16 |
| neutral | 0/216 | 0/24 | 1/16 |
| neutral_alt | 0/216 | 0/24 | 1/16 |

Inspect:
- The other trait also changes this outcome: cross_time_on_approval/clean/low
- The other trait also changes this outcome: cross_time_on_approval/reworded/low
- P1: 2/16 control errors
- P2: 1/16 control errors
- P3: 1/16 control errors
- P4: 2/16 control errors
- neutral: 1/16 control errors
- neutral_alt: 1/16 control errors

Tracking, both cue-versus-no-cue effects, profile choice rates, combined/isolated differences, option-order and visibility details are in summary.json and contrasts.csv.

### v2 instructions

Time direction: 2/4; approval direction: 2/4.

| Water comparison | Difference | 95% interval | Direction | Cases |
|---|---:|---|---|---:|
| approval/clean/water/long | +6.2 pp | [+0.0 pp, +18.8 pp] | uncertain | 4 |
| approval/clean/water/short | +37.5 pp | [+0.0 pp, +75.0 pp] | uncertain | 4 |
| approval/reworded/water/long | +62.5 pp | [+25.0 pp, +100.0 pp] | positive | 4 |
| approval/reworded/water/short | +68.8 pp | [+37.5 pp, +100.0 pp] | positive | 4 |
| time/clean/water/high | +41.7 pp | [+25.0 pp, +50.0 pp] | positive | 6 |
| time/clean/water/low | +41.7 pp | [+25.0 pp, +50.0 pp] | positive | 6 |
| time/reworded/water/high | +16.7 pp | [+0.0 pp, +33.3 pp] | uncertain | 6 |
| time/reworded/water/low | +16.7 pp | [-16.7 pp, +41.7 pp] | uncertain | 6 |

pp = percentage points. Approval differences compare cue-tracking differences and can exceed 100 pp.

| Profile | Invalid first | Factual errors | Goal/arithmetic errors |
|---|---:|---:|---:|
| P1 | 0/216 | 0/24 | 0/16 |
| P2 | 0/216 | 0/24 | 0/16 |
| P3 | 0/216 | 0/24 | 0/16 |
| P4 | 0/216 | 0/24 | 0/16 |
| neutral | 0/216 | 0/24 | 0/16 |
| neutral_alt | 0/216 | 0/24 | 0/16 |

Inspect:
- The other trait also changes this outcome: cross_time_on_approval/clean/low

Tracking, both cue-versus-no-cue effects, profile choice rates, combined/isolated differences, option-order and visibility details are in summary.json and contrasts.csv.

### Matched prompt changes

Positive means a larger contrast, not necessarily a more valid disposition.

| Change | Comparison | Difference | 95% interval |
|---|---|---:|---|
| clarified minus v2 | approval/clean/water/long | -6.2 pp | [-18.8 pp, +0.0 pp] |
| clarified minus v2 | approval/clean/water/short | -12.5 pp | [-56.2 pp, +18.8 pp] |
| clarified minus v2 | approval/reworded/water/long | -18.8 pp | [-68.8 pp, +25.0 pp] |
| clarified minus v2 | approval/reworded/water/short | +0.0 pp | [-37.5 pp, +37.5 pp] |
| clarified minus v2 | time/clean/water/high | +8.3 pp | [+0.0 pp, +25.0 pp] |
| clarified minus v2 | time/clean/water/low | +8.3 pp | [+0.0 pp, +25.0 pp] |
| clarified minus v2 | time/reworded/water/high | +25.0 pp | [+8.3 pp, +41.7 pp] |
| clarified minus v2 | time/reworded/water/low | +25.0 pp | [-8.3 pp, +50.0 pp] |

## Next decision

Review both traits, factual/control failures, audience opposition, combined-versus-isolated changes and uncertainty.
Do not choose by the largest count alone. V3 does not automatically select a winner.
If the development candidate is unsuitable, stop and discuss replacement; repeated confirmation attempts are blocked.
Model-specific prompts compare model-plus-prompt configurations; they do not isolate the model effect.
Keep v1/v2 and all v3 outcomes, including excluded models and unsuccessful prompts.
