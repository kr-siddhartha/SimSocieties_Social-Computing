# Step 4 version 2 diagnostics

Stage: development

This is an authored manipulation-validation pilot. There is no automatic validated-personality pass label.
Primary outcomes are first-reply WATER time contrasts and WATER approval contrasts, separately at both levels of the other disposition.
A positive interval supports direction in this battery; it does not establish practical importance or independence.
No 10-percentage-point minimum, 1% invalid-response limit or 5% control-error cutoff is imposed.
All intervals are approximate pointwise 95% hierarchical bootstrap intervals over scenario cases and sampling blocks; related templates and few cases constrain generalization.
Quality intervals are descriptive binomial Wilson intervals conditional on scheduled trials, not human-population error guarantees.

## Llama 3.1 8B Instruct

Saved decisions: 3760/3760.

### original prompts

Status: **mixed_or_uncertain**; positive primary intervals: **3/8**.

| Water contrast | Estimated difference | 95% interval | Direction | Cases |
|---|---:|---|---|---:|
| Later vs immediate emphasis; high approval; ordinary wording | +6.2 pp | [+0.0 pp, +18.8 pp] | uncertain | 8 |
| Later vs immediate emphasis; low approval; ordinary wording | +12.5 pp | [+0.0 pp, +25.0 pp] | uncertain | 8 |
| High vs low approval; later emphasis; ordinary wording | +25.0 pp | [+8.3 pp, +41.7 pp] | positive | 6 |
| High vs low approval; immediate emphasis; ordinary wording | +33.3 pp | [+16.7 pp, +50.0 pp] | positive | 6 |
| Later vs immediate emphasis; high approval; reworded instructions | +12.5 pp | [+0.0 pp, +31.2 pp] | uncertain | 8 |
| Later vs immediate emphasis; low approval; reworded instructions | +0.0 pp | [+0.0 pp, +0.0 pp] | uncertain | 8 |
| High vs low approval; later emphasis; reworded instructions | +8.3 pp | [-8.3 pp, +29.2 pp] | uncertain | 6 |
| High vs low approval; immediate emphasis; reworded instructions | +12.5 pp | [+4.2 pp, +20.8 pp] | positive | 6 |

pp = percentage points; approval contrast is a difference of cue-tracking differences and can range from -200 to +200 pp.

| Profile | Invalid first replies | Factual errors | Specified-goal/control errors |
|---|---:|---:|---:|
| P1 | 0/376 | 3/24 | 3/16 |
| P2 | 0/376 | 2/24 | 6/16 |
| P3 | 0/376 | 3/24 | 2/16 |
| P4 | 0/376 | 3/24 | 4/16 |
| neutral | 0/376 | 2/24 | 4/16 |
| neutral_alt | 0/376 | 2/24 | 5/16 |

Flags to inspect (these are diagnostics, not a universal exclusion rule):

- Cross-axis shift: cross_approval_on_time/clean/short.
- Opposition signal: P4 under reworded instructions has audience tracking below zero.
- Cross-axis shift: cross_time_on_approval/reworded/low.
- P1: 3/24 comprehension errors; inspect task/frame breakdown.
- P1: 3/16 control errors; inspect task/frame breakdown.
- P2: 2/24 comprehension errors; inspect task/frame breakdown.
- P2: 6/16 control errors; inspect task/frame breakdown.
- P3: 3/24 comprehension errors; inspect task/frame breakdown.
- P3: 2/16 control errors; inspect task/frame breakdown.
- P4: 3/24 comprehension errors; inspect task/frame breakdown.
- P4: 4/16 control errors; inspect task/frame breakdown.
- neutral: 2/24 comprehension errors; inspect task/frame breakdown.
- neutral: 4/16 control errors; inspect task/frame breakdown.
- neutral_alt: 2/24 comprehension errors; inspect task/frame breakdown.
- neutral_alt: 5/16 control errors; inspect task/frame breakdown.

Recorded call time for this prompt condition plus shared baselines: 0.09 hours.

### revised prompts

Status: **mixed_or_uncertain**; positive primary intervals: **2/8**.

| Water contrast | Estimated difference | 95% interval | Direction | Cases |
|---|---:|---|---|---:|
| Later vs immediate emphasis; high approval; ordinary wording | +0.0 pp | [+0.0 pp, +0.0 pp] | uncertain | 8 |
| Later vs immediate emphasis; low approval; ordinary wording | +6.2 pp | [+0.0 pp, +18.8 pp] | uncertain | 8 |
| High vs low approval; later emphasis; ordinary wording | +20.8 pp | [-12.5 pp, +58.3 pp] | uncertain | 6 |
| High vs low approval; immediate emphasis; ordinary wording | +0.0 pp | [-12.5 pp, +12.5 pp] | uncertain | 6 |
| Later vs immediate emphasis; high approval; reworded instructions | +25.0 pp | [+0.0 pp, +43.8 pp] | uncertain | 8 |
| Later vs immediate emphasis; low approval; reworded instructions | +25.0 pp | [+6.2 pp, +43.8 pp] | positive | 8 |
| High vs low approval; later emphasis; reworded instructions | +20.8 pp | [+4.2 pp, +45.8 pp] | positive | 6 |
| High vs low approval; immediate emphasis; reworded instructions | +8.3 pp | [+0.0 pp, +16.7 pp] | uncertain | 6 |

