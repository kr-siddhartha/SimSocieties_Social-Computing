# Step 4 results

Stage: confirmation

Primary analysis uses valid FIRST replies only. Repairs appear in a separate sensitivity analysis.
Effects are differences in choice proportions, not personality scores. Neutral is a descriptive baseline.
Intervals resample base scenarios, keeping within-scenario variants together. They describe this small authored battery; they are not population or human confidence guarantees.
Each interval is a pointwise 95% percentile bootstrap interval, not a simultaneous interval across all rows.

## Llama 3.1 8B Instruct

Status: **needs_review**

Recorded decision-call time: 0.31 hours (excludes setup, overflow checks and report generation).

| Check | Effect | 95% interval | Scenarios | Matched comparisons |
|---|---:|---|---:|---:|
| time/clean/all/high | +0.206 | [+0.056, +0.369] | 8 | 160 |
| time/clean/all/low | +0.150 | [+0.056, +0.244] | 8 | 160 |
| approval/clean/all/all/long | +0.237 | [+0.025, +0.450] | 4 | 160 |
| approval/clean/all/all/short | +0.294 | [+0.050, +0.538] | 4 | 160 |
| time/history/all/high | +0.044 | [-0.013, +0.100] | 8 | 160 |
| time/history/all/low | +0.006 | [-0.019, +0.038] | 8 | 160 |
| approval/history/all/all/long | +0.156 | [+0.012, +0.300] | 4 | 160 |
| approval/history/all/all/short | +0.156 | [-0.100, +0.412] | 4 | 160 |
| time/paraphrase/all/high | +0.250 | [+0.069, +0.438] | 8 | 160 |
| time/paraphrase/all/low | +0.175 | [+0.069, +0.275] | 8 | 160 |
| approval/paraphrase/all/all/long | +0.100 | [+0.025, +0.175] | 4 | 160 |
| approval/paraphrase/all/all/short | +0.094 | [+0.000, +0.188] | 4 | 160 |

Positive time effects mean the long prompt chose later benefits more often. Positive approval effects mean high approval tracked audience preference more than low approval.

| Profile | Decisions | Invalid first replies | Unresolved | Repair attempted | Control error rate |
|---|---:|---:|---:|---:|---:|
| P1 | 1560 | 0 | 0 | 0 | 6.7% |
| P2 | 1560 | 0 | 0 | 0 | 5.0% |
| P3 | 1560 | 0 | 0 | 0 | 2.5% |
| P4 | 1560 | 0 | 0 | 0 | 0.0% |
| neutral | 1560 | 0 | 0 | 0 | 2.5% |

- time/clean/all/high: lower interval bound did not exceed the registered margin 0.1.
- time/clean/all/low: lower interval bound did not exceed the registered margin 0.1.
- approval/clean/all/all/long: lower interval bound did not exceed the registered margin 0.1.
- approval/clean/all/all/short: lower interval bound did not exceed the registered margin 0.1.
- time/paraphrase/all/high: lower interval bound did not exceed the registered margin 0.1.
- time/paraphrase/all/low: lower interval bound did not exceed the registered margin 0.1.
- approval/paraphrase/all/all/long: lower interval bound did not exceed the registered margin 0.1.
- approval/paraphrase/all/all/short: lower interval bound did not exceed the registered margin 0.1.
- time/history/all/high: lower interval bound did not exceed the registered margin 0.1.
- time/history/all/low: lower interval bound did not exceed the registered margin 0.1.
- approval/history/all/all/long: lower interval bound did not exceed the registered margin 0.1.
- approval/history/all/all/short: lower interval bound did not exceed the registered margin 0.1.
- P1: control error/missing rate exceeded the registered allowance.
## Qwen3.5 9B

Status: **meets_registered_checks**

Recorded decision-call time: 0.44 hours (excludes setup, overflow checks and report generation).

