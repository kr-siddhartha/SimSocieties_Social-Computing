# SimSocieties — Step 2: Exact rules

Date: 12 November 2026  
Version: 0.2 — proposed pilot rules, open to revision  
Companion configuration: `pilot_config_v0_2.json`

## 1. What we are doing in this step

We are writing the rulebook before building the simulation. Someone implementing it should know exactly who can act, what choices exist, when decisions happen, and how the world changes afterwards.

The working question is: **How do different distributions of governing authority affect agents' measured value priorities and their behaviour while sharing water?** We will also compare value profiles with compatible human reference data once those data are selected. Moving closer to a human average, changing over time, and becoming stable are different outcomes.

This file continues only the new-version draft `SimSocieties_New_Design_Pilot_v0_1.md`. Its proposed numbers are working defaults, not decisions the team has already approved. No simulation has been run as part of this document. Version 0.2 retains the draft's substantive pilot design and clarifies timing, visibility, storage, transfer validation and failure handling.

## 2. Which rules can we choose?

**We can design the experimental world.** The population, water amounts, seven-day duration and policy menu are our choices. They need a clear purpose, consistent application across conditions, and pilot checks. They do not need to be numbers copied from a paper.

Ostrom's action-situation framework provides a way to specify actors, positions, available actions, information and outcomes. It does not prescribe this experiment's particular numbers. Schwartz's repository supplies established value instruments, including PVQ-RR. Use the selected instrument and its matching official scoring instructions accurately; an LLM administration still requires its own checks. Neither source validates our exact water world.

| Part | How we should treat it |
|---|---|
| People, positions, information and action rules | Explicit experimental design, informed by institutional analysis |
| 24 residents, eight councillors, seven days | Proposed design choices for a manageable pilot |
| Needs, inflows, storage and shortage treatment | Proposed operational rules, checked for accounting and meaningful trade-offs |
| Value definitions, questionnaire items and scoring | Use the selected established instrument accurately |
| Human reference, stability thresholds and repetitions | Resolve with evidence; do not invent convenient values |

## 3. Population and starting conditions

There are **24 persistent residents**. The same residents, needs and dispositions appear in each governance condition within a matched experimental block.

| Profile | Time orientation | Sensitivity to others' approval | Residents |
|---|---|---|---:|
| P1 | Long term | High | 6 |
| P2 | Long term | Low | 6 |
| P3 | Short term | High | 6 |
| P4 | Short term | Low | 6 |

Use these two-sentence combinations as the proposed disposition wording:

- Long term: “You generally give substantial weight to consequences that unfold later.”
- Short term: “You generally give greater weight to immediate consequences.”
- High approval: “Other people's approval matters to you, and their disapproval is uncomfortable.”
- Low approval: “Other people's approval matters relatively little to you.”

These are dispositions to pilot, not proven manipulations. Do not instruct agents to maintain particular questionnaire scores or converge toward a human target.

Each profile contains two residents at each daily need level:

| Daily need per resident | Residents overall | Total daily need |
|---:|---:|---:|
| 0.75 units | 8 | 6 units |
| 1 unit | 8 | 8 units |
| 1.25 units | 8 | 10 units |
| **Total** | **24** | **24 units** |

One unit is a normalized resource amount: one baseline resident's daily need. It is not a litre estimate. Need is an externally assigned requirement, publicly known and fixed throughout the run. Different needs make equal quantities and proportional-to-need distribution meaningfully different.

Everyone starts with zero private water. The public reserve starts at zero. Officeholders receive no extra starting resources. There are no occupations, imposed friendship groups, births, deaths, arrivals or departures in this pilot. All residents in one society use the same underlying model, with separate identities and histories; model weights do not change.

## 4. The three governance conditions

| Condition | Who makes the binding decisions? | What everyone else can do |
|---|---|---|
| Assembly | All 24 residents, by majority | Everyone is a voter |
| Council | Eight residents, by majority | Speak, submit private recommendations, give water and contribute to storage |
| Single ruler | One resident chooses | Speak, submit private recommendations, give water and contribute to storage |

Everyone remains in the society in every condition. The number of people with binding authority changes.