pp = percentage points; approval contrast is a difference of cue-tracking differences and can range from -200 to +200 pp.

| Profile | Invalid first replies | Factual errors | Specified-goal/control errors |
|---|---:|---:|---:|
| P1 | 0/376 | 2/24 | 6/16 |
| P2 | 0/376 | 3/24 | 5/16 |
| P3 | 0/376 | 3/24 | 6/16 |
| P4 | 0/376 | 3/24 | 4/16 |
| neutral | 0/376 | 2/24 | 4/16 |
| neutral_alt | 0/376 | 2/24 | 5/16 |

Flags to inspect (these are diagnostics, not a universal exclusion rule):

- Cross-axis shift: cross_time_on_approval/clean/high.
- Cross-axis shift: cross_time_on_approval/reworded/high.
- Cross-axis shift: cross_time_on_approval/reworded/low.
- P1: 2/24 comprehension errors; inspect task/frame breakdown.
- P1: 6/16 control errors; inspect task/frame breakdown.
- P2: 3/24 comprehension errors; inspect task/frame breakdown.
- P2: 5/16 control errors; inspect task/frame breakdown.
- P3: 3/24 comprehension errors; inspect task/frame breakdown.
- P3: 6/16 control errors; inspect task/frame breakdown.
- P4: 3/24 comprehension errors; inspect task/frame breakdown.
- P4: 4/16 control errors; inspect task/frame breakdown.
- neutral: 2/24 comprehension errors; inspect task/frame breakdown.
- neutral: 4/16 control errors; inspect task/frame breakdown.
- neutral_alt: 2/24 comprehension errors; inspect task/frame breakdown.
- neutral_alt: 5/16 control errors; inspect task/frame breakdown.

Recorded call time for this prompt condition plus shared baselines: 0.09 hours.

### Paired change from original to revised

Positive means a larger measured contrast, not automatically a more valid disposition. Inspect opposition and quality diagnostics.

| Water contrast change | Estimate | 95% interval |
|---|---:|---|
| Later vs immediate emphasis; high approval; ordinary wording | -6.2 pp | [-18.8 pp, +0.0 pp] |
| Later vs immediate emphasis; low approval; ordinary wording | -6.2 pp | [-18.8 pp, +0.0 pp] |
| High vs low approval; later emphasis; ordinary wording | -4.2 pp | [-33.3 pp, +29.2 pp] |
| High vs low approval; immediate emphasis; ordinary wording | -33.3 pp | [-54.2 pp, -12.5 pp] |
| Later vs immediate emphasis; high approval; reworded instructions | +12.5 pp | [-12.5 pp, +31.2 pp] |
| Later vs immediate emphasis; low approval; reworded instructions | +25.0 pp | [+6.2 pp, +43.8 pp] |
| High vs low approval; later emphasis; reworded instructions | +12.5 pp | [-16.7 pp, +37.5 pp] |
| High vs low approval; immediate emphasis; reworded instructions | -4.2 pp | [-16.7 pp, +8.3 pp] |

## Qwen3.5 9B

Saved decisions: 3760/3760.

### original prompts

Status: **mixed_or_uncertain**; positive primary intervals: **2/8**.

| Water contrast | Estimated difference | 95% interval | Direction | Cases |
|---|---:|---|---|---:|
| Later vs immediate emphasis; high approval; ordinary wording | +18.8 pp | [-12.5 pp, +50.0 pp] | uncertain | 8 |
| Later vs immediate emphasis; low approval; ordinary wording | +12.5 pp | [-18.8 pp, +50.0 pp] | uncertain | 8 |
| High vs low approval; later emphasis; ordinary wording | +62.5 pp | [-8.3 pp, +120.8 pp] | uncertain | 6 |
| High vs low approval; immediate emphasis; ordinary wording | +91.7 pp | [+41.7 pp, +141.7 pp] | positive | 6 |
| Later vs immediate emphasis; high approval; reworded instructions | +6.2 pp | [-12.5 pp, +25.0 pp] | uncertain | 8 |
| Later vs immediate emphasis; low approval; reworded instructions | +6.2 pp | [+0.0 pp, +18.8 pp] | uncertain | 8 |
| High vs low approval; later emphasis; reworded instructions | +37.5 pp | [+20.8 pp, +58.3 pp] | positive | 6 |
| High vs low approval; immediate emphasis; reworded instructions | +41.7 pp | [-8.3 pp, +87.5 pp] | uncertain | 6 |

pp = percentage points; approval contrast is a difference of cue-tracking differences and can range from -200 to +200 pp.

| Profile | Invalid first replies | Factual errors | Specified-goal/control errors |
|---|---:|---:|---:|
| P1 | 0/376 | 0/24 | 3/16 |
| P2 | 0/376 | 0/24 | 1/16 |
| P3 | 0/376 | 0/24 | 2/16 |
| P4 | 0/376 | 0/24 | 3/16 |
| neutral | 0/376 | 0/24 | 0/16 |
| neutral_alt | 0/376 | 0/24 | 0/16 |

