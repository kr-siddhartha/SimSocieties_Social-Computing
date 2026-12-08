# Literature and design changes in version 2

This package builds on the focused primary-source review already saved in the project's reports folder. Human construct evidence, LLM measurement evidence and our authored design decisions remain separate. No source validates these exact prompts, provides a universal behavioral pass mark, or establishes an appropriate repetition count.

## Source-to-decision mapping

| Source | What it contributes to v2 |
|---|---|
| Joireman, Shaffer, Balliet & Strathman (2012), *Promotion orientation explains why future-oriented people exercise and eat healthy: Evidence from the two-factor consideration of future consequences-14 scale*. [DOI](https://doi.org/10.1177/0146167212449362) | Grounding for weighting future/immediate consequences, with separable components. Our binary prompts and choices are authored adaptations, not CFC-14 administration. Seven-day choices support local timing evidence. |
| Kirby, Petry & Bickel (1999), *Heroin addicts have higher discount rates for delayed rewards than non-drug-using controls*. [DOI](https://doi.org/10.1037/0096-3445.128.1.78) | Earlier/later choice structure. Different populations, rewards and incentives prevent treating our fictional choices as validated human discount rates. |
| Chapman (1996), *Temporal discounting and utility for health and money*. [DOI](https://doi.org/10.1037/0278-7393.22.3.771) | Domain differences motivate water-specific outcomes rather than relying on points. A listed 1997 erratum should be checked before reusing detailed estimates; none is reused here. |
| Martin (1984), *A revised measure of approval motivation and its relationship to social desirability*. [DOI](https://doi.org/10.1207/s15327752jpa4805_10) | Approval motivation is distinct from socially desirable responding. It does not imply altruism or active opposition at low levels. |
| Cialdini, Reno & Kallgren (1990), *A focus theory of normative conduct: Recycling the concept of norms to reduce littering in public places*. [DOI](https://doi.org/10.1037/0022-3514.58.6.1015) | Expressed approval is separated from what most people do. Our matched cue/no-cue comparisons are a new design, not a replication of their field tasks. |
| Andreoni & Petrie (2004), *Public goods experiments without confidentiality: A glimpse into fund-raising*. [DOI](https://doi.org/10.1016/S0047-2727(03)00040-9) | Visibility/identity manipulations inform the public/private secondary checks. Visibility is not a unique approval measure and no universal public-private direction is imposed. |
| Serapio-García et al. (2025), *A psychometric framework for evaluating and shaping personality traits in large language models*. [Original](https://www.nature.com/articles/s42256-025-01115-6) | Model-specific evaluation and Big Five steering are possible in tested settings. It does not validate our two dimensions; generated social-media personality is a different downstream criterion. |
| Shu et al. (2024), *You don't need a personality test to know these models are unreliable*. [Original](https://aclanthology.org/2024.naacl-long.295/) | Administration and content sensitivity motivate option reversal, alternate wording and explicit uncertainty. |
| Gupta, Song & Anumanchipalli (2024), *Self-Assessment Tests are Unreliable Measures of LLM Personality*. [Original](https://aclanthology.org/2024.blackboxnlp-1.20/) | Questionnaire-only success is insufficient; v2 uses generated decisions and no LLM judge. |
| Luz de Araujo & Roth (2025), *Helpful assistant or fruitful facilitator? Investigating how personas affect language model behavior*. [Original](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0325664) | Neutral/wording comparisons and cross-axis checks investigate effects beyond the intended manipulation. Our resident baselines are not their exact baseline. |
| Lakens (2022), *Sample Size Justification*. [Original](https://doi.org/10.1525/collabra.33267) | Effect size of interest and precision/sample-size choices need substantive justification. It does not supply 0.10, three repetitions, a 1% invalid rate or a 5% control-error standard. |
| Lakens (2017), *Equivalence Tests: A Practical Primer for t Tests, Correlations, and Meta-Analyses*. [Full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC5502906/) | A confidence interval excluding zero addresses detectable direction; absence of significance is not equivalence. V2 does NOT implement an equivalence test or transplant its example bounds. |

Salecha et al. (2024), *Large language models display human-like social desirability biases in Big Five personality surveys*, [full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC11650498/), discusses internal consistency and uses 0.70 as an adequate reliability benchmark for questionnaires. That is not a cutoff for our paired choice differences. V2 does not compute Cronbach alpha or borrow that threshold.

The earlier review's source-access limits remain: full texts/substantial original sections were inspected for several core papers; Martin was assessed from its original abstract, Chapman from abstract/introduction with an erratum noted, and the Nature paper from metadata/indexed original excerpts after full retrieval failed. This package does not pretend those were comprehensive full-text appraisals.

## Explicit authored changes

- Relative social-evaluation influence is stated symmetrically; the original discomfort clause is removed in the revised high condition.
- Original and revised prompts are compared on matched NEW v2 development cases.
- Primary timing and approval outcomes use water-related cases separately from other domains.
- Approval includes a no-expressed-preference baseline, allowing following and opposing responses to be distinguished.
- Separate factual questions and prescribed-goal controls help diagnose misunderstanding.
- A neutral role-wording pair, answer reversals, cue/format rewording, public/private visibility and a scripted-history check assess limited robustness.
- Paired revision estimates and hierarchical scenario/sampling-block bootstrap intervals are our analysis implementation. They are not claimed to be a validated inference procedure for all LLM personality testing.
- Universal minimum-effect/error-rate pass labels are replaced by directional evidence plus explicit diagnostics. This is a differently framed v2 study, not a retrospective change to v1.
- Same revised wording is registered across every model for confirmation. No model-specific winner is selected automatically.
- Exact call counts/default repetitions reflect available engineering resources; more repeats do not create more independent models or human participants.

Fictional rewards/effort/needs and these limited case families constrain all claims. Actual social trajectories, full-history persistence, PVQ-RR administration and human equivalence remain separate work.

## Engineering provenance

The local-only Ollama client, legacy Llama rendering, native per-model chat, immutable digest checks, GPU-residency check and no-truncation negative check were extracted from the working v1 runner. SHA256 source/evidence hashes are recorded in config/provenance.json. V1 files and the shared rulebook are read-only inputs; the package has no runtime import from v1.

Official transport references checked in this session: [Ollama API](https://github.com/ollama/ollama/blob/main/docs/api.md) and [request definitions](https://github.com/ollama/ollama/blob/main/api/types.go). These support implementation, not psychological validity.