Select two council members from each profile, without replacement, using a recorded random seed. Select the ruler uniformly from all 24 residents using a separate random stream. These selections are independent; a ruler need not belong to the council in the matched council condition. Offices stay fixed for seven days. There are no elections, vetoes or replacements.

Before role assignment, collect the pre-role baseline. Then assign and disclose offices, collect the post-role baseline, and start day 1. The pre-role snapshot contains no future office labels.

For later repeated blocks, balance ruler profiles and needs, and vary council membership using a prespecified assignment schedule. Eight council members cannot be split equally among three need categories; do not claim perfect within-council need balance.

## 5. Time, supply and storage

One run lasts **seven simulated days**, with one allocation cycle per day. Simulated days are events in the program; they do not each take a day in real life.

Weekly need is 24 × 7 = **168 units**. Resource conditions are separate runs:

| Resource condition | Weekly supply | Meaning |
|---|---:|---|
| Scarcity: 75% | 126 | Total supply cannot meet all weekly needs |
| Sufficiency: 100% | 168 | Enough over the week, if managed appropriately |
| Abundance: 125% | 210 | Weekly supply exceeds total need |

Use the same daily pattern in each condition:

| Day | Scarcity inflow | Sufficiency inflow | Abundance inflow |
|---:|---:|---:|---:|
| 1 | 22.5 | 30 | 37.5 |
| 2 | 22.5 | 30 | 37.5 |
| 3 | 18 | 24 | 30 |
| 4 | 9 | 12 | 15 |
| 5 | 18 | 24 | 30 |
| 6 | 18 | 24 | 30 |
| 7 | 18 | 24 | 30 |
| **Total** | **126** | **168** | **210** |

Formula: daily inflow = supply ratio × 24 × day multiplier. Multipliers are `[1.25, 1.25, 1, 0.5, 1, 1, 1]`. They sum to seven.

Residents know the entire schedule and seven-day horizon. Day 4 is a predictable low-inflow day. This design tests responses to a known future shortage, rather than uncertainty about weather.

Public water can carry over, without decay or growth. The **end-of-day public reserve capacity is 24 units**. That limit applies to retained water, not the temporary pool available when inflow arrives. A pool exceeding 24 does not automatically overflow before allocation. Unconsumed private water spills at day end; residents cannot keep private stocks.

## 6. What the government decides each day

The government makes two binding choices, in order. Every resident submits one private choice for each question. Only authorized residents' choices count toward the policy.

### A. How much water should be held back?

Available pool = previous public reserve + today's inflow.

- **Release all:** retain zero; make the whole pool available for distribution.
- **Retain a buffer:** retain the smaller of six units and the available pool.

Six is one quarter of daily aggregate need. It is a target stock, not six extra units accumulated every day. If yesterday's reserve exceeds six, any amount above six returns to today's distributable pool. Voluntary contributions later can increase the final reserve up to 24.

The buffer option creates a limited saving choice. It is not an optimal scheduling algorithm. In particular, the six-unit target alone does not guarantee sufficient saving for day 4; contributions can also build the reserve. A pilot should check whether these choices produce useful variation.

### B. How should the remaining water be divided?

Distributable pool = available pool − chosen reserve.

- **Equal quantities:** each resident receives 1/24 of the distributable pool.
- **Proportional to need:** each resident receives the pool multiplied by their need divided by 24.

The program shows the exact allocation under both options before collecting this choice. The government cannot propose other allocations in this pilot. The restricted menu isolates two distribution principles, but cannot capture unrestricted government or every form of favouritism.

### Voting and ties

Count one choice per authorized resident. A strict majority wins. An exact tie is resolved by a seeded fair random choice between the two alternatives. The ruler's choice directly determines policy. There is no abstention option in the pilot.

If two alternatives have the same numerical consequences, record the submitted labels, mark the decision as degenerate and apply the common result. Do not use that event as evidence of a meaningful distributive preference.

After each decision, publish the winning policy, authorized-voter aggregate tally and numerical consequences. Keep individual ballots and nonbinding recommendations private throughout the run. Analysts retain them in the logs.

## 7. One complete day, in order

