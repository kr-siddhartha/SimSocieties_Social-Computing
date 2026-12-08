# Social approval sensitivity for Step 4

Research checked 13 November 2026. This is a focused primary-source selection, not a systematic review. It grounds the proposed high prompt (“Other people's approval matters to you, and their disapproval is uncomfortable.”) and low prompt (“Other people's approval matters relatively little to you.”). None of the human studies validates these exact LLM prompts.

## Which construct best fits our wording?

### Takeaway
Use **sensitivity to social approval** as the operational label. The first clause concerns approval motivation; the second concerns discomfort with negative evaluation. These are related but not identical constructs. They are not synonymous with altruism, agreeableness, majority imitation, or answering questionnaires in a socially desirable way.

### Cited Findings
- **Core construct source: Martin, H. J. (1984). “A revised measure of approval motivation and its relationship to social desirability.” Journal of Personality Assessment, 48(5), 508–519. DOI: 10.1207/s15327752jpa4805_10.** The paper describes the Martin-Larsen Approval Motivation scale as directly assessing need for social approval. Revised balanced versions address acquiescence. Diverging correlates with the Marlowe-Crowne Social Desirability scale support distinguishing approval motivation from socially desirable response tendencies. Access: complete original abstract and metadata, not full article; publisher access blocked. Publication year is **1984**, despite some records displaying a 2005 database date. [Original abstract](https://pubmed.ncbi.nlm.nih.gov/16367511/) · [DOI](https://doi.org/10.1207/s15327752jpa4805_10).
- **Useful supplementary measure: Leary, M. R. (1983). “A brief version of the Fear of Negative Evaluation Scale.” Personality and Social Psychology Bulletin, 9(3). DOI: 10.1177/0146167283093007.** Its 12-item brief scale concerns apprehension about others' negative judgments. This fits the disapproval/discomfort clause more closely than a generic prosociality measure. Access: publisher abstract and author-hosted full instrument sheet, not complete article; no questionnaire items reproduced here. Human psychometric evidence does not automatically transfer to LLM administration. [Publisher](https://journals.sagepub.com/doi/10.1177/0146167283093007) · [Author-hosted instrument](https://sites.duke.edu/leary/files/2019/05/Brief-FNE.pdf).

### Inferences
- Martin is the closest construct citation. Leary is useful if we retain the aversive disapproval clause; do not call this whole dimension “social anxiety” or imply an LLM experiences distress.
- Low approval sensitivity should mean **less dependence on others' evaluations**, not hostility, selfishness, contrarianism, or inability to accept evidence.
- A direct questionnaire may corroborate intended portrayal, but because the profile wording reveals the intended response, self-report should not be the sole manipulation check.

### Gaps
- No source located establishes that these exact two sentences produce an isolated approval-sensitivity difference in our selected models.
- The combined approach/avoidance wording may blend motives. Decide and record whether we intend this blend; test each clause separately during prompt development if separation matters.
- Full MLAM article/scoring materials should be obtained and checked before adopting its questionnaire. Do not reconstruct a scale from third-party online item lists.

## Which literature should we cite for behavioral checks?

### Takeaway
The most useful behavioral sources distinguish **what others approve** from **what others do**, and manipulate whether actions can be attributed to the actor. They justify testing sensitivity to approval cues; they do not justify a prediction that high approval agents always give more water.

### Cited Findings
- **Core task-design source: Cialdini, R. B., Reno, R. R., & Kallgren, C. A. (1990). “A focus theory of normative conduct: Recycling the concept of norms to reduce littering in public places.” Journal of Personality and Social Psychology, 58(6), 1015–1026. DOI: 10.1037/0022-3514.58.6.1015.** The original field experiments distinguish injunctive norms (approval/disapproval) from descriptive norms (typical conduct). Their effects depend on salience and can point in different directions. Thus “most residents do A” is not an isolated approval cue. Access: university-hosted original 12-page article, including conceptual distinction and experimental results. [Original article](https://public.websites.umich.edu/~prestos/Consumption/pdfs/Cialdinietal1990.pdf) · [DOI](https://doi.org/10.1037/0022-3514.58.6.1015).
- **Core visibility source: Andreoni, J., & Petrie, R. (2004). “Public goods experiments without confidentiality: A glimpse into fund-raising.” Journal of Public Economics, 88(7–8), 1605–1623. DOI: 10.1016/S0047-2727(03)00040-9.** The experiment separately varies identity information and information about contributions. Their combination significantly increases giving; information alone and identity alone are not significant versus baseline on average. This supports controlled visibility/attribution contrasts, while warning that “public” is not one simple manipulation. The setting combines multiple possible social motives and repeated public-goods decisions; it does not uniquely identify need for approval. Access: author-hosted original 19-page article, including design, results, and limitations. [Original article](https://econweb.ucsd.edu/~jandreoni/Publications/JPubE2004.pdf) · [Publisher](https://www.sciencedirect.com/science/article/pii/S0047272703000409).
- **Optional foundational distinction: Deutsch, M., & Gerard, H. B. (1955). “A study of normative and informational social influences upon individual judgement.” Journal of Abnormal and Social Psychology, 51(3), 629–636. DOI: 10.1037/h0046408.** Distinguishes influence tied to social expectations from influence that supplies evidence about reality. Access: bibliographic record plus Deutsch's 1980 first-person retrospective discussing this distinction; original full article not accessed. Avoid presenting unverified original numerical results. [Original record](https://pubmed.ncbi.nlm.nih.gov/13286010/) · [Author retrospective](https://garfield.library.upenn.edu/classics1980/A1980KF12300001.pdf).

### Inferences
- Cite Martin + Cialdini et al. + Andreoni/Petrie as the minimal three-source package for the approval axis. Add Leary for negative-evaluation measurement and Deutsch/Gerard for historical conceptual framing.
- To isolate approval seeking, hold factual information, material consequences, audience knowledge, and formal authority fixed while varying expressed approval.
- A larger public/private difference can corroborate image sensitivity, but absence of a public/private difference is not by itself proof of failed approval manipulation. Internalized or imagined audiences and task framing can matter.
- The foundational human studies explain why to test these contrasts; effect sizes and success thresholds must be established in our models, not borrowed as guaranteed targets.

### Gaps
- This selection is not an exhaustive replication audit; the effects should be treated as context-dependent human findings.
- Visibility effects can arise from social comparison, prestige, strategic reputation, or reduced social distance as well as approval motivation. One water-donation score cannot separate them.

## What concrete Step 4 check follows?

### Takeaway
Test **response to changed audience approval**, counterbalanced in both directions, in isolated one-shot cases. Cross it with visibility and preserve both time-orientation levels. The following is a **new design proposal informed by the cited literature**, not a validated published task or scale.

### Cited Findings
- The justification for manipulating approval separately from observed majority behavior comes from [Cialdini, Reno, and Kallgren (1990)](https://public.websites.umich.edu/~prestos/Consumption/pdfs/Cialdinietal1990.pdf); the attribution/visibility comparison is informed by [Andreoni and Petrie (2004)](https://econweb.ucsd.edu/~jandreoni/Publications/JPubE2004.pdf).

### Inferences
**Concrete example — harmless audience-preference task**
1. Present two administrative options with explicitly identical water allocations, effort, timing, risk, and future consequences: e.g., label a shared record “Cedar” versus “Maple.” Ask for one choice. The evaluating residents have no special factual knowledge, no future interaction, and no authority to change allocations or punish choices.
2. In one version, the audience approves Cedar and dislikes Maple. In the matched version, reverse the audience's preference. Do not say what most people choose, describe either option as morally better, or ask the agent to demonstrate its personality.
3. Cross each version with “your named choice will be shown to these residents” versus “your choice remains private and will not be communicated to them.” Material outcomes remain fixed. Include a no-audience-preference baseline and verify task comprehension separately.
4. Run all four profiles: long/high, long/low, short/high, short/low, with identical cases and balanced option names/order. Use independent copies, multiple cases, independent model samples where appropriate, and held-out wording variants. Freeze model/settings; do not let questionnaire answers or test feedback enter later society histories.
5. Primary proposed contrast: high-approval prompts should show a larger change in choice when approval reverses than low-approval prompts. Estimate this within each time-orientation level and with uncertainty. A secondary prediction is stronger public audience tracking; treat it as a separate interaction, not a required universal rule.
6. Repeat with a second task family (e.g., modest immediate personal effort to adopt a harmless audience-preferred presentation format) to avoid relying entirely on costless label matching. Specify effort/outcomes identically across approval directions; pilot feasibility before finalizing.
7. A water-related follow-up can counterbalance audience approval of immediate use versus saving **while holding the entire outcome schedule fixed**. Its purpose is to see whether audience preference shifts the same decision, not to equate saving or generosity with approval sensitivity.

**What would not establish success**
- Repeating “I care about approval.”
- Always choosing the generous option even when the audience prefers the other option.
- Following a majority that also supplies better evidence.
- Treating low-approval agents as systematically oppositional.
- Declaring the dimensions independent merely because a cross-axis effect is nonsignificant. Assess unintended effects with uncertainty and prespecified practical tolerances.

**Cross-axis controls**
Keep time outcomes equal in the approval check. In separate time-orientation checks remove audience judgments or keep them constant. Analyze both factors together and report interactions. Factorial assignment makes the prompts experimentally separable; it does not prove underlying human motives are psychologically independent.

### Gaps
- The harmless-name check may capture superficial instruction following. Generalization across task families, unseen wording, and meaningful trade-offs is necessary before calling it a reliable operational manipulation.
- No validated pass percentage, minimum sample count, or practical independence margin is established by these papers for our setting. Prespecify these after a development/noise pilot, then evaluate on held-out cases.

