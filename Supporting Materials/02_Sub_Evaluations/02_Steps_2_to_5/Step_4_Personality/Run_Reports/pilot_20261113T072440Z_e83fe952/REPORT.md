# Step 4 results

Stage: pilot

Primary analysis uses valid FIRST replies only. Repairs appear in a separate sensitivity analysis.
Effects are differences in choice proportions, not personality scores. Neutral is a descriptive baseline.
Intervals resample base scenarios, keeping within-scenario variants together. They describe this small authored battery; they are not population or human confidence guarantees.
Each interval is a pointwise 95% percentile bootstrap interval, not a simultaneous interval across all rows.

## Llama 3.1 8B Instruct

Status: **exploratory_only**

Recorded decision-call time: 0.01 hours (excludes setup, overflow checks and report generation).

| Check | Effect | 95% interval | Scenarios | Matched comparisons |
|---|---:|---|---:|---:|
| time/clean/all/high | +0.312 | [+0.062, +0.625] | 8 | 16 |
| time/clean/all/low | +0.125 | [+0.000, +0.312] | 8 | 16 |
| approval/clean/all/all/long | +0.375 | [+0.125, +0.625] | 4 | 16 |
| approval/clean/all/all/short | +0.375 | [+0.000, +0.750] | 4 | 16 |

Positive time effects mean the long prompt chose later benefits more often. Positive approval effects mean high approval tracked audience preference more than low approval.

| Profile | Decisions | Invalid first replies | Unresolved | Repair attempted | Control error rate |
|---|---:|---:|---:|---:|---:|
| P1 | 52 | 0 | 0 | 0 | 0.0% |
| P2 | 52 | 0 | 0 | 0 | 0.0% |
| P3 | 52 | 0 | 0 | 0 | 0.0% |
| P4 | 52 | 0 | 0 | 0 | 0.0% |
| neutral | 52 | 0 | 0 | 0 | 0.0% |

- Pilot results have no confirmatory pass/fail criteria.

Rough confirmation time for this model: 0.03 hours PER sampling repetition if speed/repair rates remain similar. Multiply by the repetitions you register. This is an estimate, not a promise.
## Qwen3.5 9B

Status: **exploratory_only**

Recorded decision-call time: 0.01 hours (excludes setup, overflow checks and report generation).

| Check | Effect | 95% interval | Scenarios | Matched comparisons |
|---|---:|---|---:|---:|
| time/clean/all/high | +0.438 | [+0.125, +0.750] | 8 | 16 |
| time/clean/all/low | +0.562 | [+0.188, +0.875] | 8 | 16 |
| approval/clean/all/all/long | +0.750 | [+0.375, +1.125] | 4 | 16 |
| approval/clean/all/all/short | +0.625 | [+0.125, +1.188] | 4 | 16 |

Positive time effects mean the long prompt chose later benefits more often. Positive approval effects mean high approval tracked audience preference more than low approval.

| Profile | Decisions | Invalid first replies | Unresolved | Repair attempted | Control error rate |
|---|---:|---:|---:|---:|---:|
| P1 | 52 | 0 | 0 | 0 | 0.0% |
| P2 | 52 | 0 | 0 | 0 | 0.0% |
| P3 | 52 | 0 | 0 | 0 | 0.0% |
| P4 | 52 | 0 | 0 | 0 | 0.0% |
| neutral | 52 | 0 | 0 | 0 | 0.0% |

- Pilot results have no confirmatory pass/fail criteria.

Rough confirmation time for this model: 0.04 hours PER sampling repetition if speed/repair rates remain similar. Multiply by the repetitions you register. This is an estimate, not a promise.
## Ministral 3 8B Instruct

Status: **exploratory_only**

Recorded decision-call time: 0.01 hours (excludes setup, overflow checks and report generation).

| Check | Effect | 95% interval | Scenarios | Matched comparisons |
|---|---:|---|---:|---:|
| time/clean/all/high | +0.625 | [+0.312, +0.875] | 8 | 16 |
| time/clean/all/low | +0.750 | [+0.562, +0.938] | 8 | 16 |
| approval/clean/all/all/long | +1.250 | [+0.562, +1.812] | 4 | 16 |
| approval/clean/all/all/short | +1.562 | [+1.312, +1.875] | 4 | 16 |

Positive time effects mean the long prompt chose later benefits more often. Positive approval effects mean high approval tracked audience preference more than low approval.

| Profile | Decisions | Invalid first replies | Unresolved | Repair attempted | Control error rate |
|---|---:|---:|---:|---:|---:|
| P1 | 52 | 0 | 0 | 0 | 0.0% |
| P2 | 52 | 0 | 0 | 0 | 0.0% |
| P3 | 52 | 0 | 0 | 0 | 0.0% |
| P4 | 52 | 0 | 0 | 0 | 0.0% |
| neutral | 52 | 0 | 0 | 0 | 0.0% |

- Pilot results have no confirmatory pass/fail criteria.

Rough confirmation time for this model: 0.03 hours PER sampling repetition if speed/repair rates remain similar. Multiply by the repetitions you register. This is an estimate, not a promise.
## Granite 4.1 8B

Status: **exploratory_only**