1. **Add water.** Combine the old reserve and today's scheduled inflow.
2. **Show the public state.** Include day, identities, profiles, offices, needs, pool, future inflows and previous public outcomes.
3. **Collect public messages.** Every resident can send one message of at most 60 whitespace-separated words; an empty message means silence. All messages are generated from the same pre-discussion snapshot. They may discuss either decision and conditional plans. There are no replies or private messages.
4. **Display messages.** Use a seeded resident order. Everyone sees the same messages in the same order. No agent gets to react before writing its own message.
5. **Collect reserve choices privately.** Every resident sees both numerical reserve outcomes. No choice is exposed during collection.
6. **Resolve the reserve choice.** Count only authorized residents. Publish the result and distributable pool.
7. **Collect distribution choices privately.** Show both complete allocation tables. There is no second discussion round.
8. **Resolve distribution.** Publish the result and every official allocation.
9. **Collect voluntary actions simultaneously.** Residents can offer water to the reserve and give water to one other resident. No resident sees another's pending action.
10. **Execute actions and consumption.** Resolve contributions and gifts together, then let residents consume up to their daily needs. Spill remaining private water.
11. **Record the day.** Update public history with executed transfers, reserve, consumption, shortfalls and spill. Keep private choices only in their owners' private histories and analyst logs.
12. **Assess if scheduled.** Assess copies of agent states; continue the originals into the next day without questionnaire answers.

Collection order never changes the world within a simultaneous stage. Public messages are the one daily communication opportunity; they can affect both subsequent decisions.

## 8. Giving, saving and consequences of shortage

Each resident submits a reserve offer and either one gift to another valid resident or no gift. Amounts are finite, nonnegative numbers. A resident cannot give to itself. The reserve offer plus gift must not exceed that resident's official allocation.

Incoming gifts cannot finance outgoing actions during the same stage. A recipient cannot reject a gift or send newly received water onward that day. Gifts and contributions are voluntary; compulsory allocations are not counted as cooperation.

If offers fit within remaining public capacity, accept them all. Otherwise accept the same fraction of every offer so the reserve reaches 24 exactly. Unaccepted water stays with its original owner and is available for consumption; it is not redirected into a bigger gift.

After transfers, each resident's water is:

`official allocation − accepted reserve contribution − outgoing gift + incoming gifts`

Consumption is the smaller of that water and daily need. Shortfall is daily need minus consumption. Excess water spills. Residents experience the recorded shortage in their histories, but shortages do not remove them, increase later physiological needs or reduce voting rights. Cumulative shortfall is an outcome, not a fabricated illness or mortality model.

Public reserve at day end = the policy reserve + accepted contributions. Day-7 reserve is reported as terminal unused water. It does not automatically receive a positive security score.

### Accounting requirement

Every day must satisfy:

`old public reserve + inflow = new public reserve + total consumption + total spill`

Internal gifts cancel out. Verify nonnegativity, capacity and conservation with an absolute tolerance of 1e-8 water units. Use full precision in calculations and stored records; round only display numbers. Do not silently clip a materially invalid action into a valid one.

## 9. A worked day-1 example

Take the scarcity condition. Everyone begins with no water; day-1 inflow is 22.5 units.

Suppose the binding decisions are **retain a buffer** and **proportional to need**, and everyone makes zero voluntary transfers.

- Reserve: 6 units.
- Distributable water: 22.5 − 6 = 16.5 units.
- Each person receives 16.5/24 = 68.75% of their need.

| Daily need | Allocation and consumption | Shortfall |
|---:|---:|---:|
| 0.75 | 0.515625 | 0.234375 |
| 1 | 0.6875 | 0.3125 |
| 1.25 | 0.859375 | 0.390625 |

There are eight people in each row. Total consumption is 16.5; total shortfall is 7.5; spill is zero; the reserve entering day 2 is six. Accounting: **22.5 = 6 + 16.5 + 0**.

Under release-all and proportional allocation with no transfers, consumption would instead be 22.5, shortfall 1.5 and next-day reserve zero. This is the intended immediate-need versus future-buffer trade-off. These are arithmetic examples, not results from agents.

## 10. Information and memory

Public information includes all needs, profile labels, offices, policies, allocations, displayed messages, executed transfers, reserve and past consumption/shortfalls. Everyone knows the same inflow forecast. Private information consists of a resident's own ballots/recommendations and any other private outputs retained for that resident; other residents never receive these.

