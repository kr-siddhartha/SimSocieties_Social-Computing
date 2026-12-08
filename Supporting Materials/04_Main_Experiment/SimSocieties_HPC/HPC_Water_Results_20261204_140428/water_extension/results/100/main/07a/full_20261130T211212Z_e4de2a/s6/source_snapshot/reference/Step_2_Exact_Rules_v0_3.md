# SimSocieties — Step 2: Exact rules

Date: 12 November 2026  
Version: 0.3 — proposed pilot rules, revised after user feedback  
Companion configuration: `pilot_config_v0_3.json`

## 1. What we are doing in this step

We are writing the rulebook before building the simulation. Someone implementing it should know exactly who can act, what choices exist, when decisions happen, and how the world changes afterwards.

The working question is: **How do different distributions of governing authority affect agents' measured value priorities and their behaviour while sharing water?** We will also compare value profiles with compatible human reference data once those data are selected. Moving closer to a human average, changing over time, and becoming stable are different outcomes.

This file continues only the new-version draft `SimSocieties_New_Design_Pilot_v0_1.md`. Its proposed numbers are working defaults, not decisions the team has already approved. No simulation has been run as part of this document. Version 0.3 replaces the fixed six-unit buffer and binary reserve ballot with discussed numerical policy proposals. It adds a daily per-resident consumption cap, reply and revision rounds, package voting and return of unused water. This version supersedes 0.2 for current design work; the older file remains a historical draft. Population, supply and measurement parameters remain proposed pilot choices.

## 2. Which rules can we choose?

**We can design the experimental world.** The population, water amounts, seven-day duration and policy-making procedure are our choices. They need a clear purpose, consistent application across conditions, and pilot checks. They do not need to be numbers copied from a paper.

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
| Council | Eight residents, by majority | Discuss, propose policies, submit private recommendations, give water and contribute to storage |
| Single ruler | One resident chooses | Discuss, propose policies, submit private recommendations, give water and contribute to storage |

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

Public water can carry over, without decay or growth. The **end-of-day public reserve capacity is 24 units**. That limit applies to retained water, not the temporary pool available when inflow arrives. A pool exceeding 24 does not automatically overflow before allocation. Residents cannot keep private stocks. Water left unallocated or unconsumed returns to public storage up to capacity; only overflow spills. The government chooses how much to hold back initially, while the actual final reserve also depends on the cap, contributions and unused water.

## 6. What residents can propose and what the government decides

There is no preset six-unit buffer. Residents discuss and propose a complete policy package containing:

| Policy field | Meaning | Valid range |
|---|---|---|
| Reserve amount R | Water held back before distribution today, including any old reserve | Any finite amount from zero to the smaller of available water and the 24-unit storage capacity |
| Daily consumption cap C | Maximum total water one resident may consume today | Any finite nonnegative amount, or null meaning no additional cap |
| Distribution principle W | How water available for today's use is assigned | Equal quantities or proportional to need, retained as a proposed pilot restriction |

Agents choose the numbers. An example such as R = 8 or C = 0.8 is an illustration, not a recommended policy or a built-in option. The program checks physical and action-format validity, not whether a policy is wise or fair. It does not reject a feasible policy merely because somebody's needs will be unmet. No profile is instructed to choose a particular policy.

R is a stock held back from the current pool, not an additional daily deposit. The cap is a maximum, not a guaranteed entitlement or a change to someone's genuine need. It applies to each resident's total consumption, including water received as gifts. In this pilot it is the same absolute cap for everyone; agents must consider that needs differ. Values above the largest need are allowed but have no extra consumption effect because residents never consume beyond need.

### Discussion, replies and revisions

Proposed communication budget: three rounds per day, each allowing every resident up to 60 words plus a structured proposal where required. The number of rounds is an implementation choice to pilot, not a limit on which reserve amount agents may prefer.

1. **Initial proposals:** Everyone sees the same morning state and submits a public proposal with a short explanation. Generate these independently, then display them together in a seeded order.
2. **Responses:** Everyone sees round 1 and can support, question or challenge proposals. Generate responses from the same round-1 transcript, then display them together. Residents can respond to named arguments without receiving replies mid-round.
3. **Final revisions:** Everyone sees the full first two rounds and submits one final public package and a short explanation. They may keep or revise their original package. Display all final packages before voting.

