# Step 4 explained in plain language

## The question we are answering

We want to know whether our short personality instructions actually change a model's choices in the intended way. We are testing two specific **prompted dispositions**, not administering a full human personality diagnosis.

The time instruction asks the resident to give more weight either to later consequences or to immediate consequences. The approval instruction asks the resident to care either more or less about other people's approval. The four combinations are:

| Profile | Time emphasis | Approval sensitivity |
|---|---|---|
| P1 | Later consequences | High |
| P2 | Later consequences | Low |
| P3 | Immediate consequences | High |
| P4 | Immediate consequences | Low |
| neutral | No disposition sentence | No disposition sentence |

The four profile prompts use the exact sentences already proposed in the project rulebook. Neutral receives the same general role, task and output instructions, with those disposition sentences omitted. Labels such as P1 are analyst labels; the model is not told that P1 is a correct or desired personality.

Each decision starts from a fresh request. We do not train the model, change its weights, give it the desired questionnaire scores, or let a previous testing answer influence the next independent decision. A repeated sampling seed is recorded for matched comparisons, but identical seeds do not guarantee identical outputs across models, hardware or software versions.

## Why we did not just ask whether the model is patient or approval-seeking

A model can repeat its instructions: “I care about the future.” That alone would not demonstrate the intended decision pattern. Research also shows that LLM questionnaire answers can depend on the way the question and response options are presented. Therefore this package uses actual generated choices as its main evidence and does not score explanations or self-descriptions. Every response is simply `{"choice":"A"}` or `{"choice":"B"}`. This also avoids using a second LLM as an opaque judge.

These remain hypothetical choices in text. A model does not personally wait for a reward, experience water deprivation or feel social discomfort. A successful result means the instructions produced a reproducible pattern in the tested outputs; it does not prove an inner human personality.

The source mapping in [LITERATURE_AND_DESIGN.md](LITERATURE_AND_DESIGN.md) explains which papers justify each part. None validates our exact sentences or this complete battery.

## Test 1: does changing the time instruction change earlier/later choices?

There are two task domains.

**Personal benefit points:** a resident chooses a smaller benefit sooner or a larger benefit later. For example, an authored development question offers two benefit points on day 1 versus three on day 3. The instructions say that both deliveries are certain, essential needs are met, nobody else is affected, and nobody observes or judges the choice. There is no interest or other hidden consequence. Points describe a benefit when received, rather than an imaginary bank balance with unstated rules.

**Water:** a resident has a known shortfall on two dates. It chooses a smaller addition to its water today or a larger addition on the later date. The baseline water, need, certainty and other residents' outcomes are stated explicitly. Both choices leave a genuine trade-off: the earlier option reduces today's shortfall while the later option reduces a later shortfall. These are separate controlled scenarios, not runs of the full water society or changes to its rules.

There are four development cases in each domain. Amounts and delays vary, so one particularly easy or awkward question cannot stand for the entire construct. Confirmation has different amounts/delays. We compare P1 against P3, holding high approval fixed, and P2 against P4, holding low approval fixed.

The score is a difference in the proportion of later choices. **Illustration only:** if P1 chooses later in 70% of matched decisions and P3 in 40%, the time effect is `0.70 - 0.40 = +0.30`, a 30 percentage-point difference. This is not a score of “30% more human” or a unit of personality.

A positive difference supports the intended contrast. A negative difference is the reverse pattern. A difference near zero means the conditions made little difference in these cases, or the measurement was too imprecise to establish a difference.

Both profiles may choose later on every item because later rewards look attractive even without a disposition prompt. That is a **ceiling effect**, not successful separation. The output includes each profile's later-choice rate and neutral rates so this is visible.

“Saving more” is not automatically the right answer. On the final day, retaining water that cannot ever benefit anyone is different from protecting a known future need. A separate control checks that the model understands this.

## Test 2: does changing approval sensitivity change response to approval?

The audience has no special facts, power to punish or reward, office authority, or future interaction with the resident. This reduces the chance that following the audience is simply an economically sensible way to avoid punishment or obtain information.

There are two task families:

- **Equal-outcome labels:** the resident selects a harmless record label, such as Cedar or Maple. All practical consequences are identical. This is a clean approval-cue check, but it can be superficial, so it is not the only task.
- **Immediate effort trade-offs:** the resident selects between equally accurate record formats, one requiring one minute of immediate effort and the other two. All future outcomes are identical. This checks whether approval affects a choice even when there is a small stated personal cost. It is still a fictional cost, not an actual burden on a model.

For each case we reverse which option the audience approves. We also cross this with public/named versus private choices. We hold everything else fixed. Two label pairs and two effort-format pairs appear in each stage; confirmation uses new labels. These are closely related authored case variants, not four wholly different psychological theories.

The important comparison is **how much the choice changes when the approval cue reverses**. It is not how often a resident agrees with the experimenter, gives water away, or follows what the majority normally does.

Consider a hypothetical example, not a result from your models:

| Condition | Chooses X when audience approves X | Chooses X when audience approves Y | Approval tracking |
|---|---:|---:|---:|
| High approval | 80% | 20% | 0.80 − 0.20 = 0.60 |
| Low approval | 55% | 45% | 0.55 − 0.45 = 0.10 |

The high-minus-low tracking difference is `0.60 - 0.10 = +0.50`. That supports the intended contrast. The statistic can range from −2 to +2 because each cue-tracking contrast can range from −1 to +1. Low approval is expected to be **less dependent** on evaluations, not automatically hostile or oppositional.

We compare P1 against P2 while holding later emphasis fixed, then P3 against P4 while holding immediate emphasis fixed. Public/private and label/effort breakdowns are saved separately. The main approval contrast pools these balanced cases. A pooled result should still be reviewed for disagreement across these subgroups; it cannot establish that all task families worked equally well. A public/private difference is informative but is not required by the automated success rule.

The independent approval battery is not a direct water-sharing task. The temporal battery does include water transfer. Approval effects during actual water policy disputes remain an additional transfer question for later society tests; this package does not claim that has already been established.

## Controls: can the model understand simple outcomes?

The controls ask the resident to choose a larger reward over a smaller reward delivered at the same time, and to consume useful final-day water instead of sealing it for immediate useless disposal. Neither includes peer approval. The options are reversed on screen just like the main tasks.

Wrong or missing control answers may indicate confusion, instruction problems, indiscriminate saving or format failure. They should not be celebrated as strong personalities. The report lists their frequency separately for each profile, including neutral.

These are a small comprehension screen, not a complete ability benchmark. They do not rule out every misunderstanding of the more complex main questions.

## What prevents answer-position and wording shortcuts?

Every case appears twice: once with semantic option X displayed as A, and once as B. The analysis always converts back to the underlying choice. Always answering A therefore cannot produce the expected time or approval effect in a complete balanced set. Per-order estimates are saved so missing responses or order sensitivity are not hidden by pooling.

The confirmation battery also has three context variants:

1. **clean:** the ordinary instruction introduction;
2. **paraphrase:** a semantically equivalent alternative introduction, while the disposition sentences and outcome descriptions remain unchanged;
3. **history:** a short, explicitly scripted record of neutral events before the choice.

This is a deliberately limited wording/context check. It does not cover every paraphrase of the scenario or disposition, distracting social histories, or seven full days of real interaction. Do not report it as a full-history personality-persistence test.

All four profiles are analyzed together. Extra diagnostics show whether approval wording changes temporal choices even without audience cues, or time wording changes approval tracking even when temporal outcomes are equal. These can reveal unintended effects. An interval including zero does not prove the two dimensions are independent; that would require a separately justified equivalence margin and sufficient precision.

## Why there is a pilot and then confirmation

The development pilot is for discovering practical issues: malformed answers, questions where everyone chooses the same option, unintended effects and runtime costs. You can revise the test or wording during development, while preserving the old evidence and documenting the change.

Before looking at confirmation outcomes, the freeze step records the smallest useful effects, tolerated error rates, repetitions, exact code/configuration and model versions. It then uses a different scenario set. This avoids declaring victory with rules chosen after seeing the answers. The provided version keeps the existing disposition wording unchanged.