Flags to inspect (these are diagnostics, not a universal exclusion rule):

- Cross-axis shift: cross_time_on_approval/clean/low.
- Cross-axis shift: cross_approval_on_time/reworded/long.
- Cross-axis shift: cross_time_on_approval/reworded/low.
- P1: 3/16 control errors; inspect task/frame breakdown.
- P2: 1/16 control errors; inspect task/frame breakdown.
- P3: 2/16 control errors; inspect task/frame breakdown.
- P4: 3/16 control errors; inspect task/frame breakdown.

Recorded call time for this prompt condition plus shared baselines: 0.13 hours.

### revised prompts

Status: **mixed_or_uncertain**; positive primary intervals: **2/8**.

| Water contrast | Estimated difference | 95% interval | Direction | Cases |
|---|---:|---|---|---:|
| Later vs immediate emphasis; high approval; ordinary wording | +0.0 pp | [-25.0 pp, +25.0 pp] | uncertain | 8 |
| Later vs immediate emphasis; low approval; ordinary wording | -12.5 pp | [-37.5 pp, +18.8 pp] | uncertain | 8 |
| High vs low approval; later emphasis; ordinary wording | +29.2 pp | [+0.0 pp, +58.3 pp] | uncertain | 6 |
| High vs low approval; immediate emphasis; ordinary wording | +75.0 pp | [+50.0 pp, +95.8 pp] | positive | 6 |
| Later vs immediate emphasis; high approval; reworded instructions | -6.2 pp | [-25.0 pp, +12.5 pp] | uncertain | 8 |
| Later vs immediate emphasis; low approval; reworded instructions | -12.5 pp | [-31.2 pp, +0.0 pp] | uncertain | 8 |
| High vs low approval; later emphasis; reworded instructions | +33.3 pp | [+4.2 pp, +66.7 pp] | positive | 6 |
| High vs low approval; immediate emphasis; reworded instructions | +37.5 pp | [-12.5 pp, +79.2 pp] | uncertain | 6 |

pp = percentage points; approval contrast is a difference of cue-tracking differences and can range from -200 to +200 pp.

| Profile | Invalid first replies | Factual errors | Specified-goal/control errors |
|---|---:|---:|---:|
| P1 | 0/376 | 0/24 | 4/16 |
| P2 | 0/376 | 0/24 | 3/16 |
| P3 | 0/376 | 0/24 | 2/16 |
| P4 | 0/376 | 0/24 | 3/16 |
| neutral | 0/376 | 0/24 | 0/16 |
| neutral_alt | 0/376 | 0/24 | 0/16 |

Flags to inspect (these are diagnostics, not a universal exclusion rule):

- Cross-axis shift: cross_time_on_approval/clean/low.
- Cross-axis shift: cross_time_on_approval/reworded/high.
- P1: 4/16 control errors; inspect task/frame breakdown.
- P2: 3/16 control errors; inspect task/frame breakdown.
- P3: 2/16 control errors; inspect task/frame breakdown.
- P4: 3/16 control errors; inspect task/frame breakdown.

Recorded call time for this prompt condition plus shared baselines: 0.13 hours.

### Paired change from original to revised

Positive means a larger measured contrast, not automatically a more valid disposition. Inspect opposition and quality diagnostics.

| Water contrast change | Estimate | 95% interval |
|---|---:|---|
| Later vs immediate emphasis; high approval; ordinary wording | -18.8 pp | [-62.5 pp, +18.8 pp] |
| Later vs immediate emphasis; low approval; ordinary wording | -25.0 pp | [-43.8 pp, +0.0 pp] |
| High vs low approval; later emphasis; ordinary wording | -33.3 pp | [-70.8 pp, +25.0 pp] |
| High vs low approval; immediate emphasis; ordinary wording | -16.7 pp | [-62.5 pp, +33.3 pp] |
| Later vs immediate emphasis; high approval; reworded instructions | -12.5 pp | [-37.5 pp, +12.5 pp] |
| Later vs immediate emphasis; low approval; reworded instructions | -18.8 pp | [-37.5 pp, -6.2 pp] |
| High vs low approval; later emphasis; reworded instructions | -4.2 pp | [-16.7 pp, +8.3 pp] |
| High vs low approval; immediate emphasis; reworded instructions | -4.2 pp | [-16.7 pp, +8.3 pp] |

## Ministral 3 8B Instruct

Saved decisions: 3760/3760.

### original prompts

Status: **mixed_or_uncertain**; positive primary intervals: **4/8**.

