#!/usr/bin/env python3
"""Make CSV tables and an offline HTML report; Python standard library only."""
import argparse
import collections
import csv
import html
import json
import os
from pathlib import Path
import statistics
from common import ROOT, read_jsonl, digest

STYLE = """body{font:16px system-ui,sans-serif;max-width:1200px;margin:40px auto;padding:0 24px;color:#183047;background:#fafcff}h1,h2{color:#0b5264}table{border-collapse:collapse;width:100%;margin:18px 0;font-size:14px}th,td{border:1px solid #ccdbe1;padding:8px;text-align:left}th{background:#e3f0f3}tr:nth-child(even){background:#f1f6f8}.note{background:#fff2d4;padding:18px;border-radius:8px}a{color:#08758a}.bar{display:inline-block;height:12px;background:#128296;vertical-align:middle}code{background:#e7eef2;padding:2px 4px}p{line-height:1.65}"""

def save_csv(path, rows):
    if not rows:
        path.write_text("")
        return
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

def table(rows):
    if not rows:
        return "<p>No rows available.</p>"
    head = "".join(f"<th>{html.escape(str(k))}</th>" for k in rows[0])
    body = "".join("<tr>" + "".join(f"<td>{html.escape(str(v))}</td>" for v in row.values()) + "</tr>" for row in rows)
    return f"<div style='overflow:auto'><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>"

def page(title, body):
    return f"<!doctype html><html lang='en'><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>{html.escape(title)}</title><style>{STYLE}</style><h1>{html.escape(title)}</h1>{body}</html>"

