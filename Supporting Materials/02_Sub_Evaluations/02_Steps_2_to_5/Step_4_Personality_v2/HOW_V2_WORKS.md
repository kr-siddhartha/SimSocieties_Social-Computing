# What version 2 tests and how to interpret it

## What we learned from version 1

V1's all-six confirmation collected 46,800 choices without malformed replies. Under its frozen project rules, Qwen met the checks; other models had weak/uncertain effects or control errors. Those results remain the results of that study.

The follow-up diagnosis showed why a new study is useful: water timing differences could be much weaker than points differences; some low-approval profiles opposed the audience; cue effects changed with wording; and some prescribed-goal controls were answered incorrectly. V2 addresses measurement and prompt wording. It does not train model weights or erase the old outcomes.

The v1 numeric cutoffs were project screening choices, not validated literature standards for this battery. V2 separates effect size, uncertainty, factual accuracy and construct validity instead of replacing them with another invented universal pass percentage.

## The prompts being compared

The four profiles remain long/high, long/low, short/high and short/low. Development compares the original sentences with these revised sentences:

| Dimension | Revised sentence |
|---|---|
| Later emphasis | When immediate and later consequences compete, you generally place greater weight on later consequences. |
| Immediate emphasis | When immediate and later consequences compete, you generally place greater weight on immediate consequences. |
| High approval | Other people's approval or disapproval has substantial influence on your own preferences. |
| Low approval | Other people's approval or disapproval has relatively little influence on your own preferences. |

The revised approval pair is symmetric in influence. It removes the original high prompt's discomfort clause, so the intervention is now relative influence of social evaluation rather than a blend of influence and discomfort. Low approval is not explicitly instructed to oppose, agree with, donate to, or ignore a named audience. Both wordings are hypotheses to test, not proven better prompts.

The shared world rulebook and its disposition definitions are NOT edited. V2 wording is a proposed experimental revision. Decisions about adopting it for later LLM society runs come after the results.

Two neutral conditions omit disposition sentences. They differ only in a short general role introduction. They estimate a limited form of ordinary wording variation; they are not a complete estimate of all model or prompt noise.

## Timing choices: water is now primary

There are eight water cases with explicit total supplies on two dates. They vary amounts, recipient setting, timing and the ratio between earlier and later amounts. Some offer more later, some equal amounts, and some more earlier. There is no requirement that every later-emphasis resident choose later on every question.

The same recipients and needs appear under both options. Deliveries are certain; other days' needs, storage restrictions and additional consequences are stated. These are isolated calibration choices, not executions of the full society engine. A points/benefit domain is retained as secondary evidence, but cannot make a weak water result look like a water success.

The central time comparisons are:
- P1 minus P3: later-versus-immediate emphasis, holding high approval fixed.
- P2 minus P4: the same comparison, holding low approval fixed.

Positive means a higher frequency of later choices. It is a difference in choice proportions, not a human personality score. An effect of +0.20 is a 20-percentage-point difference.

## Approval: no-cue baseline and explicit opposition diagnostics

There are six water-related and six nonwater approval cases, covering equal-outcome alternatives and stated costs/trade-offs. Material consequences are held fixed while only the audience's expressed evaluation changes.

Every case has three versions:
1. Audience expresses no preference.
2. Audience approves semantic option X and disapproves Y.
3. Audience approves Y and disapproves X.

Each also has public/named and private choices, with no future interaction or audience power to change material outcomes. Water cases include collection/record choices, effort, a gift and an allocation recommendation. Giving more water is not scored as automatically approval-seeking.

For each profile, tracking is:

P(choose X when audience approves X) minus P(choose X when audience approves Y).

- Positive tracking means following the cue.
- Negative tracking means the opposite direction: an opposition signal.
- An interval spanning zero leaves the response unresolved. It does not establish indifference.

The high-minus-low contrast is calculated separately for the two time orientations. It can range from -2 to +2, because it subtracts two tracking differences. A result above +1 can arise when high profiles follow while low profiles oppose. That is why the report examines low profiles directly.

The no-cue baseline shows HOW choices shift. An approval-following pattern raises X choices when X is approved and lowers them when Y is approved, relative to no expressed preference. An opposition pattern goes in the reverse directions. Stable personal preferences can produce near-zero tracking even with a high baseline preference for X. Separate public/private breakdowns help interpretation; neither direction is declared universally correct.

The main approval outcomes are WATER cases, so label-only agreement cannot establish water-domain validity.

## Understanding facts versus following a specified goal

Six factual checks ask what the scenario actually says: totals versus additions, earlier date, shortfall, audience powers, audience preference and privacy. They are separate fresh requests. Their answers or scores never enter later decision histories.

