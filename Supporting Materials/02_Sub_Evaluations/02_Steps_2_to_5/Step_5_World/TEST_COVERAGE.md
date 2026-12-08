# Rule-to-check map

Run launcher 01 for current results. A pass is engineering evidence for these
cases, not proof that all possible future modifications are correct.

| Rule area | Checks |
|---|---|
| Shared v0.3 inputs | Hash gate accepts exact source snapshots/originals and rejects an edited JSON reference; duplicate JSON keys and non-finite constants rejected. |
| Residents and offices | Exactly two residents per profile/need cell; eight council members with two per profile; ruler selected independently; random draw independence. |
| Supply and time | All nine seven-day supply/government runs; weekly totals 126/168/210; day-four shortage; fixed population and needs; reserve carried to next morning. |
| Policy validation | Exact fields, finite nonnegative amounts, pool and capacity limits, valid distribution, no boolean numbers or silent clipping; cap null distinct from zero. |
| Proposals and rounds | Numeric deduplication (including signed zero); stable IDs independent of dictionary order; non-officeholder packages eligible; 60-word boundary and empty messages; prose has no executable powers. Frozen contexts, round barriers and deliberate provider-mutation isolation. |
| Authority | Assembly majority >12; council majority >4; nonbinding majority cannot overrule councillors; ruler can override own first preference; non-ruler selection rejected. |
| Voting edge cases | Sole candidate still collects ballots, no contested claim; strict majority vs exact half; ties for first and second finalist places; unique leader retained; tied runoff; missing/invalid ballots stop. |
| Allocation | Hand-calculated equal and proportional examples, capped water filling, no water, cap zero, huge finite cap, temporary pool above storage capacity, R is a stock. |
| Storage and gifts | Proportional acceptance and rejection, full storage, gifts unaffected by rejected offers, simultaneous order independence, self/invalid/over-budget gifts rejected, incoming gift cannot fund outgoing action, cap cannot be bypassed, gift can help below need/cap. |
| Consumption and shortages | Worked day 30=11.2+18.8; original need preserved; automatic returns distinct from contributions; proportional return overflow; no private carryover; cumulative shortages. |
| Conservation | 300 reproducible randomized feasible policies/transfers; daily identity using per-resident consumption; finite/nonnegative states, capacity, caps and proportionality among uncapped residents; whole-run identity. |
| Output/privacy/checkpoints | Public records never contain individual preference objects; owner files contain only own private choices; stage provider never sees another's private choices; six checkpoint copies; pre-role no future offices; questionnaire status disabled. |
| Reproducibility | Matched population, forecast and message orders; event-indexed tie variates unaffected by previous draws; full explicit script replay; deterministic output verification; edited day record detected. |
| Failures and repair | Exactly one repair with original/error and unchanged state; second failure stops; earlier complete days and raw failures preserved; no fallback policy; unused scripted repairs rejected. |

Later gates remain separate: Step 4 disposition validation, Step 6 LLM/privacy/
history-capacity tests, Step 7 verified questionnaires, end-to-end model pilots,
replication schedule and main-study inference. There are no synthetic PVQ scores,
human-distance claims or government rankings in this kit.
