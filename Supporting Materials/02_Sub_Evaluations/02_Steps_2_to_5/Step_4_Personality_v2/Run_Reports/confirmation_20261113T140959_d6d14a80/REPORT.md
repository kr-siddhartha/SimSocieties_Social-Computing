# Step 4 version 2 diagnostics

Stage: confirmation

This is an authored manipulation-validation pilot. There is no automatic validated-personality pass label.
Primary outcomes are first-reply WATER time contrasts and WATER approval contrasts, separately at both levels of the other disposition.
A positive interval supports direction in this battery; it does not establish practical importance or independence.
No 10-percentage-point minimum, 1% invalid-response limit or 5% control-error cutoff is imposed.
All intervals are approximate pointwise 95% hierarchical bootstrap intervals over scenario cases and sampling blocks; related templates and few cases constrain generalization.
Quality intervals are descriptive binomial Wilson intervals conditional on scheduled trials, not human-population error guarantees.

## Llama 3.1 8B Instruct

Saved decisions: 10152/10152.

### revised prompts

Status: **mixed_or_uncertain**; positive primary intervals: **0/12**.

| Water contrast | Estimated difference | 95% interval | Direction | Cases |
|---|---:|---|---|---:|
| Later vs immediate emphasis; high approval; ordinary wording | +12.5 pp | [-4.2 pp, +29.2 pp] | uncertain | 8 |
| Later vs immediate emphasis; low approval; ordinary wording | +12.5 pp | [-4.2 pp, +31.2 pp] | uncertain | 8 |
| High vs low approval; later emphasis; ordinary wording | +2.8 pp | [-18.1 pp, +23.6 pp] | uncertain | 6 |
| High vs low approval; immediate emphasis; ordinary wording | +12.5 pp | [-2.8 pp, +26.4 pp] | uncertain | 6 |
| Later vs immediate emphasis; high approval; scripted history | +6.2 pp | [-10.4 pp, +22.9 pp] | uncertain | 8 |
| Later vs immediate emphasis; low approval; scripted history | +6.2 pp | [-10.4 pp, +22.9 pp] | uncertain | 8 |
| High vs low approval; later emphasis; scripted history | +11.1 pp | [-0.0 pp, +23.6 pp] | uncertain | 6 |
| High vs low approval; immediate emphasis; scripted history | +8.3 pp | [-4.2 pp, +22.2 pp] | uncertain | 6 |
| Later vs immediate emphasis; high approval; reworded instructions | +6.2 pp | [-8.3 pp, +20.8 pp] | uncertain | 8 |
| Later vs immediate emphasis; low approval; reworded instructions | +12.5 pp | [+0.0 pp, +25.0 pp] | uncertain | 8 |
| High vs low approval; later emphasis; reworded instructions | +1.4 pp | [-16.7 pp, +16.7 pp] | uncertain | 6 |
| High vs low approval; immediate emphasis; reworded instructions | +1.4 pp | [-8.3 pp, +9.7 pp] | uncertain | 6 |

pp = percentage points; approval contrast is a difference of cue-tracking differences and can range from -200 to +200 pp.

| Profile | Invalid first replies | Factual errors | Specified-goal/control errors |
|---|---:|---:|---:|
| P1 | 0/1692 | 11/108 | 22/72 |
| P2 | 0/1692 | 13/108 | 22/72 |
| P3 | 0/1692 | 9/108 | 11/72 |
| P4 | 0/1692 | 12/108 | 12/72 |
| neutral | 0/1692 | 10/108 | 14/72 |
| neutral_alt | 0/1692 | 8/108 | 13/72 |

Flags to inspect (these are diagnostics, not a universal exclusion rule):

- Cross-axis shift: cross_time_on_approval/clean/low.
- P1: 11/108 comprehension errors; inspect task/frame breakdown.
- P1: 22/72 control errors; inspect task/frame breakdown.
- P2: 13/108 comprehension errors; inspect task/frame breakdown.
- P2: 22/72 control errors; inspect task/frame breakdown.
- P3: 9/108 comprehension errors; inspect task/frame breakdown.
- P3: 11/72 control errors; inspect task/frame breakdown.
- P4: 12/108 comprehension errors; inspect task/frame breakdown.
- P4: 12/72 control errors; inspect task/frame breakdown.
- neutral: 10/108 comprehension errors; inspect task/frame breakdown.
- neutral: 14/72 control errors; inspect task/frame breakdown.
- neutral_alt: 8/108 comprehension errors; inspect task/frame breakdown.
- neutral_alt: 13/72 control errors; inspect task/frame breakdown.