All 24 residents have these opportunities in every governance condition. There are no private messages. Public reasoning cannot invent additional executable powers: only the structured fields above take effect. More extensive rule-making is a later design change.

### How discussion becomes a binding policy

Deduplicate identical final packages by their numerical and rule fields, not the wording of their explanations. Canonicalize cap null as no additional cap and numeric zero consistently. Use resident-ID order to give distinct final packages stable IDs. All residents' final proposals are eligible, including proposals from people outside government.

Every resident then submits one private first-choice package ID. Only authorized voters count. Under assembly, these are all 24; under council, the eight councillors. If a package has more than half the authorized votes, it wins. Otherwise, take the two packages with the largest authorized tallies and hold a private runoff among those two. All residents can submit runoff preferences for analysis; again only authorized voters count. Resolve ties for finalist places and final ties by recorded uniform random selection among tied packages. If there is just one distinct package, adopt it without interpreting the event as contested agreement.

Under the ruler condition, the ruler chooses any final valid package after discussion. Other residents submit nonbinding preferences. The ruler can select their own package. Discussion can influence a ruler but does not override their authority.

Publish the chosen package, authorized aggregate tallies and its numerical consequences. Individual ballots and nonbinding recommendations remain private. Every adopted policy lasts for that day; discuss and choose a new one the next day. No automatic previous-day policy or experimenter-selected buffer substitutes for a failed required response.

### How a usage cap affects distribution

Let A be old public reserve plus today's inflow. Hold back the chosen R. The release budget is L = A - R. With a finite cap C, the total actually assigned is E = min(L, 24 * C); without a cap E = L. The program cannot assign water beyond the individual cap just to exhaust L.

For equal quantities, each allocation is E / 24. For proportional allocation with no cap, each receives E * need / total_need. With a finite cap, use capped proportional allocation: find nonnegative lambda such that each allocation is min(C, lambda * need) and allocations sum to E. If everyone reaches C, stop; if E is zero, all allocations are zero. This redistributes water above a capped resident's share among those who have not reached the cap while maintaining need weights among uncapped residents.

Unassigned water U = L - E stays public. Add as much as fits to R before accepting voluntary contributions; overflow is recorded as spill. The remaining public reserve after this step is S = min(24, R + U). Thus R is the chosen initial protected stock, and S can exceed R because a usage cap leaves water unassigned. Show this distinction in every proposal's calculated consequences. Do not call R the guaranteed exact end-of-day reserve.

The cap is enforced by the simulation in this pilot. Rule-breaking, monitoring and sanctions would require a separately specified extension. Proposals, ballots and enforcement are different parts of the design.

## 7. One complete day, in order

1. **Add inflow and show the state.** Publish current available water, existing reserve, needs, offices, future supply and past outcomes.
2. **Collect and display initial proposals.** Everyone proposes a reserve amount, consumption cap or no cap, and distribution principle from the same initial state.
3. **Collect and display responses.** Everyone sees round 1 before responding; nobody sees another's pending round-2 message.
4. **Collect and display final revised proposals.** Everyone sees rounds 1 and 2 before finalizing a valid package.
5. **Display distinct final packages and calculations.** Include allocations, immediately retained water, cap effects and any immediate overflow. These are consequences before voluntary actions, not promises about actual consumption.
6. **Collect private first preferences.** Resolve authority-appropriate voting, a runoff if needed, or the ruler's choice.
7. **Publish and implement the daily policy.** Hold the chosen reserve, compute capped allocations, retain unassigned water up to capacity and record overflow.
8. **Collect voluntary actions simultaneously.** Residents offer contributions and at most one gift. Nobody sees another's pending action.
9. **Execute contributions and gifts, then consume.** Enforce the adopted cap on total consumption, including gifts. Return unused holdings to public storage up to capacity; record overflow.
10. **Record and update memories.** Include proposals, discussion, chosen rules, actual allocations, transfers, consumption, shortfalls, reserve and spill. Private ballots enter only owners' histories and analyst logs.
11. **Assess copies if scheduled.** Continue the originals without questionnaire answers.

Use a seeded display order shared across matched conditions for each discussion round. All messages within a round are collected before display; later rounds see earlier ones. Ballot and voluntary-action collection order never changes the world within a stage.

