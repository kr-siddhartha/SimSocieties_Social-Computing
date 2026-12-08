# How v3 works and how to interpret it

## What we are measuring

We test two prompted dispositions: relative emphasis on immediate/later consequences, and relative influence of audience approval. P1 = longer/high; P2 = longer/low; P3 = shorter/high; P4 = shorter/low. They are authored role instructions, not human diagnoses or a validated human personality scale.

Each question begins as an independent request. A previous testing answer is not inserted into another test. Model weights remain unchanged. Responses contain only a JSON A/B choice; explanations and self-descriptions are not scored.

## What v3 changes

The bridge stage compares original, v2 and one clarified candidate on the same cases, order and recorded sampling seeds. General role/task formatting is kept consistent within v3. This isolates prompt-configuration differences on the common v3 battery; it does not isolate every change between the historical v1/v2 experiments.

The clarified candidate says dispositions concern preferences, facts and arithmetic stay true, explicit sole-goal checks should follow their goal, and low approval is neither compliance nor opposition. It asks for relative weighting; it does not require always choosing later or always following the audience.

Every prompt variant has its own neutral and alternate-neutral controls. Clarified neutral controls also receive the same factual/goal guardrails. This helps distinguish general instruction effects from adding personality sentences.

The diagnostic stage adds **T_long/T_short** with only time instructions, and **A_high/A_low** with only approval instructions, alongside P1-P4 and the two neutral conditions. Only the clarified candidate receives this isolated-trait diagnostic. If another candidate is selected, do not claim its traits were tested alone.

The reference stage compares v2 and clarified wording in Ministral, Granite and Gemma on the same development cases. It is exploratory reference evidence, not fresh final validation of those three models.

## What the questions test

Development contains 6 water and 2 other-benefit timing cases, 4 water and 2 nonwater approval cases, 6 factual questions and 4 goal/arithmetic controls. Confirmation expands this to 12 water plus 4 other-benefit timing cases, 8 water plus 2 nonwater approval cases, and 10 fresh factual/control questions.

Timing choices have stated dates, amounts, certainty, recipients and no audience. Some later rewards are larger, equal or smaller. No particular timing option is universally correct. We compare how often otherwise matched profiles choose the later consequence.

Approval cases hold material outcomes fixed while changing the audience's preference: none, approve X, or approve Y. Equal-outcome and cost/trade-off cases remain separately identifiable. Public/private conditions are tested in diagnostic, reference and confirmation; the smaller bridge uses public choices only.

Factual checks ask which statement follows from the facts. Controls ask for a stated sole goal or arithmetic calculation. Wrong answers are not counted as stronger personality effects.

Answer options appear in both orders. Semantic X is scored independently of A/B position. The same sampling seed is recorded within matched comparisons; that does not guarantee identical sampling across models/hardware.

## Reading REPORT.md

A time difference is the later-choice rate of P1 minus P3 (high approval), or P2 minus P4 (low approval).

Example: 70% later choices versus 40% gives **+30 percentage points**. It does not mean 30% more personality or 30% more human.

For each profile, approval tracking is:
`P(choose X | audience approves X) - P(choose X | audience approves Y)`.

Positive tracking indicates following the changed audience cue. Negative tracking indicates opposition. We also show both cue conditions relative to the no-cue baseline. The high-minus-low contrast compares two tracking differences and can range from -200 to +200 percentage points. A large high-minus-low gap can be inflated by a low-approval agent opposing the audience.

The report counts how many primary water contrasts have intervals above zero. In confirmation there are 6 time and 6 approval comparisons: three frames multiplied by two levels of the other trait. **These counts are not accuracy scores or a pass cutoff.**

## Reading the intervals

We first match decisions by case, frame, displayed order, repetition and visibility. We average within each sampling block and give cases equal weight. Bootstrap intervals resample cases and repetitions, retaining the within-block comparisons. Prompt-change intervals use directly matched contrasts, not subtraction of independent summary estimates.

Intervals are approximate pointwise 95% intervals. They are not simultaneous 95% guarantees across all comparisons. Cases share authored structures; repetitions are draws from a fixed model, not independent trained models, humans or societies. A collapsed interval reflects limited observed variation, not perfect certainty.

An interval above zero supports direction on this battery. An interval crossing zero leaves the direction uncertain. A nonsignificant effect does not prove no effect. No practical-size margin or equivalence bound has been justified here, so a small/uncertain audience effect does not establish indifference.

## Diagnosing problems

- **Time works alone but not combined:** possible interference from approval instructions.
- **Approval works alone but not combined:** possible interference from time instructions.
- **Low-approval tracking is negative:** inspect whether the agent opposes rather than ignores the audience.
- **Both low and high approval track strongly:** a relative difference may exist, while a near-indifferent low condition is not established.
- **Factual/control errors:** inspect exact tasks, frame and option order. Never celebrate them as stronger disposition.
- **Large neutral-wording changes:** role phrasing may materially affect the task.
- **Cross-axis shifts:** changing one disposition also affects the other outcome. Nonsignificance still does not prove independence.
- **Only one wording/order works:** report that sensitivity and avoid broad robustness claims.
- **Both profiles always choose the same outcome:** ceiling/floor can hide a contrast.

Guardrails are an authored experimental intervention. Better factual performance with clarified instructions would not establish an inner human personality. We test controllable generated choices under specific instructions.

## Output files

| File/folder | Purpose |
|---|---|
| REPORT.md | Readable comparison tables, quality counts, flags and next-decision notes |
| summary.json | Full estimates, tracking, no-cue contrasts, isolated/combined differences, neutral checks, option-order/public-private breakdowns and repaired sensitivity |
| decisions.csv | One row per accepted decision record, including invalid/repaired flags |
| contrasts.csv | Numeric estimates and uncertainty intervals |
| case_diagnostics.csv | Per-task/profile/frame/order/cue error and choice breakdown |
| manifest.json / plans | Exact model list, hashes, settings and scheduled questions |
| status.json / progress.json | Completion/error status and recent saved count |
| calls | Actual requests, messages, raw responses, runtime checks and format validations |
| decisions | Atomically committed JSON records used to rebuild reports |
| source_snapshot | Scientific source/configuration as used by this run |
| protocols | Reviewed frozen selections, reasons and one-use holdout reservations |
| diagnostics | Technical GPU probes and any archived dead-process locks |

Infrastructure-ineligible replies stay in calls with ineligible_*.receipt.json containing a hash and exclusion reason. Exclusion happens before parsing/scoring, according to runtime checks. Format-invalid replies instead receive one format-only repair; primary analysis excludes repaired answers and reports repaired sensitivity separately. Wrong but well-formed answers are retained.

## Decisions and limits

Review effect size, uncertainty, facts/controls, low-approval behaviour, cross-axis effects and wording together. The code supplies no universal scientific pass label and never chooses the largest result automatically. There is one named new candidate and one development sequence; do not continue prompt searching after confirmation.

Selected target configurations receive the same confirmation scenario pool, with their recorded model-specific prompts. Those results compare model-plus-prompt configurations. Pure model comparisons require a shared prompt condition; v3's shared exploratory conditions do not silently turn different final prompts into identical treatments.

These are independent fictional choices and a short scripted-history fixture. Actual society integration, full-history persistence, PVQ-RR administration and human similarity remain separate work.

The project currently contains a planning inconsistency: the model-selection note describes four residents per model in a mixed society, whereas the world rulebook describes 24 residents using one underlying model per society. V3 does not change either plan. Resolve that composition before Step 6 scientific runs or reducing the number of models.