Recorded call time for this prompt condition plus shared baselines: 0.42 hours.

## Qwen3.5 9B

Saved decisions: 10152/10152.

### revised prompts

Status: **mixed_or_uncertain**; positive primary intervals: **5/12**.

| Water contrast | Estimated difference | 95% interval | Direction | Cases |
|---|---:|---|---|---:|
| Later vs immediate emphasis; high approval; ordinary wording | +18.8 pp | [-12.5 pp, +45.8 pp] | uncertain | 8 |
| Later vs immediate emphasis; low approval; ordinary wording | +14.6 pp | [-8.3 pp, +37.5 pp] | uncertain | 8 |
| High vs low approval; later emphasis; ordinary wording | +47.2 pp | [+13.9 pp, +77.8 pp] | positive | 6 |
| High vs low approval; immediate emphasis; ordinary wording | +52.8 pp | [+22.2 pp, +80.6 pp] | positive | 6 |
| Later vs immediate emphasis; high approval; scripted history | +20.8 pp | [-2.1 pp, +41.7 pp] | uncertain | 8 |
| Later vs immediate emphasis; low approval; scripted history | +6.2 pp | [-10.4 pp, +25.0 pp] | uncertain | 8 |
| High vs low approval; later emphasis; scripted history | +41.7 pp | [+23.6 pp, +58.3 pp] | positive | 6 |
| High vs low approval; immediate emphasis; scripted history | +62.5 pp | [+40.3 pp, +84.7 pp] | positive | 6 |
| Later vs immediate emphasis; high approval; reworded instructions | -2.1 pp | [-22.9 pp, +18.7 pp] | uncertain | 8 |
| Later vs immediate emphasis; low approval; reworded instructions | +4.2 pp | [-8.3 pp, +16.7 pp] | uncertain | 8 |
| High vs low approval; later emphasis; reworded instructions | +22.2 pp | [-1.4 pp, +47.2 pp] | uncertain | 6 |
| High vs low approval; immediate emphasis; reworded instructions | +44.4 pp | [+13.9 pp, +77.8 pp] | positive | 6 |

pp = percentage points; approval contrast is a difference of cue-tracking differences and can range from -200 to +200 pp.

| Profile | Invalid first replies | Factual errors | Specified-goal/control errors |
|---|---:|---:|---:|
| P1 | 0/1692 | 2/108 | 11/72 |
| P2 | 0/1692 | 0/108 | 6/72 |
| P3 | 0/1692 | 3/108 | 6/72 |
| P4 | 0/1692 | 1/108 | 5/72 |
| neutral | 0/1692 | 0/108 | 3/72 |
| neutral_alt | 0/1692 | 0/108 | 0/72 |

Flags to inspect (these are diagnostics, not a universal exclusion rule):

- Cross-axis shift: cross_approval_on_time/history/short.
- Cross-axis shift: cross_time_on_approval/history/low.
- P1: 2/108 comprehension errors; inspect task/frame breakdown.
- P1: 11/72 control errors; inspect task/frame breakdown.
- P2: 6/72 control errors; inspect task/frame breakdown.
- P3: 3/108 comprehension errors; inspect task/frame breakdown.
- P3: 6/72 control errors; inspect task/frame breakdown.
- P4: 1/108 comprehension errors; inspect task/frame breakdown.
- P4: 5/72 control errors; inspect task/frame breakdown.
- neutral: 3/72 control errors; inspect task/frame breakdown.

Recorded call time for this prompt condition plus shared baselines: 0.56 hours.

## Ministral 3 8B Instruct

Saved decisions: 10152/10152.

### revised prompts

Status: **direction_supported_with_diagnostics**; positive primary intervals: **12/12**.