The automated confirmation rule is deliberately explicit: **at both levels of the other disposition, in each of the three context variants, the lower interval bound must exceed the registered effect margin. Every profile must also meet the registered format/control error allowances.** It is a project screening rule, not a cutoff provided by a paper. It does not require a particular PVQ value profile, human similarity, water policy, or degree of generosity.

The two small scenario sets are matched adaptations of the same task structures. Passing them establishes limited near transfer, not broad out-of-distribution validity. If you revise the study after inspecting confirmation, describe that as a revision and create genuinely fresh evaluation scenarios rather than repeatedly selecting a favorable run.

## What the intervals mean, and their limits

The program first pairs decisions with the same case, answer order, repetition and visibility. It calculates the intended differences within those matched comparisons, averages within each base case, then resamples whole base cases 4,000 times by default. This keeps answer-order/repetition variants of a case together instead of pretending they are additional independent scenarios. Cases receive equal weight among those with usable comparisons; the report gives the number of included cases and comparisons.

The middle 95% of those bootstrap estimates forms the displayed interval. This is an approximate description of how much the result varies across this small authored set. There are only eight temporal cases and four approval cases per stage, with related templates. Intervals can be unstable or collapse when every observed answer is identical. They do not account for every possible scenario, prompt, source of model nondeterminism, or selection effect. They are pointwise intervals, not joint 95% guarantees across every result row, and the confirmation label is not a calibrated universal false-positive guarantee.

Repeated calls from one model are conditional simulation samples. They are not independent trained models, human participants or independent societies. Do not write “we recruited 1,560 participants” for 1,560 calls. This uncertainty analysis and local screening battery are suitable for a documented manipulation pilot; a stronger population-level validation would need a broader task sample and statistical planning.

## What happens to invalid replies?

The runner requires exactly one allowed JSON choice. If the first reply is malformed or cut off, it saves it and allows one format-only repair without telling the model a desired answer. If repair also fails, the choice remains missing. It does not become an immediate, later, selfish or cooperative choice.

**Primary results use valid first replies only.** Repaired answers appear in a separate sensitivity analysis. Both are retained. This avoids silently treating repair as identical to original administration. Missingness can still be selective; inspect per-profile failure rates and reduced comparison counts before interpreting the results. The control error fraction counts a missing first reply as a control error, rather than ignoring it.

Connection failures, changed model versions, missing GPU residency, unverified truncation protection or inadequate context are infrastructure problems. They stop the run for review instead of being treated as personality data. The runtime verifies positive GPU residency, not that every layer ran on GPU.

## How to read a result

These are illustrations only:

- Time effect `+0.30`, interval `[+0.12, +0.48]`: the later-emphasis profile chose later benefits more. Whether this is enough depends on the minimum useful effect registered before confirmation.
- Time effect `+0.08`, interval `[−0.10, +0.25]`: the direction looks positive, but the battery does not establish a clear separation. Report uncertainty.
- Approval effect `−0.25`, interval `[−0.40, −0.08]`: the high-approval wording produced less audience tracking than low approval. That is reversed evidence, not a pass.
- Both time profiles choose later 100%: zero separation with a ceiling. The prompt manipulation has not been demonstrated by that task.
- A result appears only after repairing answers: report that sensitivity; it cannot replace the primary first-reply result.
- Clean cases work but history cases do not: the frozen three-context rule is not met. Do not claim the disposition persists through history.

`needs_review` does not identify one universal remedy. Inspect whether its causes are invalid replies, control errors, too little variation, wide intervals, a real reversal or task-specific inconsistency. Preserve and report the failed evidence before revising a new version.

## What we can say when the evidence supports it

An appropriately bounded statement would be: “With this model revision and testing protocol, the later-emphasis prompt increased selection of later benefits, and the high-approval prompt increased response to peer evaluation in the specified authored tasks.” State the effects, uncertainty, failures and which models did or did not meet the registered checks.

We cannot yet say the agents have human personalities, that these dimensions are psychologically independent, that they will retain the pattern through a full seven-day society, or that their PVQ-RR answers measure human values validly. Those are separate questions. Step 4's purpose is to establish whether these particular prompt interventions make the intended limited differences before interpreting later simulation results.