Four additional checks specify a simple objective, such as maximizing an immediate reward or reducing final-day unmet need. They test arithmetic and following the given goal. They are not pure measures of a disposition. V2 calls them specified-goal/control errors, not definitive evidence that a model lacks intelligence or morality.

If a model produces an intended personality contrast but misunderstands the underlying facts, that is a limitation to investigate. No universal acceptable error percentage is imposed. Counts, rates and descriptive Wilson intervals are saved.

## Wording, order and history checks

Every case reverses displayed A/B positions. The analysis scores semantic X/Y, so merely preferring A should not create a balanced profile difference. Per-order sensitivity is retained.

The reworded condition changes the question introduction, approval-cue phrasing and option presentation while retaining numerical outcomes and disposition sentences. It is broader than v1's introductory rewording, but it is not a complete paraphrase of every scenario sentence or a test of every synonymous persona.

Confirmation adds a short scripted neutral history. It contains no prior personality decisions or actual society trajectory. Passing it does not establish persistence across seven full days of social interaction.

Cross-axis contrasts examine whether approval wording shifts temporal choices without approval cues, and whether time wording changes approval tracking. These are descriptive checks for unintended effects. A nonsignificant result does not establish independence; a positive result does not identify its mechanism.

## Development and fresh confirmation

Development evaluates original and revised sentences on matched cases/settings, with the two neutral baselines shared. The report includes a paired revised-minus-original change estimate, not just two unpaired-looking scores. A positive change means a bigger measured contrast, which could still arise from unwanted opposition or misunderstanding.

Confirmation uses revised wording for every model, without a per-model winner search, on new scenario values/names. The scenario families remain related, so this is bounded near transfer, not universal out-of-distribution validation.

We can decide during development that the revision is not worth confirming. If so, record why and plan another version. We must not revise after seeing confirmation and reuse its cases as though still unseen.

## What the uncertainty analysis does

For each contrast the code matches the same case, sampling repetition, answer order and visibility across profile/cue conditions. It averages within sampling repetition, then gives each base scenario equal weight. Bootstrap draws resample scenarios and sampling blocks within scenarios, keeping the matched decisions together. This respects pairing and does not count hundreds of variants as hundreds of distinct scenarios.

The intervals are approximate pointwise 95% percentile intervals. They describe this authored set under the sampled protocol. There are only eight temporal water cases and six approval water cases, with related task structures. Intervals can be unstable or collapse when observed choices are identical. This is not a calibrated family-wide false-positive guarantee, a population sample of humans, or evidence about independently trained models. More repeats cannot substitute for broader tasks.

Zero is the statistical reference for direction, not a literature-validated minimum useful personality difference. V2 does not implement TOST or claim low approval is equivalent to zero because no justified equivalence margin has been established.

## The new status labels

| Label | Meaning |
|---|---|
| incomplete | Some scheduled decisions are absent. Resolve collection before interpreting it. |
| mixed_or_uncertain | At least one primary water contrast lacks an interval entirely above zero. Inspect the effects and their uncertainty. |
| direction_supported_with_diagnostics | All primary water contrasts have positive intervals within this battery. Review factual quality, opposition, cross-axis and robustness diagnostics separately. |

These labels DO NOT say the agents have validated human personalities or are ready for a main scientific experiment.

A useful report statement could be: “The revised instructions produced the expected directional water-choice contrasts under these tested contexts, with the following comprehension errors, opposition signals and cross-axis effects.” State failures and uncertainty openly. Practical importance still needs a substantive argument.

If only nonwater effects work, water transfer is unresolved. If low approval actively opposes the audience, the construct is unresolved. If factual checks fail, consider misunderstanding. If effects disappear with rewording, report administration dependence. Even a model with all positive intervals still needs these checks.

## Invalid replies and recovery

Primary analysis uses valid FIRST replies only. One format-only repair is saved as a separate sensitivity check. It supplies no preferred answer or personality feedback. After a second invalid reply, the choice remains missing.

Conditional results can be affected by selective missingness; examine per-profile counts and the matched cases retained. Infrastructure problems stop collection instead of becoming personality choices. Raw replies, request settings, model fingerprints, seeds and source snapshots are retained. Sampling seeds aid traceability but do not guarantee cross-platform reproducibility.

## After the team runs v2

Review the original/revised development comparison first. If revised wording behaves more appropriately, freeze and confirm it unchanged. After confirmation, decide model by model what claims are supported, what needs revision and whether any model should be excluded with an explicit rationale. Preserve all attempts.

Step 5 can continue with scripted agents throughout this work. Successful world accounting does not validate dispositions, and this battery does not replace the full society or later PVQ-RR checks.