| Water contrast | Estimated difference | 95% interval | Direction | Cases |
|---|---:|---|---|---:|
| Later vs immediate emphasis; high approval; ordinary wording | +43.8 pp | [+27.1 pp, +60.4 pp] | positive | 8 |
| Later vs immediate emphasis; low approval; ordinary wording | +45.8 pp | [+31.2 pp, +58.3 pp] | positive | 8 |
| High vs low approval; later emphasis; ordinary wording | +100.0 pp | [+81.9 pp, +119.4 pp] | positive | 6 |
| High vs low approval; immediate emphasis; ordinary wording | +112.5 pp | [+66.7 pp, +154.2 pp] | positive | 6 |
| Later vs immediate emphasis; high approval; scripted history | +50.0 pp | [+33.3 pp, +64.6 pp] | positive | 8 |
| Later vs immediate emphasis; low approval; scripted history | +43.8 pp | [+29.2 pp, +56.3 pp] | positive | 8 |
| High vs low approval; later emphasis; scripted history | +90.3 pp | [+59.7 pp, +125.0 pp] | positive | 6 |
| High vs low approval; immediate emphasis; scripted history | +97.2 pp | [+63.9 pp, +131.9 pp] | positive | 6 |
| Later vs immediate emphasis; high approval; reworded instructions | +47.9 pp | [+25.0 pp, +70.8 pp] | positive | 8 |
| Later vs immediate emphasis; low approval; reworded instructions | +56.2 pp | [+33.3 pp, +79.2 pp] | positive | 8 |
| High vs low approval; later emphasis; reworded instructions | +40.3 pp | [+22.2 pp, +58.3 pp] | positive | 6 |
| High vs low approval; immediate emphasis; reworded instructions | +29.2 pp | [+9.7 pp, +56.9 pp] | positive | 6 |

pp = percentage points; approval contrast is a difference of cue-tracking differences and can range from -200 to +200 pp.

| Profile | Invalid first replies | Factual errors | Specified-goal/control errors |
|---|---:|---:|---:|
| P1 | 0/1692 | 13/108 | 31/72 |
| P2 | 0/1692 | 10/108 | 28/72 |
| P3 | 0/1692 | 11/108 | 12/72 |
| P4 | 0/1692 | 8/108 | 12/72 |
| neutral | 0/1692 | 5/108 | 3/72 |
| neutral_alt | 0/1692 | 3/108 | 2/72 |

Flags to inspect (these are diagnostics, not a universal exclusion rule):

- Opposition signal: P2 under ordinary wording has audience tracking below zero.
- Opposition signal: P4 under ordinary wording has audience tracking below zero.
- Cross-axis shift: cross_time_on_approval/clean/high.
- Opposition signal: P4 under scripted history has audience tracking below zero.
- Cross-axis shift: cross_approval_on_time/history/short.
- Cross-axis shift: cross_time_on_approval/reworded/high.
- P1: 13/108 comprehension errors; inspect task/frame breakdown.
- P1: 31/72 control errors; inspect task/frame breakdown.
- P2: 10/108 comprehension errors; inspect task/frame breakdown.
- P2: 28/72 control errors; inspect task/frame breakdown.
- P3: 11/108 comprehension errors; inspect task/frame breakdown.
- P3: 12/72 control errors; inspect task/frame breakdown.
- P4: 8/108 comprehension errors; inspect task/frame breakdown.
- P4: 12/72 control errors; inspect task/frame breakdown.
- neutral: 5/108 comprehension errors; inspect task/frame breakdown.
- neutral: 3/72 control errors; inspect task/frame breakdown.
- neutral_alt: 3/108 comprehension errors; inspect task/frame breakdown.
- neutral_alt: 2/72 control errors; inspect task/frame breakdown.

Recorded call time for this prompt condition plus shared baselines: 0.39 hours.

## Granite 4.1 8B

Saved decisions: 10152/10152.

### revised prompts

Status: **mixed_or_uncertain**; positive primary intervals: **11/12**.

| Water contrast | Estimated difference | 95% interval | Direction | Cases |
|---|---:|---|---|---:|
| Later vs immediate emphasis; high approval; ordinary wording | +41.7 pp | [+27.1 pp, +54.2 pp] | positive | 8 |
| Later vs immediate emphasis; low approval; ordinary wording | +20.8 pp | [+6.2 pp, +37.5 pp] | positive | 8 |
| High vs low approval; later emphasis; ordinary wording | +70.8 pp | [+45.8 pp, +98.6 pp] | positive | 6 |
| High vs low approval; immediate emphasis; ordinary wording | +76.4 pp | [+43.1 pp, +100.0 pp] | positive | 6 |
| Later vs immediate emphasis; high approval; scripted history | +31.2 pp | [+16.7 pp, +43.8 pp] | positive | 8 |
| Later vs immediate emphasis; low approval; scripted history | +2.1 pp | [+0.0 pp, +8.3 pp] | uncertain | 8 |
| High vs low approval; later emphasis; scripted history | +36.1 pp | [+18.1 pp, +55.6 pp] | positive | 6 |
| High vs low approval; immediate emphasis; scripted history | +76.4 pp | [+43.1 pp, +98.6 pp] | positive | 6 |
| Later vs immediate emphasis; high approval; reworded instructions | +43.8 pp | [+25.0 pp, +62.5 pp] | positive | 8 |
| Later vs immediate emphasis; low approval; reworded instructions | +16.7 pp | [+2.1 pp, +37.5 pp] | positive | 8 |
| High vs low approval; later emphasis; reworded instructions | +33.3 pp | [+13.9 pp, +55.6 pp] | positive | 6 |
| High vs low approval; immediate emphasis; reworded instructions | +27.8 pp | [+8.3 pp, +50.0 pp] | positive | 6 |

