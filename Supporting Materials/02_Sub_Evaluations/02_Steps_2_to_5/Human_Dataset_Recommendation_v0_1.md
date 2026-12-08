# SimSocieties — Existing human dataset recommendation

Date: 12 November 2026  
Status: Research recommendation; raw respondent files have not been downloaded or audited. No human reference scores have been calculated. The simulation configuration remains unset for human data.

## Updated pilot recommendation — 12 November 2026

Prioritize *Unethical vs. Human Values* for the first engineering comparison, conditional on inspecting its raw PVQ-RR items and reuse terms. Keep the 49-group collection as a candidate for broader subsequent comparisons. This updates the pilot priority below, without claiming either repository's raw files have been verified.

The German study explicitly identifies a data-and-code deposit at https://doi.org/10.17605/OSF.IO/HGKAZ . Its methods describe self-selected online volunteers seeking personality feedback, 719 initial participants and 713 retained for the paper's analyses. [3]

Use the PVQ-RR component as a named sample reference. There is no need to add its D35 questionnaire to our agent assessment or adopt the original paper's research question. Our own exclusions must follow our measurement requirements rather than automatically copying exclusions performed for another analysis.

Before final adoption, inspect item identities, response coding, questionnaire language, missing values, sample metadata and the dataset licence. The paper's age summaries conflict between its abstract and methods; resolve age from the raw data before describing or matching the sample. The repository still returned an access error here, so this dataset is not yet confirmed easier to download or reuse than the first candidate.

The smaller sample can support debugging of the comparison pipeline. Precision for the main study must be evaluated rather than inferred from sample size alone. Our reporting should name the specific volunteer sample; it does not establish population norms or human responses to the water simulation.

## Recommendation

First choice for the current measurement design: the human data underlying Schwartz and Cieciuch's *Measuring the Refined Theory of Individual Values in 49 Cultural Groups* (2022 issue; first online in 2021). It matches the proposed full PVQ-RR rather than requiring a change to a shorter instrument. Final adoption depends on obtaining usable respondent-level data and verifying the permitted reuse, coding, item mapping and population metadata.

The publication reports 53,472 respondents, 49 cultural groups and 32 language versions. PVQ-RR has 57 items and 19 values. Its India sample contains 963 respondents assessed in Hindi. Most samples are convenience samples, and scalar invariance was not established across the complete collection. Consequently, these are reference samples, not universal population norms. [1]

## Candidates

| Candidate | Suitability | Access status and limitation |
|---|---|---|
| Schwartz–Cieciuch 49-group study | Primary candidate for the current 19-value plan | Paper links OSF materials. This session could not inspect the underlying OSF files; respondent data and licence still need confirmation. [1] |
| *Unethical vs. Human Values* (2025), 719 participants in Germany | Backup full-PVQ-RR candidate | Publisher describes six-point responses and provides an OSF dataset/analysis link. Files not inspected here; population is narrower. [3] |
| European Social Survey (ESS) | Strong option if the study changes to broader value categories | Its standard Human Values Scale has 21 items designed for ten basic values. It is not a drop-in match to the current five refined subvalues or complete 19-value scoring. [4] |
| Mifsud and Sammut, *Worldviews and the role of social values that underlie them* (2023) | Publicly linked supplementary response file, but weaker match | Uses a modified five-point PVQ-RR response format. Do not assume rescaling produces equivalence with the proposed six-point assessment. [5] |

## How to choose the actual reference population

Choose the reference before examining which group the agents resemble. For English-language agent assessment, a documented English-language sample is a reasonable first feasibility comparison. An India-focused comparison is also possible, but the Hindi/English administration difference needs explicit treatment. The team's location alone does not determine the scientifically appropriate target population.

Keep cultural-group references separate initially. A pooled mean can depend heavily on sample sizes and recruitment. If a pooled reference is later used, define its weighting and label the population it actually describes; do not call it the correct values of humanity. Centering response scores does not automatically establish comparability across cultures or between people and LLMs.

## How SimSocieties would use existing responses

1. Obtain the original anonymous respondent-level file, codebook, exact instrument version and reuse terms.
2. Verify all 57 item identities and the official mapping to 19 values. Check response direction, special missing-value codes and any exclusions.
3. Prespecify the human reference group, missing-data handling and weighting. Keep raw data unchanged and record processing decisions separately.
4. Apply matching coding and scoring to human responses and copied-state agent assessments. Retain the 19-value profiles, with the five current primary values reported separately.
5. Compare initial and later agent profiles with the chosen human reference, reporting uncertainty and differences between individual agents as well as society averages. Bootstrap human respondents and use independent simulation runs for simulation uncertainty; 24 agents in one run are not 24 independent societies.
6. Treat numerical distance as descriptive similarity pending measurement-comparability checks. Use rankings as complementary evidence, not a substitute for those checks.

The questionnaires are evaluation data, not a training target or material for the continuing agents to read. No new human recruitment is needed if an appropriate existing dataset can be reused.

## What this reference cannot establish

General human value questionnaires can benchmark measured value profiles. They do not show how humans would negotiate water rules or change under these three governments over seven days. They also do not turn similarity into proof that a policy is morally correct. The ICLR 2025 paper *Do LLMs Have Consistent Values?* provides precedent for comparing LLM assessments with the 49-group collection, but does not validate our simulation's causal claims. [2]

## Verified information versus pending checks

Verified from publications: instrument compatibility, published sample descriptions, the sources' stated repository locations, ESS's shorter measurement framework, and the modified five-point format in the PLOS study. The ICLR paper describes the 49-group human dataset as publicly available through OSF. [2]

Not verified: current raw-file availability, filenames, reuse terms for each respondent dataset, raw item columns, country codes, missingness, exclusions or reproducible reference means. OSF could not be accessed in this session. No questionnaire repository should be assumed to contain all respondent data merely because it contains instrument materials.

## Sources

1. Schwartz & Cieciuch. *Measuring the Refined Theory of Individual Values in 49 Cultural Groups*. https://doi.org/10.1177/1073191121998760 . Linked materials: https://osf.io/w9as3/
2. Rozen et al. (ICLR 2025). *Do LLMs Have Consistent Values?* https://proceedings.iclr.cc/paper_files/paper/2025/file/68fb4539dabb0e34ea42845776f42953-Paper-Conference.pdf
3. *Unethical vs. Human Values: Relationship Between the D Factor and Schwartz's Theory of Human Values* (2025). https://doi.org/10.1027/1614-0001/a000439 . Linked dataset/analysis: https://osf.io/hgkaz/
4. Schwartz, Breyer & Danner. *Human Values Scale (ESS)*. https://zis.gesis.org/s/skala/openScale/253?lang=en . ESS portal: https://www.europeansocialsurvey.org/data-portal
5. Mifsud & Sammut (2023). *Worldviews and the role of social values that underlie them*. https://doi.org/10.1371/journal.pone.0288451 . The article links S1 Data, an SPSS SAV file.
