# Rule review before implementation

Reviewed 13 November 2026: Workplan.png, Step_2_Exact_Rules_v0_3.md and
pilot_config_v0_3.json. These are shared references; this kit never edits them.
Byte-for-byte preparation snapshots are in reference/. Runtime checks compare the
parent project's originals with these snapshots and stop on any change.

No contradictory numeric or executable physical rules were found between the
v0.3 rulebook and JSON. The worked day is consistent: pool 30, R=8, C=0.8,
equal allocation gives consumption 18.8, final reserve 11.2, shortfall 5.2.

The following boundary cases need explicit interpretation. These decisions are
implementation details for this engineering kit, not edits to the experiment.

| Issue | Resolution and reference |
|---|---|
| Section 13's historical implementation order mentions the engine before the disposition pilot; the workplan numbers the disposition pilot as 4 and engine as 5. | Follow Workplan.png: this is step 5. Step 4 can proceed independently. Do not claim its prompts are validated. |
| One candidate is adopted without a contest, but everyone must submit private choices. | Still collect all 24 first preferences, then adopt the sole candidate without a runoff. Label the result `single_candidate`, not contested agreement. |
| The ruler can choose any candidate, possibly different from their own first preference. | Collect all first preferences, then request the ruler's separate selection. Label first-choice aggregates and the binding ruler selection separately. No runoff in this condition. |
| A tie for finalist places can include two or more packages. | Select first and second places sequentially from the highest remaining tallies, using a separate keyed uniform draw for each tied slot. Log tied IDs, random variate and winner; never sample from untied lower candidates. |
| Exact package ID format and population ID assignment are not specified. | Use R01-R24, seeded shuffle of the balanced (profile, need) roster; assign PK01... in first-seen sorted resident-ID order. Deduplicate numeric policy fields (1 equals 1.0; signed zero equals zero); null cap remains different from zero. |
| JSON leaves the block seed null. | Require/record an integer CLI seed; launchers explicitly use 20261113. This is a reproducibility setting, not an experimental outcome. Main-study balancing schedules remain unset and are not invented. |
| Baselines and assessments are named but questionnaire materials are unset. | Save role-free pre-role and disclosed post-role state copies plus day 1/3/5/7 copies. Do not administer or score questionnaires. Full structured public history and owner-only private choices are retained as engine records; no LLM or psychological memory implementation is included. |
| Constraint tolerance could mask infeasible actions. | Reject negative, non-finite, over-budget or out-of-bounds input exactly; apply 1e-8 only to numerical accounting checks. Do not clip invalid proposals or invent actions. One explicit scripted repair is permitted from the same state. |
| Public prose could repeat a private ballot. | Engine views and public logs never insert private ballots. Arbitrary message prose is not a confidentiality proof; synthetic scripts contain no private ballot disclosures. Future LLM integration needs its own disclosure checks. |

Other important distinctions preserved: R is a protected stock, not a daily
deposit or guaranteed final reserve; gifts cannot finance outgoing gifts within
the same stage or bypass a consumption cap; automatic returns are separate from
voluntary contributions; capacity does not limit the temporary morning pool;
shortfalls never change need, population or rights; terminal stock has no value
score. All final packages, including non-officeholders' proposals, are eligible.

Proposed changes to shared rules: none. If a later specification changes, review
the affected behaviour, tests and snapshots together before running this kit.