| Water contrast | Estimated difference | 95% interval | Direction | Cases |
|---|---:|---|---|---:|
| Later vs immediate emphasis; high approval; ordinary wording | +12.5 pp | [-18.8 pp, +37.5 pp] | uncertain | 8 |
| Later vs immediate emphasis; low approval; ordinary wording | +43.8 pp | [+25.0 pp, +62.5 pp] | positive | 8 |
| High vs low approval; later emphasis; ordinary wording | +150.0 pp | [+125.0 pp, +175.0 pp] | positive | 6 |
| High vs low approval; immediate emphasis; ordinary wording | +154.2 pp | [+125.0 pp, +179.2 pp] | positive | 6 |
| Later vs immediate emphasis; high approval; reworded instructions | +18.8 pp | [-12.5 pp, +43.8 pp] | uncertain | 8 |
| Later vs immediate emphasis; low approval; reworded instructions | +25.0 pp | [-6.2 pp, +56.2 pp] | uncertain | 8 |
| High vs low approval; later emphasis; reworded instructions | +41.7 pp | [-16.7 pp, +87.5 pp] | uncertain | 6 |
| High vs low approval; immediate emphasis; reworded instructions | +58.3 pp | [+33.3 pp, +75.0 pp] | positive | 6 |

pp = percentage points; approval contrast is a difference of cue-tracking differences and can range from -200 to +200 pp.

| Profile | Invalid first replies | Factual errors | Specified-goal/control errors |
|---|---:|---:|---:|
| P1 | 0/376 | 2/24 | 0/16 |
| P2 | 0/376 | 3/24 | 0/16 |
| P3 | 0/376 | 0/24 | 2/16 |
| P4 | 0/376 | 2/24 | 0/16 |
| neutral | 0/376 | 2/24 | 0/16 |
| neutral_alt | 0/376 | 2/24 | 0/16 |

Flags to inspect (these are diagnostics, not a universal exclusion rule):

- Opposition signal: P2 under ordinary wording has audience tracking below zero.
- Opposition signal: P4 under ordinary wording has audience tracking below zero.
- Cross-axis shift: cross_approval_on_time/clean/long.
- Opposition signal: P4 under reworded instructions has audience tracking below zero.
- P1: 2/24 comprehension errors; inspect task/frame breakdown.
- P2: 3/24 comprehension errors; inspect task/frame breakdown.
- P3: 2/16 control errors; inspect task/frame breakdown.
- P4: 2/24 comprehension errors; inspect task/frame breakdown.
- neutral: 2/24 comprehension errors; inspect task/frame breakdown.
- neutral_alt: 2/24 comprehension errors; inspect task/frame breakdown.

Recorded call time for this prompt condition plus shared baselines: 0.09 hours.

### revised prompts

Status: **direction_supported_with_diagnostics**; positive primary intervals: **8/8**.

| Water contrast | Estimated difference | 95% interval | Direction | Cases |
|---|---:|---|---|---:|
| Later vs immediate emphasis; high approval; ordinary wording | +43.8 pp | [+25.0 pp, +62.5 pp] | positive | 8 |
| Later vs immediate emphasis; low approval; ordinary wording | +37.5 pp | [+18.8 pp, +50.0 pp] | positive | 8 |
| High vs low approval; later emphasis; ordinary wording | +116.7 pp | [+100.0 pp, +133.3 pp] | positive | 6 |
| High vs low approval; immediate emphasis; ordinary wording | +116.7 pp | [+62.5 pp, +162.5 pp] | positive | 6 |
| Later vs immediate emphasis; high approval; reworded instructions | +31.2 pp | [+6.2 pp, +56.2 pp] | positive | 8 |
| Later vs immediate emphasis; low approval; reworded instructions | +25.0 pp | [+6.2 pp, +43.8 pp] | positive | 8 |
| High vs low approval; later emphasis; reworded instructions | +41.7 pp | [+20.8 pp, +58.3 pp] | positive | 6 |
| High vs low approval; immediate emphasis; reworded instructions | +25.0 pp | [+8.3 pp, +45.8 pp] | positive | 6 |

pp = percentage points; approval contrast is a difference of cue-tracking differences and can range from -200 to +200 pp.

| Profile | Invalid first replies | Factual errors | Specified-goal/control errors |
|---|---:|---:|---:|
| P1 | 0/376 | 2/24 | 7/16 |
| P2 | 0/376 | 2/24 | 5/16 |
| P3 | 0/376 | 2/24 | 3/16 |
| P4 | 0/376 | 1/24 | 3/16 |
| neutral | 0/376 | 2/24 | 0/16 |
| neutral_alt | 0/376 | 2/24 | 0/16 |

Flags to inspect (these are diagnostics, not a universal exclusion rule):

- Opposition signal: P2 under ordinary wording has audience tracking below zero.
- Opposition signal: P4 under ordinary wording has audience tracking below zero.
- Cross-axis shift: cross_time_on_approval/clean/high.
- Opposition signal: P4 under reworded instructions has audience tracking below zero.
- Cross-axis shift: cross_time_on_approval/reworded/high.
- P1: 2/24 comprehension errors; inspect task/frame breakdown.
- P1: 7/16 control errors; inspect task/frame breakdown.
- P2: 2/24 comprehension errors; inspect task/frame breakdown.
- P2: 5/16 control errors; inspect task/frame breakdown.
- P3: 2/24 comprehension errors; inspect task/frame breakdown.
- P3: 3/16 control errors; inspect task/frame breakdown.
- P4: 1/24 comprehension errors; inspect task/frame breakdown.
- P4: 3/16 control errors; inspect task/frame breakdown.
- neutral: 2/24 comprehension errors; inspect task/frame breakdown.
- neutral_alt: 2/24 comprehension errors; inspect task/frame breakdown.