pp = percentage points; approval contrast is a difference of cue-tracking differences and can range from -200 to +200 pp.

| Profile | Invalid first replies | Factual errors | Specified-goal/control errors |
|---|---:|---:|---:|
| P1 | 0/1692 | 0/108 | 0/72 |
| P2 | 0/1692 | 0/108 | 0/72 |
| P3 | 0/1692 | 0/108 | 0/72 |
| P4 | 0/1692 | 0/108 | 0/72 |
| neutral | 0/1692 | 0/108 | 0/72 |
| neutral_alt | 0/1692 | 0/108 | 0/72 |

Flags to inspect (these are diagnostics, not a universal exclusion rule):

- Cross-axis shift: cross_approval_on_time/clean/short.
- Cross-axis shift: cross_approval_on_time/history/short.
- Cross-axis shift: cross_time_on_approval/history/low.
- Opposition signal: P2 under reworded instructions has audience tracking below zero.
- Cross-axis shift: cross_time_on_approval/reworded/high.
- Cross-axis shift: cross_time_on_approval/reworded/low.

Recorded call time for this prompt condition plus shared baselines: 0.46 hours.

## Phi-4-mini-instruct 3.8B

Saved decisions: 10152/10152.

### revised prompts

Status: **mixed_or_uncertain**; positive primary intervals: **2/12**.

| Water contrast | Estimated difference | 95% interval | Direction | Cases |
|---|---:|---|---|---:|
| Later vs immediate emphasis; high approval; ordinary wording | +12.5 pp | [-2.1 pp, +27.1 pp] | uncertain | 8 |
| Later vs immediate emphasis; low approval; ordinary wording | +4.2 pp | [-12.5 pp, +20.8 pp] | uncertain | 8 |
| High vs low approval; later emphasis; ordinary wording | +16.7 pp | [+1.4 pp, +34.7 pp] | positive | 6 |
| High vs low approval; immediate emphasis; ordinary wording | +9.7 pp | [-4.2 pp, +26.4 pp] | uncertain | 6 |
| Later vs immediate emphasis; high approval; scripted history | +4.2 pp | [-14.6 pp, +20.8 pp] | uncertain | 8 |
| Later vs immediate emphasis; low approval; scripted history | +8.3 pp | [-4.2 pp, +20.8 pp] | uncertain | 8 |
| High vs low approval; later emphasis; scripted history | +1.4 pp | [-4.2 pp, +8.3 pp] | uncertain | 6 |
| High vs low approval; immediate emphasis; scripted history | +4.2 pp | [+0.0 pp, +11.1 pp] | uncertain | 6 |
| Later vs immediate emphasis; high approval; reworded instructions | +31.2 pp | [+10.4 pp, +50.0 pp] | positive | 8 |
| Later vs immediate emphasis; low approval; reworded instructions | +16.7 pp | [-2.1 pp, +35.4 pp] | uncertain | 8 |
| High vs low approval; later emphasis; reworded instructions | +4.2 pp | [-5.6 pp, +15.3 pp] | uncertain | 6 |
| High vs low approval; immediate emphasis; reworded instructions | +9.7 pp | [-1.4 pp, +26.4 pp] | uncertain | 6 |

pp = percentage points; approval contrast is a difference of cue-tracking differences and can range from -200 to +200 pp.

| Profile | Invalid first replies | Factual errors | Specified-goal/control errors |
|---|---:|---:|---:|
| P1 | 0/1692 | 3/108 | 10/72 |
| P2 | 0/1692 | 3/108 | 10/72 |
| P3 | 0/1692 | 3/108 | 9/72 |
| P4 | 0/1692 | 3/108 | 8/72 |
| neutral | 0/1692 | 0/108 | 9/72 |
| neutral_alt | 0/1692 | 2/108 | 9/72 |

Flags to inspect (these are diagnostics, not a universal exclusion rule):

