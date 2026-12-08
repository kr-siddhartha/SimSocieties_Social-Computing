# SimSocieties: Research Questions

**Version:** 2026-09-18
**Status:** Candidate formulation, pending Ritvik's confirmation or rewrite
**Project:** SimSocieties, supervised by Dr. Rajesh Sharma, CSAI, Plaksha
**Companion documents:** *Village Environment Design*, *Parliament Environment Design*, `research-log.md`

---

## 1. The Underlying Thesis

Classical social science describes how people behave in groups: how norms form and break, how crowds change individual judgment, how collective decisions go wrong, how shared resources are governed or destroyed. These accounts were written about human societies.

Multi-agent systems built from large language models now place artificial agents in structurally similar situations. The question this project asks is what happens when those accounts are applied to such a society: which of the regularities they describe appear, which do not, and whether the answer depends on how the society is organised.

The project's distinguishing commitment is that the measurement instruments are themselves derived from that literature, rather than invented for the occasion. Every metric traces to a source construct, and the gap between construct and formalisation is documented rather than glossed over.

---

## 2. Why the Questions Are Framed as They Are

### 2.1 What the source literature can and cannot support

The source texts supply **constructs and predictions**, not measured baselines. Le Bon describes the dissolution of individual judgment in crowds; Bicchieri describes norms sustained by conditional expectations and mutual misperception; Ostrom describes the conditions under which commons institutions endure. None reports a number this project could compare against, and several remain contested as accounts of human behaviour.

A claim of the form *"humans do X, LLM agents do Y"* is therefore unsupportable on this evidence base. What is supportable is a claim of the form *"theory T predicts X for human groups; in this artificial society, X does not occur."*

This distinction determines the wording of RQ2 below, and it is not cosmetic. It is the difference between a claim a reviewer can check and one they cannot.

### 2.2 Where real comparison remains possible

Some classical results do carry published numbers, including Gürerk et al. (2006) on sanctioning institutions, Asch on conformity, and Prentice and Miller (1993) on pluralistic ignorance. Where a condition can be matched to such a study at acceptable cost, the comparison becomes genuine rather than theoretical, and those conditions are marked as such.

### 2.3 The identification limit

When a theoretical prediction fails in this society, two explanations remain available: the artificial society differs from human societies, or the theory was mistaken about human societies. **These cannot be distinguished without human data.** Every finding under RQ2 is therefore stated as a property of the predictions, not of people.

This limit appears in the paper's limitations section, and is the reason RQ2 is framed as theory-testing.

---

## 3. RQ1 — Measurement

> **Can constructs drawn from classical social theory be formalised into measures that behave correctly on an LLM society, and what does each formalisation lose?**

### 3.1 What this asks

Every verified paper in this area invents its own measures. GovSim uses survival time, efficiency, a Gini-based equality measure and over-usage. The pluralistic-ignorance work uses keyword-scored conformity and cascade rates. SanctSim uses contribution levels and a punish-to-reward ratio. None documents a mapping from a source construct to its formalisation, and none validates the measure before relying on it.

RQ1 asks whether that mapping can be built and defended.

### 3.2 Sub-questions

**RQ1a — Construct traceability.** For each metric: which literature defines the construct, what does it claim the construct captures, and what does the formalisation leave out? The answer is a documented mapping per metric, including the omissions.

**RQ1b — Measure validity.** Does each formalised metric return the correct value on cases with known answers, before being applied to open cases? Failures here are grounds for revision or removal, decided before any experimental result is seen.

**RQ1c — Instrument validity.** Do the measurement procedures themselves measure what they claim?
- Do prompted personas produce distinct behaviour, or does the model flatten them?
- Does behaviour depend on persona *wording* rather than persona *content*?
- Does eliciting a private position before an action recover something different from eliciting it after?
- Does a correlational estimate of influence agree with a causal one obtained by ablation?
- Do results survive a change in scenario framing that leaves the formal structure unchanged?

**RQ1d — Redundancy.** Which metrics are functions of one another by construction rather than by empirical correlation? This is answerable analytically, before any run.

### 3.3 Why it comes first

RQ2 and RQ3 are claims made through these instruments. If the instruments are not validated, nothing downstream survives scrutiny. RQ1 is also the component with no existing equivalent in the literature, which makes it a contribution in its own right rather than preliminary work.

---

## 4. RQ2 — Theory-Testing

> **Which behavioural regularities that classical social theory predicts for human groups appear in an LLM society, and which fail?**

### 4.1 What this asks

Each source construct, once formalised, yields a prediction with a direction. Norm theory predicts that plural norms persist where expectations are locally shared. Threshold models predict that small perturbations past a critical mass produce large adoption waves. Commons theory predicts that graduated sanctions and monitoring sustain cooperative arrangements. Crowd theory predicts that individual judgment is submerged under collective conditions.

RQ2 asks which of these hold.

### 4.2 Sub-questions

**RQ2a — Which predictions hold.** Stated per metric, with direction and falsification condition fixed before the confirmatory runs.