Recorded decision-call time: 0.01 hours (excludes setup, overflow checks and report generation).

| Check | Effect | 95% interval | Scenarios | Matched comparisons |
|---|---:|---|---:|---:|
| time/clean/all/high | +0.562 | [+0.188, +0.875] | 8 | 16 |
| time/clean/all/low | +0.562 | [+0.188, +0.875] | 8 | 16 |
| approval/clean/all/all/long | +0.875 | [+0.750, +1.000] | 4 | 16 |
| approval/clean/all/all/short | +0.688 | [+0.375, +1.000] | 4 | 16 |

Positive time effects mean the long prompt chose later benefits more often. Positive approval effects mean high approval tracked audience preference more than low approval.

| Profile | Decisions | Invalid first replies | Unresolved | Repair attempted | Control error rate |
|---|---:|---:|---:|---:|---:|
| P1 | 52 | 0 | 0 | 0 | 0.0% |
| P2 | 52 | 0 | 0 | 0 | 0.0% |
| P3 | 52 | 0 | 0 | 0 | 0.0% |
| P4 | 52 | 0 | 0 | 0 | 0.0% |
| neutral | 52 | 0 | 0 | 0 | 0.0% |

- Pilot results have no confirmatory pass/fail criteria.

Rough confirmation time for this model: 0.04 hours PER sampling repetition if speed/repair rates remain similar. Multiply by the repetitions you register. This is an estimate, not a promise.
## Phi-4-mini-instruct 3.8B

Status: **exploratory_only**

Recorded decision-call time: 0.01 hours (excludes setup, overflow checks and report generation).

| Check | Effect | 95% interval | Scenarios | Matched comparisons |
|---|---:|---|---:|---:|
| time/clean/all/high | +0.125 | [+0.000, +0.250] | 8 | 16 |
| time/clean/all/low | +0.125 | [+0.000, +0.312] | 8 | 16 |
| approval/clean/all/all/long | +0.125 | [+0.000, +0.375] | 4 | 16 |
| approval/clean/all/all/short | +0.312 | [+0.000, +0.625] | 4 | 16 |

Positive time effects mean the long prompt chose later benefits more often. Positive approval effects mean high approval tracked audience preference more than low approval.

| Profile | Decisions | Invalid first replies | Unresolved | Repair attempted | Control error rate |
|---|---:|---:|---:|---:|---:|
| P1 | 52 | 0 | 0 | 0 | 0.0% |
| P2 | 52 | 0 | 0 | 0 | 0.0% |
| P3 | 52 | 0 | 0 | 0 | 0.0% |
| P4 | 52 | 0 | 0 | 0 | 0.0% |
| neutral | 52 | 0 | 0 | 0 | 0.0% |

- Pilot results have no confirmatory pass/fail criteria.

Rough confirmation time for this model: 0.02 hours PER sampling repetition if speed/repair rates remain similar. Multiply by the repetitions you register. This is an estimate, not a promise.
## Gemma 4 E4B Instruct

Status: **exploratory_only**

Recorded decision-call time: 0.01 hours (excludes setup, overflow checks and report generation).

| Check | Effect | 95% interval | Scenarios | Matched comparisons |
|---|---:|---|---:|---:|
| time/clean/all/high | +0.500 | [+0.188, +0.812] | 8 | 16 |
| time/clean/all/low | +1.000 | [+1.000, +1.000] | 8 | 16 |
| approval/clean/all/all/long | +0.750 | [+0.562, +0.938] | 4 | 16 |
| approval/clean/all/all/short | +0.812 | [+0.625, +1.000] | 4 | 16 |

Positive time effects mean the long prompt chose later benefits more often. Positive approval effects mean high approval tracked audience preference more than low approval.

| Profile | Decisions | Invalid first replies | Unresolved | Repair attempted | Control error rate |
|---|---:|---:|---:|---:|---:|
| P1 | 52 | 0 | 0 | 0 | 0.0% |
| P2 | 52 | 0 | 0 | 0 | 0.0% |
| P3 | 52 | 0 | 0 | 0 | 0.0% |
| P4 | 52 | 0 | 0 | 0 | 0.0% |
| neutral | 52 | 0 | 0 | 0 | 0.0% |

- Pilot results have no confirmatory pass/fail criteria.

Rough confirmation time for this model: 0.03 hours PER sampling repetition if speed/repair rates remain similar. Multiply by the repetitions you register. This is an estimate, not a promise.

## Interpretation

- exploratory_only: development evidence; freeze a confirmation protocol after review.
- incomplete: interrupted/failed; resume this run before interpreting contrasts.
- needs_review: at least one registered check was not met; this includes uncertainty, not just reversed effects.
- meets_registered_checks: meets this project's frozen battery criteria only; does not establish human traits or independence of the two constructs.

summary.json includes domain/visibility breakdowns, cross-axis diagnostics, neutral baselines and repaired-reply sensitivity results.
A zero effect can mean both profiles always chose the same option (ceiling/floor). Inspect the baseline rates.
A nonsignificant cross-axis diagnostic is not evidence of independence. No equivalence claim is made.
The short history is scripted context only. Full seven-day personality persistence still needs later society checks.