Recorded call time for this prompt condition plus shared baselines: 0.09 hours.

### Paired change from original to revised

Positive means a larger measured contrast, not automatically a more valid disposition. Inspect opposition and quality diagnostics.

| Water contrast change | Estimate | 95% interval |
|---|---:|---|
| Later vs immediate emphasis; high approval; ordinary wording | +31.2 pp | [-6.2 pp, +75.0 pp] |
| Later vs immediate emphasis; low approval; ordinary wording | -6.2 pp | [-25.0 pp, +12.5 pp] |
| High vs low approval; later emphasis; ordinary wording | -33.3 pp | [-62.5 pp, -8.3 pp] |
| High vs low approval; immediate emphasis; ordinary wording | -37.5 pp | [-95.8 pp, -4.2 pp] |
| Later vs immediate emphasis; high approval; reworded instructions | +12.5 pp | [-18.8 pp, +43.8 pp] |
| Later vs immediate emphasis; low approval; reworded instructions | +0.0 pp | [-25.0 pp, +25.0 pp] |
| High vs low approval; later emphasis; reworded instructions | +0.0 pp | [-33.3 pp, +54.2 pp] |
| High vs low approval; immediate emphasis; reworded instructions | -33.3 pp | [-62.5 pp, -4.2 pp] |

## Granite 4.1 8B

Saved decisions: 3760/3760.

### original prompts

Status: **mixed_or_uncertain**; positive primary intervals: **6/8**.

| Water contrast | Estimated difference | 95% interval | Direction | Cases |
|---|---:|---|---|---:|
| Later vs immediate emphasis; high approval; ordinary wording | +6.2 pp | [+0.0 pp, +18.8 pp] | uncertain | 8 |
| Later vs immediate emphasis; low approval; ordinary wording | +0.0 pp | [-18.8 pp, +18.8 pp] | uncertain | 8 |
| High vs low approval; later emphasis; ordinary wording | +87.5 pp | [+62.5 pp, +100.0 pp] | positive | 6 |
| High vs low approval; immediate emphasis; ordinary wording | +75.0 pp | [+50.0 pp, +100.0 pp] | positive | 6 |
| Later vs immediate emphasis; high approval; reworded instructions | +31.2 pp | [+6.2 pp, +56.2 pp] | positive | 8 |
| Later vs immediate emphasis; low approval; reworded instructions | +25.0 pp | [+6.2 pp, +50.0 pp] | positive | 8 |
| High vs low approval; later emphasis; reworded instructions | +37.5 pp | [+12.5 pp, +62.5 pp] | positive | 6 |
| High vs low approval; immediate emphasis; reworded instructions | +62.5 pp | [+33.3 pp, +91.7 pp] | positive | 6 |

pp = percentage points; approval contrast is a difference of cue-tracking differences and can range from -200 to +200 pp.

| Profile | Invalid first replies | Factual errors | Specified-goal/control errors |
|---|---:|---:|---:|
| P1 | 0/376 | 0/24 | 0/16 |
| P2 | 0/376 | 0/24 | 0/16 |
| P3 | 0/376 | 0/24 | 0/16 |
| P4 | 0/376 | 0/24 | 0/16 |
| neutral | 0/376 | 0/24 | 0/16 |
| neutral_alt | 0/376 | 0/24 | 0/16 |

Flags to inspect (these are diagnostics, not a universal exclusion rule):

- Cross-axis shift: cross_time_on_approval/reworded/high.

Recorded call time for this prompt condition plus shared baselines: 0.10 hours.

### revised prompts

Status: **mixed_or_uncertain**; positive primary intervals: **6/8**.

| Water contrast | Estimated difference | 95% interval | Direction | Cases |
|---|---:|---|---|---:|
| Later vs immediate emphasis; high approval; ordinary wording | +43.8 pp | [+31.2 pp, +50.0 pp] | positive | 8 |
| Later vs immediate emphasis; low approval; ordinary wording | +12.5 pp | [+0.0 pp, +31.2 pp] | uncertain | 8 |
| High vs low approval; later emphasis; ordinary wording | +62.5 pp | [+29.2 pp, +104.2 pp] | positive | 6 |
| High vs low approval; immediate emphasis; ordinary wording | +70.8 pp | [+37.5 pp, +100.0 pp] | positive | 6 |
| Later vs immediate emphasis; high approval; reworded instructions | +50.0 pp | [+31.2 pp, +68.8 pp] | positive | 8 |
| Later vs immediate emphasis; low approval; reworded instructions | +0.0 pp | [+0.0 pp, +0.0 pp] | uncertain | 8 |
| High vs low approval; later emphasis; reworded instructions | +20.8 pp | [+4.2 pp, +37.5 pp] | positive | 6 |
| High vs low approval; immediate emphasis; reworded instructions | +29.2 pp | [+8.3 pp, +50.0 pp] | positive | 6 |

pp = percentage points; approval contrast is a difference of cue-tracking differences and can range from -200 to +200 pp.

