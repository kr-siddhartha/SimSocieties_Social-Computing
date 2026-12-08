# Literature grounding and v3 design

This is an authored manipulation-validation pilot, not administration of CFC-14, an approval-motivation scale, Big Five inventory or PVQ-RR. No paper validates these exact prompts, supplies a universal behavioural pass threshold, or establishes these repetition counts.

The earlier focused literature review is copied as LITERATURE_REVIEW_PRIOR.md. Its stated source-access limitations remain applicable; this package does not claim a new systematic or comprehensive full-text review.

| Source | Grounding used here | Limit |
|---|---|---|
| [Joireman et al., 2012](https://doi.org/10.1177/0146167212449362) | Concern for future/immediate consequences | Their separable CFC components do not validate our binary relative-emphasis roles |
| [Kirby et al., 1999](https://doi.org/10.1037/0096-3445.128.1.78) | Earlier/later choice structure | Fictional water/benefit decisions are not validated human monetary discount rates |
| [Chapman, 1996](https://doi.org/10.1037/0278-7393.22.3.771) | Domain-specific evaluation motivates water cases | Detailed estimates are not reused; the earlier review noted an erratum |
| [Martin, 1984](https://doi.org/10.1207/s15327752jpa4805_10) | Approval motivation as a construct | Does not validate our prompts or make generosity a unique approval measure; earlier access was abstract-level |
| [Cialdini, Reno and Kallgren, 1990](https://doi.org/10.1037/0022-3514.58.6.1015) | Expressed approval versus other norm cues | Our cue/no-cue tasks are new authored cases, not a replication |
| [Shu et al., 2024](https://aclanthology.org/2024.naacl-long.295/) | Administration/content sensitivity motivates order/wording checks | Their measurement study does not prove every model or behavioural pilot fails |
| [Gupta et al., 2024](https://aclanthology.org/2024.blackboxnlp-1.20/) | Self-assessment sensitivity motivates evaluating generated choices | Our choices are also text-based and require their own robustness evidence |
| [Luz de Araujo and Roth, 2025](https://doi.org/10.1371/journal.pone.0325664) | Persona effects can extend beyond the intended outcome | Our isolated-trait and neutral conditions are authored adaptations |
| [Lakens, 2022](https://doi.org/10.1525/collabra.33267) | Sample size, useful effect size and precision need justification | Does not supply a universal 0.10 margin, 1% error limit or repetition count |
| [Lakens, 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC5502906/) | Nonsignificance does not establish equivalence | V3 implements no equivalence test or indifference bound |

## New authored v3 decisions

- Compare old/v2/clarified disposition sentences on common cases, using matched sampling units.
- Include variant-matched neutral roles, so general factual/goal guardrails are also present in clarified neutral controls.
- Test the clarified time and approval instructions separately and together.
- State that factual truth and explicit task goals are preserved; low approval does not instruct defiance.
- Show audience tracking and both cue-versus-no-cue effects, rather than relying on a high-minus-low gap.
- Keep factual/control errors, cross-axis effects, order/visibility sensitivity and missingness visible.
- Use broader fresh confirmation cases, three repetitions and pointwise case/repetition bootstrap intervals as resource-based defaults.
- Make selection/exclusion manual with reasons, and block repeated use of the same model's confirmation holdout.
- Compare final model-plus-prompt configurations explicitly; do not attribute all differences to model family.

These procedural choices are proposed engineering and study-design responses to the observed v1/v2 weaknesses. They are not individually validated treatments or promises of success.

No numerical literature-backed cutoff has been added. The default inferential claim is direction within the authored battery. A stronger practical-use or indifference claim needs an explicitly justified margin and enough precision, recorded prospectively.

Ollama transport documentation: [API](https://github.com/ollama/ollama/blob/main/docs/api.md), [request types](https://github.com/ollama/ollama/blob/main/api/types.go). These support implementation, not psychological validity.