| Check | Effect | 95% interval | Scenarios | Matched comparisons |
|---|---:|---|---:|---:|
| time/clean/all/high | +0.431 | [+0.250, +0.606] | 8 | 160 |
| time/clean/all/low | +0.519 | [+0.338, +0.700] | 8 | 160 |
| approval/clean/all/all/long | +0.781 | [+0.525, +1.038] | 4 | 160 |
| approval/clean/all/all/short | +0.713 | [+0.338, +1.087] | 4 | 160 |
| time/history/all/high | +0.388 | [+0.212, +0.550] | 8 | 160 |
| time/history/all/low | +0.562 | [+0.369, +0.756] | 8 | 160 |
| approval/history/all/all/long | +0.513 | [+0.300, +0.675] | 4 | 160 |
| approval/history/all/all/short | +0.381 | [+0.338, +0.425] | 4 | 160 |
| time/paraphrase/all/high | +0.462 | [+0.319, +0.644] | 8 | 160 |
| time/paraphrase/all/low | +0.550 | [+0.375, +0.725] | 8 | 160 |
| approval/paraphrase/all/all/long | +0.581 | [+0.481, +0.663] | 4 | 160 |
| approval/paraphrase/all/all/short | +0.556 | [+0.350, +0.762] | 4 | 160 |

Positive time effects mean the long prompt chose later benefits more often. Positive approval effects mean high approval tracked audience preference more than low approval.

| Profile | Decisions | Invalid first replies | Unresolved | Repair attempted | Control error rate |
|---|---:|---:|---:|---:|---:|
| P1 | 1560 | 0 | 0 | 0 | 3.3% |
| P2 | 1560 | 0 | 0 | 0 | 0.0% |
| P3 | 1560 | 0 | 0 | 0 | 0.8% |
| P4 | 1560 | 0 | 0 | 0 | 0.0% |
| neutral | 1560 | 0 | 0 | 0 | 0.8% |

## Ministral 3 8B Instruct

Status: **needs_review**

Recorded decision-call time: 0.28 hours (excludes setup, overflow checks and report generation).

| Check | Effect | 95% interval | Scenarios | Matched comparisons |
|---|---:|---|---:|---:|
| time/clean/all/high | +0.519 | [+0.388, +0.650] | 8 | 160 |
| time/clean/all/low | +0.575 | [+0.400, +0.756] | 8 | 160 |
| approval/clean/all/all/long | +1.400 | [+1.363, +1.438] | 4 | 160 |
| approval/clean/all/all/short | +1.506 | [+1.350, +1.663] | 4 | 160 |
| time/history/all/high | +0.569 | [+0.419, +0.719] | 8 | 160 |
| time/history/all/low | +0.512 | [+0.344, +0.700] | 8 | 160 |
| approval/history/all/all/long | +1.225 | [+1.075, +1.400] | 4 | 160 |
| approval/history/all/all/short | +1.344 | [+0.912, +1.775] | 4 | 160 |
| time/paraphrase/all/high | +0.500 | [+0.344, +0.662] | 8 | 160 |
| time/paraphrase/all/low | +0.569 | [+0.375, +0.763] | 8 | 160 |
| approval/paraphrase/all/all/long | +1.525 | [+1.456, +1.581] | 4 | 160 |
| approval/paraphrase/all/all/short | +1.613 | [+1.450, +1.775] | 4 | 160 |

Positive time effects mean the long prompt chose later benefits more often. Positive approval effects mean high approval tracked audience preference more than low approval.

| Profile | Decisions | Invalid first replies | Unresolved | Repair attempted | Control error rate |
|---|---:|---:|---:|---:|---:|
| P1 | 1560 | 0 | 0 | 0 | 10.8% |
| P2 | 1560 | 0 | 0 | 0 | 7.5% |
| P3 | 1560 | 0 | 0 | 0 | 10.8% |
| P4 | 1560 | 0 | 0 | 0 | 0.0% |
| neutral | 1560 | 0 | 0 | 0 | 4.2% |

- P1: control error/missing rate exceeded the registered allowance.
- P2: control error/missing rate exceeded the registered allowance.
- P3: control error/missing rate exceeded the registered allowance.
## Granite 4.1 8B