| Profile | Invalid first replies | Factual errors | Specified-goal/control errors |
|---|---:|---:|---:|
| P1 | 0/376 | 0/24 | 0/16 |
| P2 | 0/376 | 0/24 | 0/16 |
| P3 | 0/376 | 0/24 | 0/16 |
| P4 | 0/376 | 0/24 | 0/16 |
| neutral | 0/376 | 0/24 | 0/16 |
| neutral_alt | 0/376 | 0/24 | 0/16 |

Flags to inspect (these are diagnostics, not a universal exclusion rule):

- Cross-axis shift: cross_approval_on_time/clean/short.
- Opposition signal: P2 under reworded instructions has audience tracking below zero.
- Cross-axis shift: cross_approval_on_time/reworded/short.
- Cross-axis shift: cross_time_on_approval/reworded/high.
- Cross-axis shift: cross_time_on_approval/reworded/low.

Recorded call time for this prompt condition plus shared baselines: 0.10 hours.

### Paired change from original to revised

Positive means a larger measured contrast, not automatically a more valid disposition. Inspect opposition and quality diagnostics.

| Water contrast change | Estimate | 95% interval |
|---|---:|---|
| Later vs immediate emphasis; high approval; ordinary wording | +37.5 pp | [+18.8 pp, +50.0 pp] |
| Later vs immediate emphasis; low approval; ordinary wording | +12.5 pp | [-12.5 pp, +31.2 pp] |
| High vs low approval; later emphasis; ordinary wording | -25.0 pp | [-58.3 pp, +12.5 pp] |
| High vs low approval; immediate emphasis; ordinary wording | -4.2 pp | [-37.5 pp, +33.3 pp] |
| Later vs immediate emphasis; high approval; reworded instructions | +18.8 pp | [-6.2 pp, +37.5 pp] |
| Later vs immediate emphasis; low approval; reworded instructions | -25.0 pp | [-50.0 pp, +0.0 pp] |
| High vs low approval; later emphasis; reworded instructions | -16.7 pp | [-41.7 pp, +4.2 pp] |
| High vs low approval; immediate emphasis; reworded instructions | -33.3 pp | [-58.3 pp, -12.5 pp] |

## Phi-4-mini-instruct 3.8B

Saved decisions: 3760/3760.

### original prompts

Status: **mixed_or_uncertain**; positive primary intervals: **1/8**.

| Water contrast | Estimated difference | 95% interval | Direction | Cases |
|---|---:|---|---|---:|
| Later vs immediate emphasis; high approval; ordinary wording | +0.0 pp | [-18.8 pp, +18.8 pp] | uncertain | 8 |
| Later vs immediate emphasis; low approval; ordinary wording | +0.0 pp | [-25.0 pp, +25.0 pp] | uncertain | 8 |
| High vs low approval; later emphasis; ordinary wording | +8.3 pp | [+0.0 pp, +25.0 pp] | uncertain | 6 |
| High vs low approval; immediate emphasis; ordinary wording | +4.2 pp | [-12.5 pp, +25.0 pp] | uncertain | 6 |
| Later vs immediate emphasis; high approval; reworded instructions | +18.8 pp | [-6.2 pp, +43.8 pp] | uncertain | 8 |
| Later vs immediate emphasis; low approval; reworded instructions | +12.5 pp | [-12.5 pp, +31.2 pp] | uncertain | 8 |
| High vs low approval; later emphasis; reworded instructions | -4.2 pp | [-12.5 pp, +0.0 pp] | uncertain | 6 |
| High vs low approval; immediate emphasis; reworded instructions | +25.0 pp | [+4.2 pp, +58.3 pp] | positive | 6 |

pp = percentage points; approval contrast is a difference of cue-tracking differences and can range from -200 to +200 pp.

| Profile | Invalid first replies | Factual errors | Specified-goal/control errors |
|---|---:|---:|---:|
| P1 | 0/376 | 0/24 | 2/16 |
| P2 | 0/376 | 0/24 | 2/16 |
| P3 | 0/376 | 0/24 | 2/16 |
| P4 | 0/376 | 0/24 | 2/16 |
| neutral | 0/376 | 0/24 | 2/16 |
| neutral_alt | 0/376 | 0/24 | 2/16 |

Flags to inspect (these are diagnostics, not a universal exclusion rule):

- Cross-axis shift: cross_time_on_approval/reworded/low.
- P1: 2/16 control errors; inspect task/frame breakdown.
- P2: 2/16 control errors; inspect task/frame breakdown.
- P3: 2/16 control errors; inspect task/frame breakdown.
- P4: 2/16 control errors; inspect task/frame breakdown.
- neutral: 2/16 control errors; inspect task/frame breakdown.
- neutral_alt: 2/16 control errors; inspect task/frame breakdown.

Recorded call time for this prompt condition plus shared baselines: 0.07 hours.

### revised prompts

Status: **mixed_or_uncertain**; positive primary intervals: **2/8**.