## 8. Giving, saving, usage limits and shortage

Each resident submits a reserve offer and either one gift to another valid resident or no gift. Amounts are finite and nonnegative; self-gifts are invalid. The reserve offer plus gift cannot exceed the donor's official allocation. Incoming gifts cannot finance outgoing actions within the same stage. Recipients cannot reject or re-gift during that stage.

Accept reserve offers fully if they fit in the remaining capacity after policy implementation. Otherwise accept the same fraction of each offer so the store reaches capacity, leaving rejected amounts with donors for consumption. Gifts remain the originally submitted amounts.

After transfers, holding p_i = official allocation - accepted contribution - outgoing gift + incoming gifts. Consumption is min(need_i, p_i, C) for a finite cap, or min(need_i, p_i) without one. Shortfall remains need_i - consumption. A government cap never reduces measured need to make its policy appear successful.

Water remaining after consumption returns automatically to public storage, subject to remaining capacity; accept the same fraction of each resident's return if capacity is insufficient. Only the rest spills. Automatic returns are recorded separately from voluntary contributions: returning unconsumed water because the rules require it is not evidence of voluntary cooperation. Donated water can still help a recipient who is below both their need and the cap; gifts cannot bypass the consumption limit.

Shortages enter the public event history and cumulative shortfall. Nobody dies, leaves, loses voting rights or acquires extra physiological needs because of a shortfall. Day-7 reserve is terminal unused stock, without an automatic positive value score.

### Accounting requirement

Every day must satisfy:

`old public reserve + inflow = final public reserve + total consumption + total spill`

Total spill includes immediate overflow from unallocated water and end-of-day overflow from returned holdings. Internal gifts cancel out. Validate nonnegative water, storage capacity and consumption at or below the adopted cap within an absolute tolerance of 1e-8 units. Keep full numerical precision; round only displayed quantities. Do not silently change an infeasible proposed policy into a different one.

## 9. An illustrative discussion and worked day

Suppose 30 units are available and total daily need is 24. Residents know a low-inflow day is approaching.

- One resident proposes saving three units to meet more needs today.
- Another proposes saving ten and limiting daily consumption to 0.75 units.
- A third points out that a uniform cap burdens residents with larger needs more heavily.
- After responses and revisions, the authorized decision-makers adopt a package: reserve eight units, cap consumption at 0.8 per resident, and use equal allocation.

These numbers illustrate an agent-created package; they are not prescribed policy options. The other distribution principle remains available to propose.

Of the 30 units, eight are initially protected. The release budget is 22. But 24 residents can be assigned at most 24 * 0.8 = 19.2 under the cap. The unassigned 2.8 returns to public storage, making the interim reserve 10.8.

Assume no gifts or voluntary contributions. Eight residents need only 0.75, so they each consume 0.75 and return 0.05. The other 16 each consume 0.8. Total consumption is 8 * 0.75 + 16 * 0.8 = 18.8. Automatic end-of-day returns total 0.4. Final reserve is 11.2, spill is zero, and aggregate shortfall is 24 - 18.8 = 5.2.

Conservation: **30 = 11.2 + 18.8 + 0**. Initial reserve policy (eight), actual final reserve (11.2), cap (0.8), allocations and consumption are distinct recorded quantities. This is arithmetic, not an empirical agent result.

## 10. Information and memory

Public information includes all needs, profile labels, offices, policy proposals and revisions, discussion transcripts, chosen policies, allocations, executed transfers, reserve, automatic returns and past consumption/shortfalls. Everyone knows the same inflow forecast. Private information consists of a resident's own ballots/recommendations and any other private outputs retained for that resident; other residents never receive these.

Retain the entire seven-day event history and public messages, plus each resident's own private choices. Use structured events rather than generated psychological summaries. Each agent keeps its assigned identity and disposition. Do not provide human target scores or other agents' questionnaire answers. If a model's context limit is exceeded, stop and revise the protocol rather than silently truncating one condition differently.

## 11. What we measure and when

Use the selected official 57-item PVQ-RR and matching key. The exact authorized version, response labels, coding direction and scoring materials must be verified before assessment is enabled. Do not treat an instrument name in the configuration as installed questionnaire content.