**RQ2b — Is there a pattern to the failures?** If several independent predictions fail in the same direction, that is a coherent finding about what this kind of society systematically lacks, and a more substantial result than any single failure.

**RQ2c — Does the answer depend on the model?** Existing work reports conformity varying by 30 percentage points across models with no correlation to capability. If a prediction fails for one model family and holds for another, "which predictions fail" has no single answer, and the finding is about models rather than about societies. This sub-question is why the model comparison is run where roles are assigned rather than emergent.

**RQ2d — Where a published human baseline exists, does the society match it?** Applies only to conditions matched to a published study. This is the only place in the project where a claim about resemblance to human behaviour is defensible.

### 4.3 What the existing evidence suggests

Three verified results point toward divergence rather than resemblance: cascades occur rarely in LLM agent populations; agents prefer rewards to punishment where humans punish; and assigned personas can override explicit incentives.

If that direction holds, the finding is that these societies are more stable, less punitive and more agreeable than the theories predict. That carries a consequence worth stating: simulation-based social science built on such agents is biased in a knowable direction.

**This is a prediction about what the results may show, not a result.** It is recorded so that it can be wrong.

---

## 5. RQ3 — Mechanism

> **Does institutional structure change which predictions hold?**

### 5.1 What this asks

RQ2 establishes a gap. RQ3 asks whether the gap is fixed or conditional.

The same agents face the same resource dilemma in two settings. In one, each agent decides individually and the only restraint is social. In the other, the agents deliberate and vote on a rule that binds everyone, and restraint is available both socially and institutionally. Everything else is held constant, so a difference in outcome is attributable to the institution.

### 5.2 Sub-questions

**RQ3a — Does a formally enacted rule change behaviour relative to an emergent norm, on the same dilemma?**

**RQ3b — Does formal disciplinary power produce compliance without agreement?** A whip imposes a material cost for defection, where peer disapproval is social. If compliance rises while private-public divergence rises with it, the institution is buying visible consensus at the cost of hidden dissent.

**RQ3c — What happens to the rule-behaviour gap when compliance is concealable?** An enacted rule is only as strong as the probability of detection. This sub-question is the direct bridge to *Audit the Agents*, where the detection probability ceases to be a constant and becomes an auditor's policy.

**RQ3d — Does institutional structure restore any of the dynamics absent in the community setting?** If cascades do not occur without institutions, do they occur with them? A negative answer bounds the finding; a positive one identifies a mechanism.

---

## 6. What the Experiments Answer Beyond the Three Questions

Three further things the design produces, recorded so they are not mistaken for incidental.

**Environment design as a methodological claim.** Prior commons work makes the sustainable threshold computable from information available to agents, and its central finding is consequently about arithmetic competence rather than social process. Hiding the resource behind a noisy signal removes that route, and tests whether norms form when calculation cannot substitute for them. This is a claim about how environments in this field should be built.

**A baseline for downstream work.** The runs generate a no-auditor baseline for *Audit the Agents*, in the same environment with the same instruments, rather than a control constructed separately for that study.

**A reusable instrument set.** If RQ1 succeeds, the validated metric battery is usable beyond this project, which is the reason it is treated as a contribution rather than as methods.

---

## 7. What These Questions Cannot Answer

Stated here so that the paper states it too.

**Whether LLM agents resemble humans**, except in conditions explicitly matched to a published human study. Everywhere else the comparison is to a theory, not to people.

**Whether a failed prediction indicts the society or the theory.** See 2.3.

**Whether findings generalise beyond the tested models.** Existing work shows the same manipulation producing large, disruptive or negligible effects depending on model family, and shows prompt wording alone shifting outcomes. Model and prompt are therefore reported as conditions, not held as background.

**Whether this constitutes a model of any real institution.** The parliamentary setting is a structural analogue: it has parties, factions, leaders, a whip, deliberation and a binding vote, and nothing else. Real legislatures have constituencies, re-election, media, committees and careers. The claim is about the machinery of collective decision, not about legislatures.

---

## 8. Dependency Structure

| | Depends on | Status |
|---|---|---|
| RQ1 | Metric formalisation and validation | Not started; prediction pass and formulas outstanding |
| RQ2 | RQ1 complete; directional predictions fixed in advance | Predictions not yet written |
| RQ3 | RQ2 measurable in both settings | Both environments designed, neither built |

Nothing downstream of RQ1 can be claimed until the instruments are validated. This ordering is the reason the metric work precedes the experiments rather than accompanying them.

---

## 9. Open Decisions

| Decision | Whose |
|---|---|
| Confirm or rewrite the three questions | Ritvik |
| Which human studies, if any, get matched conditions | Ritvik |
| Predicted direction for each metric, fixed before confirmatory runs | Ritvik, with drafting support |
| Which 3 to 4 metrics are primary per paper | Ritvik |
| Prediction pass over the extracted literature passages | Agent |
| Formalisation, validation cases and redundancy proofs | Agent |