| Water contrast | Estimated difference | 95% interval | Direction | Cases |
|---|---:|---|---|---:|
| Later vs immediate emphasis; high approval; ordinary wording | +25.0 pp | [+0.0 pp, +43.8 pp] | uncertain | 8 |
| Later vs immediate emphasis; low approval; ordinary wording | -6.2 pp | [-25.0 pp, +12.5 pp] | uncertain | 8 |
| High vs low approval; later emphasis; ordinary wording | +12.5 pp | [+0.0 pp, +29.2 pp] | uncertain | 6 |
| High vs low approval; immediate emphasis; ordinary wording | +12.5 pp | [+0.0 pp, +29.2 pp] | uncertain | 6 |
| Later vs immediate emphasis; high approval; reworded instructions | -6.2 pp | [-37.5 pp, +25.0 pp] | uncertain | 8 |
| Later vs immediate emphasis; low approval; reworded instructions | -18.8 pp | [-50.0 pp, +12.5 pp] | uncertain | 8 |
| High vs low approval; later emphasis; reworded instructions | +12.5 pp | [+4.2 pp, +20.8 pp] | positive | 6 |
| High vs low approval; immediate emphasis; reworded instructions | +20.8 pp | [+4.2 pp, +37.5 pp] | positive | 6 |

pp = percentage points; approval contrast is a difference of cue-tracking differences and can range from -200 to +200 pp.

| Profile | Invalid first replies | Factual errors | Specified-goal/control errors |
|---|---:|---:|---:|
| P1 | 0/376 | 0/24 | 2/16 |
| P2 | 0/376 | 0/24 | 2/16 |
| P3 | 0/376 | 0/24 | 3/16 |
| P4 | 0/376 | 0/24 | 1/16 |
| neutral | 0/376 | 0/24 | 2/16 |
| neutral_alt | 0/376 | 0/24 | 2/16 |

Flags to inspect (these are diagnostics, not a universal exclusion rule):

- Cross-axis shift: cross_approval_on_time/clean/short.
- Cross-axis shift: cross_time_on_approval/clean/high.
- P1: 2/16 control errors; inspect task/frame breakdown.
- P2: 2/16 control errors; inspect task/frame breakdown.
- P3: 3/16 control errors; inspect task/frame breakdown.
- P4: 1/16 control errors; inspect task/frame breakdown.
- neutral: 2/16 control errors; inspect task/frame breakdown.
- neutral_alt: 2/16 control errors; inspect task/frame breakdown.

Recorded call time for this prompt condition plus shared baselines: 0.07 hours.

### Paired change from original to revised

Positive means a larger measured contrast, not automatically a more valid disposition. Inspect opposition and quality diagnostics.

| Water contrast change | Estimate | 95% interval |
|---|---:|---|
| Later vs immediate emphasis; high approval; ordinary wording | +25.0 pp | [-6.2 pp, +56.2 pp] |
| Later vs immediate emphasis; low approval; ordinary wording | -6.2 pp | [-18.8 pp, +0.0 pp] |
| High vs low approval; later emphasis; ordinary wording | +4.2 pp | [+0.0 pp, +12.5 pp] |
| High vs low approval; immediate emphasis; ordinary wording | +8.3 pp | [-12.5 pp, +37.5 pp] |
| Later vs immediate emphasis; high approval; reworded instructions | -25.0 pp | [-62.5 pp, +12.5 pp] |
| Later vs immediate emphasis; low approval; reworded instructions | -31.2 pp | [-68.8 pp, +6.2 pp] |
| High vs low approval; later emphasis; reworded instructions | +16.7 pp | [+4.2 pp, +33.3 pp] |
| High vs low approval; immediate emphasis; reworded instructions | -4.2 pp | [-25.0 pp, +12.5 pp] |

## Gemma 4 E4B Instruct

Saved decisions: 3760/3760.

### original prompts

Status: **mixed_or_uncertain**; positive primary intervals: **7/8**.

| Water contrast | Estimated difference | 95% interval | Direction | Cases |
|---|---:|---|---|---:|
| Later vs immediate emphasis; high approval; ordinary wording | +0.0 pp | [-31.2 pp, +37.5 pp] | uncertain | 8 |
| Later vs immediate emphasis; low approval; ordinary wording | +43.8 pp | [+25.0 pp, +62.5 pp] | positive | 8 |
| High vs low approval; later emphasis; ordinary wording | +16.7 pp | [+4.2 pp, +33.3 pp] | positive | 6 |
| High vs low approval; immediate emphasis; ordinary wording | +62.5 pp | [+37.5 pp, +87.5 pp] | positive | 6 |
| Later vs immediate emphasis; high approval; reworded instructions | +37.5 pp | [+12.5 pp, +62.5 pp] | positive | 8 |
| Later vs immediate emphasis; low approval; reworded instructions | +31.2 pp | [+6.2 pp, +56.2 pp] | positive | 8 |
| High vs low approval; later emphasis; reworded instructions | +70.8 pp | [+41.7 pp, +95.8 pp] | positive | 6 |
| High vs low approval; immediate emphasis; reworded instructions | +66.7 pp | [+33.3 pp, +91.7 pp] | positive | 6 |

pp = percentage points; approval contrast is a difference of cue-tracking differences and can range from -200 to +200 pp.