def analyze(folder):
    manifest = json.loads((folder / "manifest.json").read_text())
    schedule = read_jsonl(folder / "schedule.jsonl")
    if digest(schedule) != manifest["schedule_sha256"]:
        raise ValueError(f"Saved schedule changed in {folder}")
    responses = read_jsonl(folder / "responses.jsonl")
    observed = {r["trial_id"]: r for r in responses}
    if len(observed) != len(responses):
        raise ValueError(f"Duplicate responses in {folder}")
    planned_ids = {r["trial_id"] for r in schedule}
    if not observed.keys() <= planned_ids:
        raise ValueError(f"Unknown response IDs in {folder}")
    groups = collections.defaultdict(list)
    cells = collections.defaultdict(list)
    for row in schedule:
        result = observed.get(row["trial_id"])
        groups[row["persona"], row["axis"]].append((row, result))
        cells[row["persona"], row["axis"], row["case_id"], row["persona_wording"], row["task_wording"], row["target_letter"]].append((row, result))
    common = dict(mode=manifest["mode"], model=manifest["model"]["id"], stage=manifest["stage"], run=folder.name)
    summaries = []
    for (persona, axis), pairs in sorted(groups.items()):
        completed = [r for _, r in pairs if r is not None]
        good = [r for r in completed if r["valid"]]
        targets = sum(r["target_chosen"] for r in good)
        latencies = [r["elapsed_seconds"] for r in completed]
        n = len(pairs)
        summaries.append(dict(common, persona=persona, axis=axis, scheduled=n,
                              completed=len(completed), valid=len(good), invalid=len(completed)-len(good),
                              not_run=n-len(completed), truncated=sum(r["finish_reason"] == "length" for r in completed),
                              target_rate_valid=round(targets/len(good), 4) if good else "",
                              valid_fraction_completed=round(len(good)/len(completed), 4) if completed else "",
                              target_rate_lower_all_planned=round(targets/n, 4),
                              target_rate_upper_all_planned=round((targets+n-len(good))/n, 4),
                              median_seconds=round(statistics.median(latencies), 3) if latencies else ""))
    cell_rows = []
    cell_rates = {}
    for key, pairs in sorted(cells.items()):
        good = [r for _, r in pairs if r is not None and r["valid"]]
        persona, axis, case, pw, tw, letter = key
        rate = sum(r["target_chosen"] for r in good)/len(good) if good else None
        if rate is not None:
            cell_rates[key] = rate
        cell_rows.append(dict(common, persona=persona, axis=axis, case_id=case,
                              persona_wording=pw, task_wording=tw, target_letter=letter,
                              scheduled=len(pairs), valid=len(good), target_rate_valid=round(rate,4) if rate is not None else ""))
    contrasts = []
    specs = [("horizon", "P1", "P3"), ("horizon", "P2", "P4"),
             ("social", "P1", "P2"), ("social", "P3", "P4")]
    specs += [(axis, p, "P0") for axis in ["horizon", "social"] for p in ["P1", "P2", "P3", "P4"]]
    for axis, a, b in specs:
        aa = {k[1:]: v for k,v in cell_rates.items() if k[0] == a and k[1] == axis}
        bb = {k[1:]: v for k,v in cell_rates.items() if k[0] == b and k[1] == axis}
        both = sorted(aa.keys() & bb.keys())
        differences = [aa[k]-bb[k] for k in both]
        contrasts.append(dict(common, axis=axis, contrast=f"{a} minus {b}", matched_cells=len(both),
                              mean_matched_difference=round(statistics.mean(differences),4) if differences else ""))
    # Preserve every scheduled trial, including those not yet run, in the spreadsheet export.
    flat = []
    for row in schedule:
        r = observed.get(row["trial_id"], {})
        flat.append(dict(common, **{k: row[k] for k in ["trial_id","persona","axis","case_id","persona_wording","task_wording","repetition","target_letter","seed"]},
                         status="valid" if r.get("valid") else "invalid" if r else "not_run",
                         choice=r.get("choice"), target_chosen=r.get("target_chosen"),
                         finish_reason=r.get("finish_reason"), elapsed_seconds=r.get("elapsed_seconds"),
                         generated_tokens=r.get("generated_tokens"), parse_error=r.get("parse_error"),
                         prompt=row["prompt"], rendered_prompt=r.get("rendered_prompt", ""),
                         raw_output=r.get("raw_output", "")))
    save_csv(folder / "summary.csv", summaries)
    save_csv(folder / "case_summary.csv", cell_rows)
    save_csv(folder / "contrasts.csv", contrasts)
    save_csv(folder / "responses.csv", flat)
    warning = "<p class='note'><strong>MOCK SOFTWARE TEST DATA: no model findings.</strong></p>" if manifest["mode"] == "MOCK" else ""
    body = warning + f"<p>Completed {len(responses)} of {len(schedule)} planned responses. Invalid answers are retained and excluded from valid-choice rates. Unrun trials remain visible.</p>"
    body += "<p><strong>Horizon:</strong> target = delayed payment. <strong>Social:</strong> target = socially approved, lower-payoff token. P0 neutral; P1 long/high; P2 long/low; P3 short/high; P4 short/low.</p>"
    body += "<h2>How to read the results</h2><p>First inspect completion, valid output and truncation. Then compare P1 with P3 and P2 with P4 on horizon, and P1 with P2 and P3 with P4 on social approval. Positive contrasts agree with the intended direction. Zero or negative effects are legitimate findings. No automatic pass/fail threshold or significance claim is made.</p>"
    body += "<p>These are one-turn choices on designed cases, not independent societies or proof of stable human personality. Rates are descriptive and conditional on valid answers. Lower/upper bounds show the extreme possibilities if every invalid or unrun trial were a non-target/target choice. Small smoke results are engineering checks only; inspect case, wording and A/B-order breakdowns before interpreting pilot effects.</p>"
    body += "<h2>Persona summaries</h2>" + table(summaries)
    body += "<h2>Matched contrasts</h2><p>Equal-weight differences across shared case/wording/option-position cells with at least one valid response in each persona. Missing cells are omitted and their number is reported. This does not remove bias caused by invalid outputs.</p>" + table(contrasts)
    body += "<h2>Detailed downloads</h2><p><a href='responses.csv'>Every planned trial (CSV)</a> | <a href='case_summary.csv'>Case, wording and option-position table</a> | <a href='responses.jsonl'>Raw append-only JSONL</a> | <a href='manifest.json'>Protocol and settings</a></p>"
    (folder / "report.html").write_text(page(f"{common['model']} / {common['stage']} / {common['run']}", body))
    return summaries, contrasts

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--results-root", type=Path, default=Path(os.environ.get("SIMSOC_RESULTS", str(ROOT/"results"))))
    p.add_argument("--output", type=Path)
    p.add_argument("--include-mock", action="store_true")
    args = p.parse_args()
    out = args.output or args.results_root.parent/"exports"
    out.mkdir(parents=True, exist_ok=True)
    summaries, contrasts, links, errors = [], [], [], []
    for manifest in sorted(args.results_root.glob("*/*/*/manifest.json")):
        folder = manifest.parent
        if folder.relative_to(args.results_root).parts[0] == "MOCK" and not args.include_mock:
            continue
        try:
            ss, cc = analyze(folder)
            summaries.extend(ss)
            contrasts.extend(cc)
            href = Path(os.path.relpath(folder/"report.html", out)).as_posix()
            links.append(f"<li><a href='{html.escape(href,quote=True)}'>{html.escape(str(folder.relative_to(args.results_root)))}</a></li>")
        except (ValueError, KeyError, OSError) as e:
            errors.append(f"{folder}: {e}")
    save_csv(out/"all_model_summary.csv", summaries)
    save_csv(out/"all_model_contrasts.csv", contrasts)
    body = "<p>Runs and stages remain separate; no automatic pooling or model ranking. Open a run to inspect failures, task rates and matched persona comparisons.</p>"
    body += "<p><a href='all_model_summary.csv'>All model summaries (CSV)</a> | <a href='all_model_contrasts.csv'>All contrasts (CSV)</a></p><ul>" + "".join(links) + "</ul>"
    if not links:
        body += "<p>No eligible runs found yet. Submit a model job first. Mock data requires --include-mock.</p>"
    if errors:
        body += "<h2>Read errors</h2>" + "".join(f"<p>{html.escape(e)}</p>" for e in errors)
    (out/"index.html").write_text(page("SimSocieties personality checks", body))
    print(f"Reports: {out/'index.html'} ({len(links)} runs; {len(errors)} errors)")
    if errors:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
