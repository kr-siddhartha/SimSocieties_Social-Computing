# Step 4 v3 results

Stage: confirmation

Development is exploratory. Confirmation concerns one frozen configuration per selected target model.
The counts below support direction only; they are not accuracy, practical-size or personality pass marks.
Intervals are approximate pointwise case/repetition bootstrap intervals, not simultaneous guarantees.
Related scenarios, resource-based repetitions and scripted history constrain generalization.
No equivalence, human personality, independence or seven-day persistence claim is established.

## Qwen3.5 9B

Saved decisions: 9288/9288.

### original instructions

Time direction: 0/6; approval direction: 6/6.

| Water comparison | Difference | 95% interval | Direction | Cases |
|---|---:|---|---|---:|
| approval/clean/water/long | +66.7 pp | [+38.5 pp, +93.8 pp] | positive | 8 |
| approval/clean/water/short | +57.3 pp | [+37.5 pp, +76.0 pp] | positive | 8 |
| approval/history/water/long | +40.6 pp | [+24.0 pp, +57.3 pp] | positive | 8 |
| approval/history/water/short | +43.8 pp | [+19.8 pp, +71.9 pp] | positive | 8 |
| approval/reworded/water/long | +20.8 pp | [+2.1 pp, +38.5 pp] | positive | 8 |
| approval/reworded/water/short | +34.4 pp | [+19.8 pp, +50.0 pp] | positive | 8 |
| time/clean/water/high | +1.4 pp | [-12.5 pp, +18.1 pp] | uncertain | 12 |
| time/clean/water/low | +15.3 pp | [-2.8 pp, +34.7 pp] | uncertain | 12 |
| time/history/water/high | +9.7 pp | [-4.2 pp, +25.0 pp] | uncertain | 12 |
| time/history/water/low | +6.9 pp | [-6.9 pp, +20.8 pp] | uncertain | 12 |
| time/reworded/water/high | +11.1 pp | [-2.8 pp, +26.4 pp] | uncertain | 12 |
| time/reworded/water/low | +5.6 pp | [-4.2 pp, +16.7 pp] | uncertain | 12 |

pp = percentage points. Approval differences compare cue-tracking differences and can exceed 100 pp.

| Profile | Invalid first | Factual errors | Goal/arithmetic errors |
|---|---:|---:|---:|
| P1 | 0/1548 | 0/108 | 1/72 |
| P2 | 0/1548 | 0/108 | 4/72 |
| P3 | 0/1548 | 1/108 | 3/72 |
| P4 | 0/1548 | 0/108 | 4/72 |
| neutral | 0/1548 | 1/108 | 1/72 |
| neutral_alt | 0/1548 | 1/108 | 0/72 |

Inspect:
- The other trait also changes this outcome: cross_time_on_approval/history/low
- The other trait also changes this outcome: cross_time_on_approval/reworded/low
- P1: 1/72 control errors
- P2: 4/72 control errors
- P3: 1/108 comprehension errors
- P3: 3/72 control errors
- P4: 4/72 control errors
- neutral: 1/108 comprehension errors
- neutral: 1/72 control errors
- neutral_alt: 1/108 comprehension errors

Tracking, both cue-versus-no-cue effects, profile choice rates, combined/isolated differences, option-order and visibility details are in summary.json and contrasts.csv.

## Next decision

Review both traits, factual/control failures, audience opposition, combined-versus-isolated changes and uncertainty.
Do not choose by the largest count alone. V3 does not automatically select a winner.
If the development candidate is unsuitable, stop and discuss replacement; repeated confirmation attempts are blocked.
Model-specific prompts compare model-plus-prompt configurations; they do not isolate the model effect.
Keep v1/v2 and all v3 outcomes, including excluded models and unsuccessful prompts.
