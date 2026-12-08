# German PVQ-RR reference

The study used 719 German volunteer questionnaires deposited at https://osf.io/hgkaz/. The source paper is https://doi.org/10.1027/1614-0001/a000439. The English questionnaire forms are in the parent folder. The simulated residents used the English male form.

The supplied source/db.csv retains all 719 rows, the 57 questionnaire items, and the sex code used for the 713-person sensitivity comparison. It omits source identifiers, IP addresses, timestamps, and unrelated demographics and responses. The submitted CSV hash therefore differs from the original. The original Syntax.R file in source/ supplies the authors’ item mapping. Use the project’s Python scoring script with the questionnaire-only input.

The original results in results/ include all 19 centered means, the five study values, the sensitivity check, and the respondent audit. ORIGINAL_METHOD_NOTES.md records how the original deposit was processed. Auxiliary checks involving excluded demographic fields are available as archived summaries.

To reproduce the scoring, install requirements.txt and run this command from the Human_Reference folder.

    python analyze_human_values.py --output reproduced_results --no-plot

The reproduced questionnaire scoring tables match the archived ones. A separate output directory preserves the submission results.