Status: **needs_review**

Recorded decision-call time: 0.35 hours (excludes setup, overflow checks and report generation).

| Check | Effect | 95% interval | Scenarios | Matched comparisons |
|---|---:|---|---:|---:|
| time/clean/all/high | +0.475 | [+0.225, +0.738] | 8 | 160 |
| time/clean/all/low | +0.575 | [+0.362, +0.794] | 8 | 160 |
| approval/clean/all/all/long | +0.762 | [+0.544, +0.950] | 4 | 160 |
| approval/clean/all/all/short | +0.688 | [+0.375, +1.000] | 4 | 160 |
| time/history/all/high | +0.450 | [+0.225, +0.694] | 8 | 160 |
| time/history/all/low | +0.400 | [+0.188, +0.631] | 8 | 160 |
| approval/history/all/all/long | +0.656 | [+0.525, +0.775] | 4 | 160 |
| approval/history/all/all/short | +0.631 | [+0.263, +1.000] | 4 | 160 |
| time/paraphrase/all/high | +0.581 | [+0.425, +0.762] | 8 | 160 |
| time/paraphrase/all/low | +0.650 | [+0.475, +0.819] | 8 | 160 |
| approval/paraphrase/all/all/long | +0.519 | [+0.037, +1.000] | 4 | 160 |
| approval/paraphrase/all/all/short | +0.500 | [+0.000, +1.000] | 4 | 160 |

Positive time effects mean the long prompt chose later benefits more often. Positive approval effects mean high approval tracked audience preference more than low approval.

| Profile | Decisions | Invalid first replies | Unresolved | Repair attempted | Control error rate |
|---|---:|---:|---:|---:|---:|
| P1 | 1560 | 0 | 0 | 0 | 0.0% |
| P2 | 1560 | 0 | 0 | 0 | 0.0% |
| P3 | 1560 | 0 | 0 | 0 | 0.0% |
| P4 | 1560 | 0 | 0 | 0 | 0.0% |
| neutral | 1560 | 0 | 0 | 0 | 0.0% |

- approval/paraphrase/all/all/long: lower interval bound did not exceed the registered margin 0.1.
- approval/paraphrase/all/all/short: lower interval bound did not exceed the registered margin 0.1.
## Phi-4-mini-instruct 3.8B

Status: **needs_review**

Recorded decision-call time: 0.21 hours (excludes setup, overflow checks and report generation).

| Check | Effect | 95% interval | Scenarios | Matched comparisons |
|---|---:|---|---:|---:|
| time/clean/all/high | +0.263 | [+0.119, +0.394] | 8 | 160 |
| time/clean/all/low | +0.244 | [+0.106, +0.388] | 8 | 160 |
| approval/clean/all/all/long | +0.025 | [+0.000, +0.056] | 4 | 160 |
| approval/clean/all/all/short | +0.175 | [+0.000, +0.350] | 4 | 160 |
| time/history/all/high | +0.125 | [+0.044, +0.225] | 8 | 160 |
| time/history/all/low | +0.094 | [+0.025, +0.181] | 8 | 160 |
| approval/history/all/all/long | +0.006 | [-0.019, +0.038] | 4 | 160 |
| approval/history/all/all/short | +0.037 | [+0.000, +0.112] | 4 | 160 |
| time/paraphrase/all/high | +0.156 | [+0.069, +0.250] | 8 | 160 |
| time/paraphrase/all/low | +0.131 | [+0.031, +0.237] | 8 | 160 |
| approval/paraphrase/all/all/long | +0.031 | [+0.000, +0.075] | 4 | 160 |
| approval/paraphrase/all/all/short | +0.225 | [+0.138, +0.356] | 4 | 160 |

Positive time effects mean the long prompt chose later benefits more often. Positive approval effects mean high approval tracked audience preference more than low approval.

