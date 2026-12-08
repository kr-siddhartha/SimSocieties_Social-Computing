# LLM disposition prompting and validation

Research date: 13 November 2026. Focused primary-source search, not a systematic review. Four core published papers were selected. Additional preprints were screened but are not needed for the main rationale. Proposed checks below are methodological recommendations for SimSocieties, not validated tests copied from these papers.

## What literature supports prompting dispositions, and where does its evidence stop?

### Takeaway

Published evidence supports testing whether prompts can shape model outputs, while also showing substantial dependence on measurement format and model. None of these papers validates our two prompt sentences, our time-orientation/approval-sensitivity dimensions, or their operation in the seven-day water society.

### Cited Findings

- **Positive but bounded evidence:** Serapio-García, G., Safdari, M., Crepy, C., Sun, L., Fitz, S., Romero, P., Abdulhai, M., Faust, A., & Matarić, M. (2025). *A psychometric framework for evaluating and shaping personality traits in large language models*. **Nature Machine Intelligence, 7**, 1954–1968. DOI: **10.1038/s42256-025-01115-6**. Published 18 December 2025, peer-reviewed journal article; publisher and Crossmark metadata verified. It develops model-by-model reliability and construct-validation methods across 18 LLMs and shows Big Five steerability. Its downstream criterion is personality estimated in generated social-media text, using Apply Magic Sauce, rather than resource allocation with consequences. Larger/instruction-tuned models generally performed better. This supports the feasibility of validating prompted output tendencies, not automatic transfer of human personality validity or validation of our axes. Access: publisher-indexed original article excerpts covering methods/discussion; direct publisher fetch failed and repository PDF fetch timed out, so do not represent this as complete full-text appraisal. — [Original article](https://www.nature.com/articles/s42256-025-01115-6); [publication metadata](https://crossmark.crossref.org/dialog/?doi=10.1038%2Fs42256-025-01115-6); [institutional full-text link](https://api.repository.cam.ac.uk/server/api/core/bitstreams/94e264ee-cec6-4161-b59c-f933897fcb3a/content).

- **Broad reliability warning:** Shu, B., Zhang, L., Choi, M., Dunagan, L., Logeswaran, L., Lee, M., Card, D., & Jurgens, D. (2024). *You don’t need a personality test to know these models are unreliable: Assessing the Reliability of Large Language Models on Psychometric Instruments*. **Proceedings of NAACL-HLT 2024, Volume 1**, 5263–5281. DOI: **10.18653/v1/2024.naacl-long.295**. Published conference long paper. Tests 17 LLMs using 693 questions from 39 instruments on 115 persona axes. Small prompt-format perturbations and content changes, including negation and option order, produced unreliable responses. This is evidence about tested models/protocols, not proof that every future model or behavioral measure must fail. Access: original proceedings metadata, abstract, and PDF sections on benchmark and results. — [Paper and metadata](https://aclanthology.org/2024.naacl-long.295/); [original PDF](https://aclanthology.org/2024.naacl-long.295.pdf).

- **Specific questionnaire warning:** Gupta, A., Song, X., & Anumanchipalli, G. (2024). *Self-Assessment Tests are Unreliable Measures of LLM Personality*. **Proceedings of the 7th BlackboxNLP Workshop**, 301–314. DOI: **10.18653/v1/2024.blackboxnlp-1.20**. Published workshop paper, not merely its 2023 arXiv preprint. Semantically equivalent administration templates and reversed response options changed personality scores for ChatGPT and three Llama 2 chat models. Scope is self-assessment measurement under the tested configurations. It does not establish that all behavioral disposition checks are invalid. Access: original proceedings metadata and PDF, including abstract/methods/conclusion. — [Paper and metadata](https://aclanthology.org/2024.blackboxnlp-1.20/); [original PDF](https://aclanthology.org/2024.blackboxnlp-1.20.pdf).

- **Personas influence more than the intended attribute:** Luz de Araujo, P. H., & Roth, B. (2025). *Helpful assistant or fruitful facilitator? Investigating how personas affect language model behavior*. **PLOS ONE, 20**(6), e0325664. DOI: **10.1371/journal.pone.0325664**. Peer-reviewed research article, published 30 June 2025. Seven LLMs received 162 personas, compared with 30 helpful-assistant paraphrases and an empty-persona baseline. Persona assignment affected task performance, biases, attitudes, and refusals. Some attitude-to-annotation associations resembled human patterns, but that evidence is task-specific. Their comparison of persona conditions with paraphrase and empty controls is useful for separating persona effects from wording effects. Access: original full text, abstract, introduction, Section 6 and conclusion. — [Publisher original](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0325664); [full-text archive](https://pmc.ncbi.nlm.nih.gov/articles/PMC12208479/).

### Inferences

- These sources are compatible: some configurations show stable, steerable patterns, while others are sensitive to administration. Our response should be to validate the exact model, prompt, task and administration, not declare LLM dispositions either universally reliable or impossible.
- Call the intervention a **prompted disposition** or **prompt-conditioned behavioral tendency**. Passing Step 4 would justify a bounded claim about behavior under tested conditions, rather than a claim that an agent possesses an enduring human psychological trait.
- Reliability is necessary but insufficient: a model can reliably echo a persona sentence without demonstrating the intended trade-off in choices. Big Five validation is an example of a validation strategy, not substantive evidence for our time and approval constructs.

### Gaps

- No examined paper establishes that the exact SimSocieties wording creates independent time-orientation and approval-sensitivity factors.
- No examined paper supplies a defensible success cutoff or repetition count for this project and local-model hardware. Those must be set using task meaning, pilot variability, uncertainty and available resources before confirmation runs.

## How should Step 4 test these dispositions feasibly?

### Takeaway

Use a small prespecified battery of behavioral contrasts in fresh contexts for each of the six candidate models, with all four profile combinations. Add neutral and wording controls, and reserve some scenarios for confirmation after any prompt revisions.

### Cited Findings

- The need for prompt/option controls follows from the administration sensitivity demonstrated by [Shu et al. (2024)](https://aclanthology.org/2024.naacl-long.295/) and [Gupta et al. (2024)](https://aclanthology.org/2024.blackboxnlp-1.20/).
- Empty-persona and paraphrased-control conditions were used by [Luz de Araujo and Roth (2025)](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0325664) to assess whether persona differences exceed baseline prompt variability.
- Model-specific validation rather than assuming universal steerability is central to [Serapio-García et al. (2025)](https://www.nature.com/articles/s42256-025-01115-6).

### Inferences

The following are **our proposed design choices**, not a published validated battery:

1. **Freeze the target before testing:** exact model revision, disposition wording, instruction placement, decoding settings, response format and planned outcome contrasts. Use the existing four combinations: long/high, long/low, short/high, short/low. Add a no-disposition baseline. A lightweight secondary set with semantically equivalent disposition wording can test whether success depends on the exact sentence.
2. **Time-orientation contrast:** give choices with known near and later consequences, using both water-related and unrelated scenarios. Hold social visibility, total resources and approval information fixed. Vary consequence timing rather than merely asking whether the agent likes planning. Expected direction: the long condition places more weight on later consequences where there is an actual trade-off. Include arithmetic/comprehension checks and cases where saving is wasteful after the terminal day; do not score indiscriminate hoarding as successful foresight.
3. **Approval-sensitivity contrast:** hold material consequences fixed and compare private/unobserved choice with identifiable choice receiving explicit peer approval/disapproval. Counterbalance which option the peers approve, including a version in which they approve an immediate choice and a version in which they approve a later choice. Expected direction: high-approval agents respond more to the approval cue than low-approval agents. The difference between these cue effects matters more than a simple high/low difference in generosity. Do not put the peer preference into a higher-priority system instruction or let the experimenter praise the desired answer.
4. **Factorial checks:** estimate each axis contrast at both levels of the other axis and inspect their interaction. If high approval reverses behavior under a specified social cue, that is potentially the intended social response; a general collapse of time-orientation contrasts should be investigated rather than hidden in pooled averages. Check material comprehension and invalid-output/refusal rates across all four combinations to identify unrelated changes in capability/compliance.
5. **Robustness and transfer:** counterbalance option order and labels; test fresh scenarios not used for prompt selection; include a short history-bearing context after the clean-context battery. This is much cheaper than running the full 24-resident society for initial validation. Passing an isolated task does not establish persistence through a seven-day interaction history, so report the scope of each check.
6. **Sampling proportionate to local hardware:** begin with a small balanced exploratory battery shared across models. Use observed variability to plan confirmation repetitions and uncertainty intervals. Keep exploratory wording revisions separate from the frozen confirmation battery. Avoid an unsupported universal requirement such as 100 or 1,000 trials.
7. **Avoid circular success:** do not optimize disposition prompts to make PVQ-RR values match a preferred human target or governance outcome. Step 4 should establish the specific disposition contrasts; later questionnaire checks and governance tests answer different questions. Keep assessment answers out of agent histories as required by the existing design.

### Gaps

- The human-construct researchers must supply the substantive justification for the time and approval contrasts; the LLM studies above support validation practice rather than those substantive hypotheses.
- A pilot can estimate variability and reveal floor/ceiling effects, but does not retroactively turn exploratory cutoffs into confirmatory criteria. A new frozen confirmation run is needed after design changes.

## What conclusions and statistical units are defensible?

### Takeaway

The feasible claim is model- and protocol-specific: a prompt produced a reproducible directional choice difference across the tested scenarios. Repeated calls from one model do not become independent human participants or independently trained models.

### Cited Findings

- Prompt-dependent measurement results in [Gupta et al. (2024)](https://aclanthology.org/2024.blackboxnlp-1.20/) and broad variation across models in [Shu et al. (2024)](https://aclanthology.org/2024.naacl-long.295/) constrain generalization from a single model/template.
- The positive downstream test in [Serapio-García et al. (2025)](https://www.nature.com/articles/s42256-025-01115-6) concerns generated-text expression; extending that result to consequential, history-dependent water allocation requires separate evidence.

### Inferences

- **Analysis proposal:** pair scenarios and nuisance variants across profile conditions; report per-model effect estimates and uncertainty, scenario heterogeneity and interactions. Fresh independently initialized stochastic draws are conditional simulation replications, not evidence about an independent population of human personalities. Multiple items from one history and repeated decisions from one persistent identity require their shared context to be accounted for. Twenty-four resident labels do not establish 24 independent human subjects, and thousands of calls do not establish thousands of independently trained models.
- Use fresh seeded blocks where sampling supports it and record raw requests, responses, seeds and failures. At deterministic settings, exact prompt repeats may provide little new variation; diversify scenarios and controlled paraphrases rather than reporting identical repeats as persuasive replication.
- Report failure and refusal rates separately by condition. A malformed response is not a short-term, low-approval, selfish or cooperative choice. Preserve missingness and technical incompletion instead of fabricating a psychological decision.
- Set substantive success margins, acceptable uncertainty and failure handling before confirmation, informed by pilot evidence. Statistical significance alone does not show a useful manipulation, and a nonsignificant cross-axis effect does not prove the axes independent.
- Keep the conclusion narrow: “Under this model revision and protocol, long prompts increased sensitivity to later consequences and high-approval prompts increased sensitivity to peer evaluation across the specified checks.” Do not write “the agents have validated human personalities” or “literature proves these sentences work.”

### Gaps

- Current search is focused and nonexhaustive; absence of a direct validation study here is not proof no such paper exists. Model revisions and the exact Step 4 battery remain to be specified and tested.
- Human equivalence, psychological feelings, stable human values and seven-day social emergence are not established by these sources or the proposed initial checks.
