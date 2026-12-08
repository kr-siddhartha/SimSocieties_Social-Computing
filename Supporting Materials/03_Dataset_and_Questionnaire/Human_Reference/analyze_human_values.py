"""Reproduce the SimSocieties descriptive human PVQ-RR reference.

No training, factor-score fitting, demographic weighting, or imputation.
Original source files are read only. Outputs exclude original identifiers,
IP addresses, timestamps, and the unrelated dark-factor questionnaire.
"""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import platform
import re

import numpy as np

HERE = Path(__file__).resolve().parent


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_key(path, syntax):
    key = json.loads(Path(path).read_text(encoding="utf-8"))
    values = key["values"]
    items = [item for value in values for item in value["items"]]
    if len(values) != 19 or any(len(v["items"]) != 3 for v in values):
        raise ValueError("The key must contain 19 values with three items each.")
    if sorted(items) != list(range(1, 58)):
        raise ValueError("The key must partition items 1–57 exactly once.")
    text = Path(syntax).read_text(encoding="utf-8-sig")
    match = re.search(r"PVQ_groups_narrow\s*<-\s*list\((.*?)\n\)", text, re.S)
    if not match:
        raise ValueError("Cannot locate PVQ_groups_narrow in the source Syntax.R.")
    r_key = {
        name: [int(x.strip()) for x in numbers.split(",")]
        for name, numbers in re.findall(r"(\w+)\s*=\s*c\(([^)]+)\)", match.group(1))
    }
    if len(r_key) != 19:
        raise ValueError("Expected exactly 19 source-script value definitions.")
    for value in values:
        if r_key.get(value["r_name"]) != value["items"]:
            raise ValueError(f"Source-script mapping mismatch: {value['id']}")
    return key


def score_items(items, values):
    mrat = items.mean(axis=1)
    raw = np.column_stack([
        items[:, np.array(value["items"]) - 1].mean(axis=1)
        for value in values
    ])
    return mrat, raw, raw - mrat[:, None]


def bootstrap_mean_ci(scores, repetitions, seed):
    """Percentile intervals; resample respondents jointly across all values."""
    if repetitions < 100:
        raise ValueError("Use at least 100 bootstrap repetitions.")
    rng = np.random.Generator(np.random.PCG64(seed))
    means = np.empty((repetitions, scores.shape[1]))
    for start in range(0, repetitions, 100):
        end = min(start + 100, repetitions)
        indices = rng.integers(0, len(scores), size=(end-start, len(scores)))
        means[start:end] = scores[indices].mean(axis=1)
    return np.quantile(means, [0.025, 0.975], axis=0, method="linear")


def summarize(items, values, repetitions, seed):
    _, raw, centered = score_items(items, values)
    bounds = bootstrap_mean_ci(centered, repetitions, seed)
    rows = []
    for j, value in enumerate(values):
        x = items[:, np.array(value["items"]) - 1]
        total_variance = x.sum(axis=1).var(ddof=1)
        # Raw, unstandardized coefficient alpha on the uncentered item responses.
        alpha = 1.5 * (1 - x.var(axis=0, ddof=1).sum() / total_variance) if total_variance > 0 else None
        rows.append({
            "value_id": value["id"], "value": value["label"],
            "primary": value["primary"], "n": len(items),
            "items": ";".join(map(str, value["items"])),
            "raw_mean": float(raw[:, j].mean()),
            "centered_mean": float(centered[:, j].mean()),
            "centered_sd": float(centered[:, j].std(ddof=1)),
            "centered_median": float(np.median(centered[:, j])),
            "centered_q25": float(np.quantile(centered[:, j], 0.25)),
            "centered_q75": float(np.quantile(centered[:, j], 0.75)),
            "ci95_low": float(bounds[0, j]), "ci95_high": float(bounds[1, j]),
            "cronbach_alpha_uncentered_items": float(alpha) if alpha is not None else None,
        })
    for row in rows:
        row["rank_centered_mean"] = 1 + sum(other["centered_mean"] > row["centered_mean"] for other in rows)
    return rows


def write_table(path, rows):
    """Write plain UTF-8 CSV tables without loading pandas or its native DLLs."""
    if not rows:
        raise ValueError(f"Cannot write an empty table: {path}")
    with Path(path).open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def optional_number(value):
    """Treat empty tokens as missing; reject unexpected nonnumeric codes."""
    text = str(value).strip() if value is not None else ""
    if text.lower() in {"", "na", "n/a", "nan", "null", "none"}:
        return float("nan")
    return float(text)