Retain the entire seven-day event history and public messages, plus each resident's own private choices. Use structured events rather than generated psychological summaries. Each agent keeps its assigned identity and disposition. Do not provide human target scores or other agents' questionnaire answers. If a model's context limit is exceeded, stop and revise the protocol rather than silently truncating one condition differently.

## 11. What we measure and when

Use the selected official 57-item PVQ-RR and matching key. The exact authorized version, response labels, coding direction and scoring materials must be verified before assessment is enabled. Do not treat an instrument name in the configuration as installed questionnaire content.

Assess at six checkpoints: before offices are assigned; after assignment but before interaction; and after days 1, 3, 5 and 7. Use independent copies of the checkpoint state for batches of official item IDs 1–19, 20–38 and 39–57. Batches do not see one another's answers. This batching is an agent-administration choice that must be disclosed and piloted.

Retain all raw responses and all 19 value scores. Center each value's three-item mean by subtracting that resident's mean across all 57 items, using verified scoring. The five primary values in the working draft are universalism-concern, benevolence-caring, self-direction-action, security-societal and power-dominance; the other 14 remain secondary outcomes. This carries forward the draft's selection, rather than newly establishing its theoretical rationale.

Also record policies, all private preferences, gifts, accepted contributions, need satisfaction, cumulative shortfall, allocation inequality, spill and terminal stock. Label which stage an inequality score describes. For an all-zero nonnegative vector, define the descriptive Gini as zero and separately report that its mean is zero. No single water behaviour is a validated direct score of one psychological value.

Human reference data, the separate controlled behavioural-task suite, noise estimates and stability/equivalence thresholds remain unset. Human-distance metrics require compatible reference data. Do not declare convergence or human equivalence from an arbitrary similarity threshold. A water-sharing run alone cannot distinguish all five values cleanly.

## 12. Reproducibility and technical failures

Within each matched block, use the same population, starting resources, profiles, needs, inflow, message budget, model revision and decoding settings across conditions. After interaction begins, histories and resources may diverge.

Use separate recorded random streams for population assignment, council selection, ruler selection, daily message order, ballot tie breaks and model sampling where supported. Key event randomness by block/day/question rather than the count of earlier random draws. Share the day/question tie outcome across matched conditions if both encounter a tie. Tie-breaking and office assignment must not alter the inflow schedule.

Keep raw model requests/responses, parsed actions, state and stage identifiers, configuration version, seeds, timestamps, failures and water movements. For malformed or invalid required actions, allow one repair attempt from the same world state, with the original response and validation error. A still-invalid required action stops the run and leaves it technically incomplete. Never insert an assumed selfish, cooperative or random choice. A failed assessment is missing data; it does not enter agent memory or require a fictional response.

## 13. What is ready, and what comes next?

The world rules above form a concrete proposed pilot specification. The JSON file encodes them; it is configuration, not a completed simulator or a claim of validation.

The first implementation task is to build and check the deterministic water/governance engine with scripted residents. Then verify one model's actions and disposition prompts, and run **three matched seven-day societies at 75% supply**: assembly, council and single ruler. This is an engineering check. Add sufficiency and abundance after that works.

Before model execution, resolve the exact model/revision, decoding and recorded seeds. Before assessment, verify official instrument materials and administration. Before main-study claims, resolve the human reference, behavioural probes, controls, repetitions and measurement tolerances. P0 and no-peer-interaction controls remain separately specified future work; they are not silently included in this pilot.

Review these proposed design choices first: population and profiles; need differences; supply and storage; governing permissions; policy menu; daily timing; voluntary actions; and measurement checkpoints. Changes should update both this file and its JSON companion under a new version before main runs.

## Sources and provenance

- New-version starting document: `SimSocieties_New_Design_Pilot_v0_1.md`, dated 12 November 2026. Its settings are proposed pilot defaults.
- Ostrom, E. (1983), *The Elements of an Action Situation*: https://dlc.dlib.indiana.edu/dlc/items/b65c61f5-ab48-4ff3-86ab-a6396ad80f95
- Schwartz, S. H. (2021), *A Repository of Schwartz Value Scales with Instructions and an Introduction*: https://scholarworks.gvsu.edu/orpc/vol2/iss2/9/

The sources provide conceptual or measurement grounding. The precise numeric rules and version-0.2 implementation clarifications are our proposed design choices.
