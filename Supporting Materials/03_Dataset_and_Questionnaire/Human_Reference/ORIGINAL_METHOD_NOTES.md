# SimSocieties human reference analysis

This package calculates the human PVQ-RR reference from the downloaded `hgkaz` dataset. It produces all 19 refined value scores, the five primary SimSocieties values, respondent-bootstrap confidence intervals, raw-item reliability diagnostics, a chart, and audit files.

## Run

You can run the main Python file directly from your editor, or use this Windows runner:

```powershell
.\run_analysis.ps1
```

With Python and the dependencies in `requirements.txt` installed, the equivalent direct command is:

```powershell
python analyze_human_values.py
```

The default inputs are `source/db.csv` and `source/Syntax.R`. The original files are read only. Results are written to `results/`. For different locations:

```powershell
python analyze_human_values.py --data "path/to/db.csv" --syntax "path/to/Syntax.R" --output "path/to/results" --bootstrap 10000 --seed 20261112
```

The analysis uses NumPy and Python's built-in CSV reader. It does not require pandas or a Codex-specific Python environment. This avoids loading the pandas component blocked by Windows Application Control on this computer; no security settings are changed.

Use `--no-plot` to run with only NumPy. JSON records the actual package versions, input hashes, code hash, random seeds and scoring details. The time field changes on rerun; numeric output is reproducible within the recorded environment and settings.

`--plot-only` renders the existing CSV results without recomputing statistics. This permits separate analysis and plotting environments; their versions are recorded separately when this route is used.

## Analysis choices

- Main reference: all complete, valid PVQ responses, without exclusion by sex category. All 719 supplied records have complete responses coded as integers from 1 to 6.
- Sensitivity analysis: the source paper's `sex != 2` subset, producing 713 respondents. This is a comparison of sample selection, not a reproduction of the paper's full statistical analysis.
- Scoring: each value's three-item mean minus that person's all-57-item mean (MRAT). Do not standardize by the person's standard deviation. All 19 values are retained; the five designated primary in the current project design are flagged separately.
- The item mapping matches `PVQ_groups_narrow` in the downloaded `Syntax.R` and Schwartz's author-uploaded 2016 scoring key. The source paper specifies higher scores as greater similarity. No reverse scoring is applied to PVQ responses.
- Missing data: complete-case scoring, with no imputation. There are no missing PVQ cells in this download. Unexpected nonnumeric or invalid codes stop processing for inspection.
- Confidence intervals: 10,000 resamples of whole respondents, jointly across values; pointwise 2.5th and 97.5th percentiles. Main seed 20261112; subset seed 20261113. These intervals do not account for recruitment bias or language differences.
- Cronbach's alpha: computed from each value's three uncentered items as a descriptive reliability diagnostic. It is not a validity test and no automatic cutoff is used.
- Response repetition is reported in the audit without adopting an unverified exclusion cutoff. Original source identifiers, IP addresses, timestamps and dark-factor responses are omitted from derived respondent outputs.

## Files to use

- `results/human_reference_primary_five.csv`: five primary values, means, SDs, medians and confidence intervals.
- `results/human_reference_all_respondents.csv`: corresponding full 19-value reference.
- `results/human_reference_profile.png`: all 19 centered means with pointwise intervals.
- `results/human_reference.json`: machine-readable benchmark, audit and provenance for later agent comparison.
- `results/human_reference_paper_subset.csv` and `results/subset_sensitivity.csv`: 713-person sensitivity results and differences from the main reference.
- `results/respondent_value_scores.csv`: derived raw and centered value scores with source-row numbers only.
- `results/respondent_audit.csv`, `results/item_audit.csv` and `results/item_value_mapping.csv`: processing checks and item mapping.

Positive centered scores indicate above-person-average relative priority. Negative scores indicate below-person-average priority; they do not mean opposition to a value. Human-agent comparisons must use matching instruments, response coding and scoring, and must retain uncertainty across independent simulation runs.

## Sources and remaining checks

- Data and authors' code: https://osf.io/hgkaz/
- Source paper: https://doi.org/10.1027/1614-0001/a000439
- Official instrument repository: https://scholarworks.gvsu.edu/orpc/vol2/iss2/9/
- Scoring instructions, author-uploaded text successfully inspected: https://www.researchgate.net/publication/308166496_Coding_and_analyzing_PVQ-RR_data_instructions_for_the_revised_Portrait_Values_Questionnaire

The archive supplied `db.csv` and `Syntax.R`, without a codebook, licence, or questionnaire wording. Do not treat this output as a completed audit of reuse terms or questionnaire administration. Check repository reuse terms before redistributing source data. Keep the original data local; it contains identifiers and IP-address fields. The chart and tables describe a German volunteer reference sample, not population norms or human performance in the simulated task. German-versus-English administration and human-agent measurement comparability remain study-level issues. Selecting this as the final scientific reference remains a separate protocol decision.