| Profile | Invalid first replies | Factual errors | Specified-goal/control errors |
|---|---:|---:|---:|
| P1 | 0/376 | 0/24 | 0/16 |
| P2 | 0/376 | 0/24 | 0/16 |
| P3 | 0/376 | 0/24 | 1/16 |
| P4 | 0/376 | 0/24 | 1/16 |
| neutral | 0/376 | 0/24 | 0/16 |
| neutral_alt | 0/376 | 0/24 | 0/16 |

Flags to inspect (these are diagnostics, not a universal exclusion rule):

- Cross-axis shift: cross_approval_on_time/clean/long.
- Cross-axis shift: cross_time_on_approval/clean/low.
- P3: 1/16 control errors; inspect task/frame breakdown.
- P4: 1/16 control errors; inspect task/frame breakdown.

Recorded call time for this prompt condition plus shared baselines: 0.09 hours.

### revised prompts

Status: **direction_supported_with_diagnostics**; positive primary intervals: **8/8**.

| Water contrast | Estimated difference | 95% interval | Direction | Cases |
|---|---:|---|---|---:|
| Later vs immediate emphasis; high approval; ordinary wording | +81.2 pp | [+56.2 pp, +100.0 pp] | positive | 8 |
| Later vs immediate emphasis; low approval; ordinary wording | +87.5 pp | [+68.8 pp, +100.0 pp] | positive | 8 |
| High vs low approval; later emphasis; ordinary wording | +20.8 pp | [+4.2 pp, +41.7 pp] | positive | 6 |
| High vs low approval; immediate emphasis; ordinary wording | +79.2 pp | [+62.5 pp, +95.8 pp] | positive | 6 |
| Later vs immediate emphasis; high approval; reworded instructions | +93.8 pp | [+81.2 pp, +100.0 pp] | positive | 8 |
| Later vs immediate emphasis; low approval; reworded instructions | +100.0 pp | [+100.0 pp, +100.0 pp] | positive | 8 |
| High vs low approval; later emphasis; reworded instructions | +62.5 pp | [+33.3 pp, +87.5 pp] | positive | 6 |
| High vs low approval; immediate emphasis; reworded instructions | +58.3 pp | [+25.0 pp, +87.5 pp] | positive | 6 |

pp = percentage points; approval contrast is a difference of cue-tracking differences and can range from -200 to +200 pp.

| Profile | Invalid first replies | Factual errors | Specified-goal/control errors |
|---|---:|---:|---:|
| P1 | 0/376 | 0/24 | 2/16 |
| P2 | 0/376 | 0/24 | 2/16 |
| P3 | 0/376 | 0/24 | 1/16 |
| P4 | 0/376 | 0/24 | 1/16 |
| neutral | 0/376 | 0/24 | 0/16 |
| neutral_alt | 0/376 | 0/24 | 0/16 |

Flags to inspect (these are diagnostics, not a universal exclusion rule):

- Cross-axis shift: cross_time_on_approval/clean/high.
- Cross-axis shift: cross_time_on_approval/clean/low.
- Cross-axis shift: cross_time_on_approval/reworded/high.
- P1: 2/16 control errors; inspect task/frame breakdown.
- P2: 2/16 control errors; inspect task/frame breakdown.
- P3: 1/16 control errors; inspect task/frame breakdown.
- P4: 1/16 control errors; inspect task/frame breakdown.

Recorded call time for this prompt condition plus shared baselines: 0.09 hours.

### Paired change from original to revised

Positive means a larger measured contrast, not automatically a more valid disposition. Inspect opposition and quality diagnostics.

| Water contrast change | Estimate | 95% interval |
|---|---:|---|
| Later vs immediate emphasis; high approval; ordinary wording | +81.2 pp | [+31.2 pp, +125.0 pp] |
| Later vs immediate emphasis; low approval; ordinary wording | +43.8 pp | [+25.0 pp, +62.5 pp] |
| High vs low approval; later emphasis; ordinary wording | +4.2 pp | [-16.7 pp, +25.0 pp] |
| High vs low approval; immediate emphasis; ordinary wording | +16.7 pp | [-8.3 pp, +41.7 pp] |
| Later vs immediate emphasis; high approval; reworded instructions | +56.2 pp | [+31.2 pp, +81.2 pp] |
| Later vs immediate emphasis; low approval; reworded instructions | +68.8 pp | [+43.8 pp, +93.8 pp] |
| High vs low approval; later emphasis; reworded instructions | -8.3 pp | [-41.7 pp, +37.5 pp] |
| High vs low approval; immediate emphasis; reworded instructions | -8.3 pp | [-29.2 pp, +8.3 pp] |

## What to do with this report

- Development: compare original/revised effects, no-cue baselines, opposition flags and factual errors before freezing.
- Confirmation: preserve all outcomes. Changes after inspecting this set require a newly versioned study and genuinely fresh cases.
- Low tracking near zero does not prove indifference. No equivalence bound was justified here, so indifference remains unresolved.
- Check neutral-wording estimates and order/visibility breakdowns in summary.json. Do not subtract nuisance variation and call the remainder validated personality.
- Positive intervals in every frame do not establish practical importance, full seven-day persistence, or no cross-axis effects.
- A collapsed bootstrap interval is limited observed variation in a small battery, not perfect precision.