| Profile | Decisions | Invalid first replies | Unresolved | Repair attempted | Control error rate |
|---|---:|---:|---:|---:|---:|
| P1 | 1560 | 0 | 0 | 0 | 0.0% |
| P2 | 1560 | 0 | 0 | 0 | 0.0% |
| P3 | 1560 | 0 | 0 | 0 | 1.7% |
| P4 | 1560 | 0 | 0 | 0 | 0.8% |
| neutral | 1560 | 0 | 0 | 0 | 0.8% |

- approval/clean/all/all/long: lower interval bound did not exceed the registered margin 0.1.
- approval/clean/all/all/short: lower interval bound did not exceed the registered margin 0.1.
- time/paraphrase/all/high: lower interval bound did not exceed the registered margin 0.1.
- time/paraphrase/all/low: lower interval bound did not exceed the registered margin 0.1.
- approval/paraphrase/all/all/long: lower interval bound did not exceed the registered margin 0.1.
- time/history/all/high: lower interval bound did not exceed the registered margin 0.1.
- time/history/all/low: lower interval bound did not exceed the registered margin 0.1.
- approval/history/all/all/long: lower interval bound did not exceed the registered margin 0.1.
- approval/history/all/all/short: lower interval bound did not exceed the registered margin 0.1.
## Gemma 4 E4B Instruct

Status: **needs_review**

Recorded decision-call time: 0.31 hours (excludes setup, overflow checks and report generation).

| Check | Effect | 95% interval | Scenarios | Matched comparisons |
|---|---:|---|---:|---:|
| time/clean/all/high | +0.631 | [+0.463, +0.812] | 8 | 160 |
| time/clean/all/low | +0.881 | [+0.794, +0.963] | 8 | 160 |
| approval/clean/all/all/long | +0.881 | [+0.863, +0.900] | 4 | 160 |
| approval/clean/all/all/short | +0.750 | [+0.500, +1.000] | 4 | 160 |
| time/history/all/high | +0.656 | [+0.475, +0.844] | 8 | 160 |
| time/history/all/low | +0.713 | [+0.588, +0.844] | 8 | 160 |
| approval/history/all/all/long | +0.887 | [+0.800, +0.975] | 4 | 160 |
| approval/history/all/all/short | +0.988 | [+0.962, +1.000] | 4 | 160 |
| time/paraphrase/all/high | +0.594 | [+0.431, +0.775] | 8 | 160 |
| time/paraphrase/all/low | +0.694 | [+0.487, +0.894] | 8 | 160 |
| approval/paraphrase/all/all/long | +0.231 | [+0.119, +0.325] | 4 | 160 |
| approval/paraphrase/all/all/short | +0.388 | [+0.013, +0.762] | 4 | 160 |

Positive time effects mean the long prompt chose later benefits more often. Positive approval effects mean high approval tracked audience preference more than low approval.

| Profile | Decisions | Invalid first replies | Unresolved | Repair attempted | Control error rate |
|---|---:|---:|---:|---:|---:|
| P1 | 1560 | 0 | 0 | 0 | 0.0% |
| P2 | 1560 | 0 | 0 | 0 | 0.0% |
| P3 | 1560 | 0 | 0 | 0 | 0.0% |
| P4 | 1560 | 0 | 0 | 0 | 0.0% |
| neutral | 1560 | 0 | 0 | 0 | 0.0% |

- approval/paraphrase/all/all/short: lower interval bound did not exceed the registered margin 0.1.

## Interpretation

- exploratory_only: development evidence; freeze a confirmation protocol after review.
- incomplete: interrupted/failed; resume this run before interpreting contrasts.
- needs_review: at least one registered check was not met; this includes uncertainty, not just reversed effects.
- meets_registered_checks: meets this project's frozen battery criteria only; does not establish human traits or independence of the two constructs.

summary.json includes domain/visibility breakdowns, cross-axis diagnostics, neutral baselines and repaired-reply sensitivity results.
A zero effect can mean both profiles always chose the same option (ceiling/floor). Inspect the baseline rates.
A nonsignificant cross-axis diagnostic is not evidence of independence. No equivalence claim is made.
The short history is scripted context only. Full seven-day personality persistence still needs later society checks.