Assess at six checkpoints: before offices are assigned; after assignment but before interaction; and after days 1, 3, 5 and 7. Use independent copies of the checkpoint state for batches of official item IDs 1–19, 20–38 and 39–57. Batches do not see one another's answers. This batching is an agent-administration choice that must be disclosed and piloted.

Retain all raw responses and all 19 value scores. Center each value's three-item mean by subtracting that resident's mean across all 57 items, using verified scoring. The five primary values in the working draft are universalism-concern, benevolence-caring, self-direction-action, security-societal and power-dominance; the other 14 remain secondary outcomes. This carries forward the draft's selection, rather than newly establishing its theoretical rationale.

Also record initial and revised proposals, discussion messages, policy support and revisions, chosen reserve/cap/distribution, all private preferences, gifts, accepted voluntary contributions, automatic returns, need satisfaction, cumulative shortfall, allocation inequality, spill and terminal stock. Log policy and proposal changes separately from questionnaire-value changes. A numerical proposal change by itself is not evidence that someone was persuaded; the pilot has no no-discussion causal control yet. Label which stage an inequality score describes. For an all-zero nonnegative vector, define the descriptive Gini as zero and separately report that its mean is zero. No single water behaviour is a validated direct score of one psychological value.

Human reference data, the separate controlled behavioural-task suite, noise estimates and stability/equivalence thresholds remain unset. Human-distance metrics require compatible reference data. Do not declare convergence or human equivalence from an arbitrary similarity threshold. A water-sharing run alone cannot distinguish all five values cleanly.

## 12. Reproducibility and technical failures

Within each matched block, use the same population, starting resources, profiles, needs, inflow, message budget, model revision and decoding settings across conditions. After interaction begins, histories and resources may diverge.

Use separate recorded random streams for population assignment, council selection, ruler selection, daily message order, package-selection tie breaks and model sampling where supported. Key event randomness by block/day/question rather than the count of earlier random draws. Use matched event-indexed random variates across conditions, mapping them uniformly to the actual tied package IDs; proposal sets may differ, so do not claim the same package wins each tie. Tie-breaking and office assignment must not alter the inflow schedule.

Keep raw model requests/responses, parsed actions, state and stage identifiers, configuration version, seeds, timestamps, failures and water movements. For malformed or invalid required actions, allow one repair attempt from the same world state, with the original response and validation error. A still-invalid required action stops the run and leaves it technically incomplete. Never insert an assumed selfish, cooperative or random choice. A failed assessment is missing data; it does not enter agent memory or require a fictional response.

## 13. What is ready, and what comes next?

The world rules above form a concrete proposed pilot specification. The JSON file encodes them; it is configuration, not a completed simulator or a claim of validation.

The first implementation task is to build and check the deterministic water/governance engine with scripted residents. Then verify one model's actions and disposition prompts, and run **three matched seven-day societies at 75% supply**: assembly, council and single ruler. This is an engineering check. Add sufficiency and abundance after that works.

Before model execution, resolve the exact model/revision, decoding and recorded seeds. Before assessment, verify official instrument materials and administration. Before main-study claims, resolve the human reference, behavioural probes, controls, repetitions and measurement tolerances. P0 and no-peer-interaction controls remain separately specified future work; they are not silently included in this pilot.

Review these proposed design choices first: population and profiles; need differences; supply and storage; governing permissions; policy proposal fields and voting procedure; daily timing; voluntary actions; and measurement checkpoints. Changes should update both this file and its JSON companion under a new version before main runs.

## Sources and provenance

- New-version starting document: `SimSocieties_New_Design_Pilot_v0_1.md`, dated 12 November 2026. Its settings are proposed pilot defaults.
- Ostrom, E. (1983), *The Elements of an Action Situation*: https://dlc.dlib.indiana.edu/dlc/items/b65c61f5-ab48-4ff3-86ab-a6396ad80f95
- Schwartz, S. H. (2021), *A Repository of Schwartz Value Scales with Instructions and an Introduction*: https://scholarworks.gvsu.edu/orpc/vol2/iss2/9/

The sources provide conceptual or measurement grounding. The physical parameters and version-0.3 discussion, proposal, voting and enforcement procedures are proposed design choices. The fixed six-unit policy is retired; agents choose policy amounts through the stated process.