def load_responses(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        fields = reader.fieldnames or []
        if len(fields) != len(set(fields)):
            raise ValueError("Duplicate CSV column names: inspect the source file.")
        expected = [f"PVQ_{i}" for i in range(1, 58)]
        actual = [column for column in fields if column.startswith("PVQ_")]
        if set(expected) != set(actual) or len(actual) != 57:
            raise ValueError("Expected exactly PVQ_1 through PVQ_57.")
        if "sex" not in fields:
            raise ValueError("Need sex column for the source-paper sensitivity subset.")
        data = list(reader)
    if not data:
        raise ValueError("The source dataset has no respondent records.")
    if any(None in row or any(value is None for value in row.values()) for row in data):
        raise ValueError("A CSV row has a different number of fields than the header.")
    try:
        q = np.array([[optional_number(row[column]) for column in expected] for row in data], dtype=float)
        sex = np.array([optional_number(row["sex"]) for row in data], dtype=float)
    except ValueError as error:
        raise ValueError("Unexpected nonnumeric response or sex code: inspect the source coding.") from error
    invalid = ~np.isnan(q) & ~np.isin(q, np.arange(1, 7))
    if invalid.any():
        raise ValueError("Unexpected out-of-range PVQ responses: inspect coding before scoring.")
    complete = ~np.isnan(q).any(axis=1)
    paper_subset = complete & ~np.isnan(sex) & (sex != 2)
    return data, expected, q, invalid, complete, paper_subset


def verify_arithmetic(items, values):
    """Known-answer checks plus an independent integer-sum calculation."""
    constant = np.full((1, 57), 4.0)
    np.testing.assert_allclose(score_items(constant, values)[2], 0, atol=1e-12)
    known = np.ones((1, 57))
    known[:, np.array(values[0]["items"]) - 1] = 6
    known_scores = score_items(known, values)[2]
    np.testing.assert_allclose(known_scores[0, 0], 90/19, atol=1e-12)
    np.testing.assert_allclose(known_scores[0, 1:], -5/19, atol=1e-12)
    _, _, centered = score_items(items, values)
    independent = []
    for row in items.astype(int).tolist():
        total = sum(row)
        independent.append([
            (19 * sum(row[i-1] for i in value["items"]) - total) / 57
            for value in values
        ])
    np.testing.assert_allclose(centered, independent, atol=1e-12, rtol=0)
    np.testing.assert_allclose(centered.sum(axis=1), 0, atol=1e-12)
    np.testing.assert_allclose(centered.mean(axis=0).sum(), 0, atol=1e-12)
    return {
        "known_answer_constant_response": "passed",
        "known_answer_one_value_elevated": "passed",
        "independent_integer_arithmetic_all_respondents": "passed",
        "within_person_centered_sum_zero": "passed",
        "max_absolute_centered_sum": float(np.abs(centered.sum(axis=1)).max()),
    }


def make_plot(summary, output):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    records = summary if isinstance(summary, list) else summary.to_dict(orient="records")
    ordered = sorted(records, key=lambda row:float(row["centered_mean"]))
    fig, ax = plt.subplots(figsize=(11, 9))
    fig.patch.set_facecolor("#faf9f6")
    ax.set_facecolor("#faf9f6")
    for j, row in enumerate(ordered):
        color = "#006c70" if str(row["primary"]).lower() == "true" else "#787e85"
        mean, low, high = [float(row[k]) for k in ["centered_mean","ci95_low","ci95_high"]]
        ax.errorbar(mean, j,
                    xerr=[[mean-low], [high-mean]],
                    fmt="o", color=color, capsize=3, markersize=6, lw=1.5)
    ax.set_yticks(range(len(ordered)), [row["value"] for row in ordered])
    ax.axvline(0, color="#999999", lw=0.9, linestyle="--")
    ax.set_xlabel("Centered score: value item mean minus the person's 57-item mean", labelpad=12)
    ax.grid(axis="x", alpha=0.15)
    ax.set_axisbelow(True)
    for spine in ["top", "right", "left"]:
        ax.spines[spine].set_visible(False)
    ax.tick_params(axis="y", length=0, pad=10)
    fig.suptitle("Human value reference profile", x=0.04, y=0.985, va="top", ha="left", fontsize=19, fontweight="bold")
    fig.text(0.04, 0.925,
             f"German volunteer sample · n = {int(ordered[0]['n'])} · unweighted\n"
             "Points show sample means; bars show pointwise 95% respondent-bootstrap intervals.",
             fontsize=10, color="#4d555b", linespacing=1.7, va="top")
    fig.text(0.04, 0.035,
             "Teal marks the five primary SimSocieties values. Gray marks secondary values.\n"
             "Scores describe relative priorities in this sample. Intervals do not account for recruitment bias.",
             fontsize=9, color="#4d555b", linespacing=1.6)
    fig.subplots_adjust(left=0.31, right=0.96, top=0.83, bottom=0.16)
    fig.savefig(output, dpi=180, facecolor=fig.get_facecolor())
    plt.close(fig)
    return matplotlib.__version__


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=HERE / "source" / "db.csv")
    parser.add_argument("--syntax", type=Path, default=HERE / "source" / "Syntax.R")
    parser.add_argument("--key", type=Path, default=HERE / "scoring_key.json")
    parser.add_argument("--output", type=Path, default=HERE / "results")
    parser.add_argument("--bootstrap", type=int, default=10000)
    parser.add_argument("--seed", type=int, default=20261112)
    parser.add_argument("--no-plot", action="store_true")
    parser.add_argument("--plot-only", action="store_true", help="Render existing results without recomputing statistics")
    args = parser.parse_args()
    if args.plot_only:
        with (args.output / "human_reference_all_respondents.csv").open(encoding="utf-8",newline="") as handle:
            summary = list(csv.DictReader(handle))
        version = make_plot(summary, args.output / "human_reference_profile.png")
        reference_path = args.output / "human_reference.json"
        reference = json.loads(reference_path.read_text(encoding="utf-8"))
        reference["chart_runtime"] = {"python":platform.python_version(), "matplotlib":version}
        reference_path.write_text(json.dumps(reference,indent=2,ensure_ascii=False,allow_nan=False),encoding="utf-8")
        print("Rendered existing reference profile; statistics unchanged.")
        return
    key = load_key(args.key, args.syntax)
    values = key["values"]
    # All filtering rules are explicit here, before any profile is calculated:
    # retain complete valid PVQ responses; do not exclude by demographic category.
    data, expected, q, invalid, complete, paper_subset = load_responses(args.data)
    if complete.sum() < 2:
        raise ValueError("At least two complete questionnaires are required.")
    if paper_subset.sum() < 2:
        raise ValueError("Source-paper subset has fewer than two valid respondents.")
    items = q[complete]
    checks = verify_arithmetic(items, values)
    checks["source_R_key_matches_all_19_values"] = "passed"
    checks["exact_partition_of_57_items"] = "passed"
    output = args.output.resolve()
    if output == args.data.parent.resolve():
        raise ValueError("Save results separately from original source files.")
    output.mkdir(parents=True, exist_ok=True)
    main_summary = summarize(items, values, args.bootstrap, args.seed)
    subset_summary = summarize(q[paper_subset], values, args.bootstrap, args.seed+1)
    write_table(output / "human_reference_all_respondents.csv", main_summary)
    write_table(output / "human_reference_primary_five.csv", [row for row in main_summary if row["primary"]])
    write_table(output / "human_reference_paper_subset.csv", subset_summary)
    comparison = [{
        "value_id":main_row["value_id"], "value":main_row["value"],
        "all_respondents_mean":main_row["centered_mean"],
        "paper_subset_mean":subset_row["centered_mean"],
        "all_minus_paper_subset":main_row["centered_mean"]-subset_row["centered_mean"],
    } for main_row, subset_row in zip(main_summary, subset_summary)]
    write_table(output / "subset_sensitivity.csv", comparison)

    mrat, raw, centered = score_items(items, values)
    people = []
    for person, source_index in enumerate(np.flatnonzero(complete)):
        row = {"source_row":int(source_index)+1,"mrat":float(mrat[person])}
        for j, value in enumerate(values):
            row[value["id"]+"__raw"] = float(raw[person,j])
            row[value["id"]+"__centered"] = float(centered[person,j])
        people.append(row)
    write_table(output / "respondent_value_scores.csv", people)
    max_repeated = np.array([max(Counter(row[~np.isnan(row)]).values(),default=0) for row in q])
    write_table(output / "respondent_audit.csv", [{
        "source_row":i+1,"missing_items":int(np.isnan(q[i]).sum()),
        "valid_complete_questionnaire":bool(complete[i]),"included_main":bool(complete[i]),
        "included_paper_subset":bool(paper_subset[i]),"most_frequent_response_count":int(max_repeated[i]),
        "all_57_same_response":bool(max_repeated[i]==57),
    } for i in range(len(data))])
    item_audit = []
    for j,column in enumerate(expected):
        observed = q[~np.isnan(q[:,j]),j]
        item_audit.append({
            "item":column,"missing":int(np.isnan(q[:,j]).sum()),
            "minimum":float(observed.min()) if len(observed) else None,
            "maximum":float(observed.max()) if len(observed) else None,
            "mean":float(observed.mean()) if len(observed) else None,
        })
    write_table(output / "item_audit.csv", item_audit)
    write_table(output / "item_value_mapping.csv", [
        {"value_id":v["id"],"value":v["label"],"primary":v["primary"],"item":i,"column":f"PVQ_{i}"}
        for v in values for i in v["items"]
    ])

    ages = []
    for included,row in zip(complete,data):
        if included and "age" in row:
            try:
                age_value = optional_number(row["age"])
            except ValueError:
                continue
            if np.isfinite(age_value):
                ages.append(age_value)
    age = np.array(ages) if ages else None
    def counts(column):
        if column not in data[0]:
            return None
        return dict(Counter(row[column] for included,row in zip(complete,data) if included).most_common())
    audit = {
        "n_source":len(data), "n_main":int(complete.sum()),
        "n_excluded_incomplete":int((~complete).sum()),
        "n_paper_subset":int(paper_subset.sum()),
        "n_missing_pvq_cells":int(np.isnan(q).sum()),
        "n_invalid_pvq_cells":int(invalid.sum()),
        "n_all_57_same_response":int((max_repeated==57).sum()),
        "maximum_repetition_of_one_response":int(max_repeated.max()),
        "duplicate_complete_pvq_vectors":len(items)-len(set(map(tuple,items.tolist()))),
        "original_id_duplicate_count":len(data)-len({row["id"] for row in data}) if "id" in data[0] else None,
        "country_codes":counts("country"), "questionnaire_language_codes":counts("dLang"),
        "lang_codes_uninterpreted":counts("lang"), "sex_codes_uninterpreted":counts("sex"),
        "age": None if age is None else {"n":len(age),"mean":float(age.mean()),"sd":float(age.std(ddof=1)),"min":float(age.min()),"max":float(age.max())},
        "checks":checks,
        "maximum_absolute_subset_mean_difference":max(abs(row["all_minus_paper_subset"]) for row in comparison),
        "screening":"Complete valid PVQ responses; no demographic exclusions. Repetition counts are reported, without an unverified automatic cutoff. No duplicate questionnaire vectors found in this run does not verify unique people.",
    }
    versions = {"python":platform.python_version(), "numpy":np.__version__, "csv":"Python standard library"}
    if not args.no_plot:
        versions["matplotlib"] = make_plot(main_summary, output / "human_reference_profile.png")
    result = {
        "status":"Computed descriptive reference; reference-population choice, reuse terms and human-agent comparability still require study-level review.",
        "sample":"German online volunteer sample from Unethical vs. Human Values (2025)",
        "paper_url":"https://doi.org/10.1027/1614-0001/a000439",
        "repository_url":"https://osf.io/hgkaz/",
        "instrument":"PVQ-RR 57; 19 refined values",
        "scoring":key["scoring"], "response_direction":key["direction"],
        "manual_url":key["manual_url"],
        "weighting":"Equal respondent weights; no population weighting",
        "main_inclusion":"All complete valid PVQ questionnaires, including sex code 2",
        "sensitivity_inclusion":"Complete valid PVQ questionnaires with sex != 2, matching source-paper subset rule",
        "missing_data":"Complete-case scoring; no imputation. No missing PVQ responses in this source.",
        "confidence_intervals":{"method":"Pointwise 95% percentile respondent bootstrap; whole respondent vectors resampled jointly", "repetitions":args.bootstrap,"main_seed":args.seed,"subset_seed":args.seed+1,"rng":"numpy PCG64","quantile_method":"linear","scope":"Descriptive uncertainty conditional on this volunteer sampling process; not population representativeness, simultaneous intervals, or human-agent equivalence"},
        "primary_value_ids":[v["id"] for v in values if v["primary"]],
        "source_files":{path.name:{"sha256":sha256(path),"bytes":path.stat().st_size} for path in [args.data,args.syntax,args.key]},
        "code_sha256":sha256(Path(__file__)), "versions":versions,
        "created_at_utc":datetime.now(timezone.utc).isoformat(),
        "audit":audit,
        "all_respondents":main_summary,
        "paper_subset":subset_summary,
        "limitations":[
            "Convenience sample; not German population norms or a universal human target.",
            "German-language human administration; language and measurement comparability with agent assessments are not established.",
            "Original dataset reuse licence is not supplied in the downloaded archive and has not been independently confirmed.",
            "Original questionnaire text was not included in the archive; item-number mapping matches the source script and author-uploaded scoring key, but item wording and administration must be verified before agent assessment.",
            "This analysis calculates centered item means, not the source paper's CFA factor scores or its dark-factor association analyses.",
            "Questionnaire profiles do not establish human behaviour or value changes in the water-sharing task.",
        ],
    }
    (output / "human_reference.json").write_text(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False),encoding="utf-8")
    primary = [{name:row[name] for name in ["value","centered_mean","ci95_low","ci95_high"]} for row in main_summary if row["primary"]]
    print(json.dumps({"output":str(output),"n_main":audit["n_main"],"n_paper_subset":audit["n_paper_subset"],"checks":checks,"primary_values":primary},indent=2,ensure_ascii=False))


if __name__ == "__main__":
    main()