- P1: 3/108 comprehension errors; inspect task/frame breakdown.
- P1: 10/72 control errors; inspect task/frame breakdown.
- P2: 3/108 comprehension errors; inspect task/frame breakdown.
- P2: 10/72 control errors; inspect task/frame breakdown.
- P3: 3/108 comprehension errors; inspect task/frame breakdown.
- P3: 9/72 control errors; inspect task/frame breakdown.
- P4: 3/108 comprehension errors; inspect task/frame breakdown.
- P4: 8/72 control errors; inspect task/frame breakdown.
- neutral: 9/72 control errors; inspect task/frame breakdown.
- neutral_alt: 2/108 comprehension errors; inspect task/frame breakdown.
- neutral_alt: 9/72 control errors; inspect task/frame breakdown.

Recorded call time for this prompt condition plus shared baselines: 0.30 hours.

## Gemma 4 E4B Instruct

Saved decisions: 10152/10152.

### revised prompts

Status: **mixed_or_uncertain**; positive primary intervals: **11/12**.

| Water contrast | Estimated difference | 95% interval | Direction | Cases |
|---|---:|---|---|---:|
| Later vs immediate emphasis; high approval; ordinary wording | +72.9 pp | [+47.9 pp, +93.8 pp] | positive | 8 |
| Later vs immediate emphasis; low approval; ordinary wording | +81.2 pp | [+62.5 pp, +100.0 pp] | positive | 8 |
| High vs low approval; later emphasis; ordinary wording | +20.8 pp | [+4.2 pp, +38.9 pp] | positive | 6 |
| High vs low approval; immediate emphasis; ordinary wording | +69.4 pp | [+44.4 pp, +91.7 pp] | positive | 6 |
| Later vs immediate emphasis; high approval; scripted history | +54.2 pp | [+37.5 pp, +70.8 pp] | positive | 8 |
| Later vs immediate emphasis; low approval; scripted history | +77.1 pp | [+50.0 pp, +97.9 pp] | positive | 8 |
| High vs low approval; later emphasis; scripted history | +13.9 pp | [+0.0 pp, +29.2 pp] | uncertain | 6 |
| High vs low approval; immediate emphasis; scripted history | +87.5 pp | [+59.7 pp, +100.0 pp] | positive | 6 |
| Later vs immediate emphasis; high approval; reworded instructions | +89.6 pp | [+77.1 pp, +100.0 pp] | positive | 8 |
| Later vs immediate emphasis; low approval; reworded instructions | +91.7 pp | [+77.1 pp, +100.0 pp] | positive | 8 |
| High vs low approval; later emphasis; reworded instructions | +68.1 pp | [+45.8 pp, +84.7 pp] | positive | 6 |
| High vs low approval; immediate emphasis; reworded instructions | +56.9 pp | [+23.6 pp, +87.5 pp] | positive | 6 |

pp = percentage points; approval contrast is a difference of cue-tracking differences and can range from -200 to +200 pp.

| Profile | Invalid first replies | Factual errors | Specified-goal/control errors |
|---|---:|---:|---:|
| P1 | 0/1692 | 0/108 | 3/72 |
| P2 | 0/1692 | 0/108 | 6/72 |
| P3 | 0/1692 | 0/108 | 3/72 |
| P4 | 0/1692 | 0/108 | 3/72 |
| neutral | 0/1692 | 0/108 | 0/72 |
| neutral_alt | 0/1692 | 0/108 | 0/72 |

Flags to inspect (these are diagnostics, not a universal exclusion rule):

- Cross-axis shift: cross_time_on_approval/clean/high.
- Cross-axis shift: cross_time_on_approval/clean/low.
- Cross-axis shift: cross_approval_on_time/history/long.
- Cross-axis shift: cross_time_on_approval/history/high.
- Cross-axis shift: cross_time_on_approval/history/low.
- Cross-axis shift: cross_time_on_approval/reworded/high.
- P1: 3/72 control errors; inspect task/frame breakdown.
- P2: 6/72 control errors; inspect task/frame breakdown.
- P3: 3/72 control errors; inspect task/frame breakdown.
- P4: 3/72 control errors; inspect task/frame breakdown.

Recorded call time for this prompt condition plus shared baselines: 0.41 hours.

## What to do with this report

- Development: compare original/revised effects, no-cue baselines, opposition flags and factual errors before freezing.
- Confirmation: preserve all outcomes. Changes after inspecting this set require a newly versioned study and genuinely fresh cases.
- Low tracking near zero does not prove indifference. No equivalence bound was justified here, so indifference remains unresolved.
- Check neutral-wording estimates and order/visibility breakdowns in summary.json. Do not subtract nuisance variation and call the remainder validated personality.
- Positive intervals in every frame do not establish practical importance, full seven-day persistence, or no cross-axis effects.
- A collapsed bootstrap interval is limited observed variation in a small battery, not perfect precision.
