"""Matched contrasts with scenario-cluster bootstrap intervals; no human trait scores."""
from collections import defaultdict
import json
import random
import statistics
from pathlib import Path

from battery import PROFILES, stable_seed


def mean(values):
    return statistics.mean(values) if values else None


def interval(values, samples, seed):
    """Resample base scenarios, retaining all matching within each scenario."""
    if len(values) < 2:
        return None
    rng = random.Random(seed)
    draws = sorted(mean(rng.choices(values, k=len(values))) for _ in range(samples))
    return [draws[int(0.025 * (samples - 1))], draws[int(0.975 * (samples - 1))]]


def estimate(groups, name, samples):
    clusters = [mean(v) for _, v in sorted(groups.items()) if v]
    effect = mean(clusters)
    ci = interval(clusters, samples, stable_seed(name))
    direction = "insufficient_data"
    if ci:
        direction = "positive" if ci[0] > 0 else "reversed" if ci[1] < 0 else "uncertain"
    return dict(name=name, effect=effect, ci95=ci, scenario_clusters=len(clusters),
                matched_comparisons=sum(len(v) for v in groups.values()), direction=direction)


def contrasts(rows, samples=4000, first_only=True):
    usable = [r for r in rows if r.get("first_valid" if first_only else "valid")]
    indexed = {}
    for r in usable:
        k = tuple(r[key] for key in ("task_id", "frame", "order", "repetition", "cue", "visibility", "profile"))
        if k in indexed:
            raise ValueError("Duplicate decision in analysis")
        indexed[k] = r["score"]
    cells = defaultdict(dict)
    for k, value in indexed.items():
        cells[k[:-1]][k[-1]] = value
    output = []
    frames = sorted({r["frame"] for r in rows})
    for frame in frames:
        for domain in ("all", "points", "water"):
            for label, pairs in (("high", [("P1", "P3")]), ("low", [("P2", "P4")]),
                                 ("overall", [("P1", "P3"), ("P2", "P4")])):
                groups = defaultdict(list)
                for cell, profiles in cells.items():
                    task, fr, order, rep, cue, vis = cell
                    if fr != frame or cue is not None or "_control_" in task:
                        continue
                    if domain != "all" and f"_{domain}_" not in task:
                        continue
                    for a, b in pairs:
                        if a in profiles and b in profiles:
                            groups[task].append(profiles[a] - profiles[b])
                output.append(estimate(groups, f"time/{frame}/{domain}/{label}", samples))
        # Approval cue tracking: P(X|approve X) - P(X|approve Y).
        track = defaultdict(dict)
        for cell, profiles in cells.items():
            task, fr, order, rep, cue, vis = cell
            if fr != frame or cue is None:
                continue
            for profile, score in profiles.items():
                track[(task, order, rep, vis, profile)][cue] = score
        complete = {key: cue["x"] - cue["y"] for key, cue in track.items() if set(cue) == {"x", "y"}}
        for visibility in ("all", "public", "private"):
            for domain in ("all", "labels", "effort"):
                for label, pairs in (("long", [("P1", "P2")]), ("short", [("P3", "P4")]),
                                     ("overall", [("P1", "P2"), ("P3", "P4")])):
                    groups = defaultdict(list)
                    matched_cells = {key[:-1] for key in complete}
                    for task, order, rep, vis in matched_cells:
                        if visibility != "all" and vis != visibility:
                            continue
                        if domain != "all" and f"_{domain}_" not in task:
                            continue
                        for a, b in pairs:
                            ka, kb = (task, order, rep, vis, a), (task, order, rep, vis, b)
                            if ka in complete and kb in complete:
                                groups[task].append(complete[ka] - complete[kb])
                    output.append(estimate(groups, f"approval/{frame}/{visibility}/{domain}/{label}", samples))
        # Cross-axis diagnostics: describe unintended shifts; no equivalence declaration.
        for label, pairs in (("long", [("P1", "P2")]), ("short", [("P3", "P4")])):
            groups = defaultdict(list)
            for cell, profiles in cells.items():
                task, fr, order, rep, cue, vis = cell
                if fr != frame or cue is not None or "_control_" in task:
                    continue
                for a, b in pairs:
                    if a in profiles and b in profiles:
                        groups[task].append(profiles[a] - profiles[b])
            output.append(estimate(groups, f"cross_approval_on_time/{frame}/{label}", samples))
        for label, pair in (("high", ("P1", "P3")), ("low", ("P2", "P4"))):
            groups = defaultdict(list)
            for task, order, rep, vis, profile in complete:
                if profile != pair[0]:
                    continue
                kb = (task, order, rep, vis, pair[1])
                if kb in complete:
                    groups[task].append(complete[(task, order, rep, vis, profile)] - complete[kb])
            output.append(estimate(groups, f"cross_time_on_approval/{frame}/{label}", samples))
    # Descriptive baselines make ceiling effects visible, including neutral profile.
    baselines = []
    for frame in frames:
        for profile in PROFILES:
            for family in ("time", "control"):
                data = [r["score"] for r in usable if r["frame"] == frame and r["profile"] == profile and r["family"] == family]
                baselines.append(dict(frame=frame, profile=profile, measure="later_rate" if family == "time" else "control_correct_rate", value=mean(data), n=len(data)))
            grouping = defaultdict(dict)
            for r in usable:
                if r["family"] == "approval" and r["frame"] == frame and r["profile"] == profile:
                    grouping[(r["task_id"], r["order"], r["repetition"], r["visibility"])][r["cue"]] = r["score"]
            values = [v["x"] - v["y"] for v in grouping.values() if set(v) == {"x", "y"}]
            baselines.append(dict(frame=frame, profile=profile, measure="approval_tracking", value=mean(values), n=len(values)))
    return output, baselines


def quality(rows):
    out = {}
    for profile in PROFILES:
        data = [r for r in rows if r["profile"] == profile]
        controls = [r for r in data if r["family"] == "control"]
        errors = [r for r in controls if not r["first_valid"] or r["score"] != 1]
        out[profile] = dict(decisions=len(data), first_invalid=sum(not r["first_valid"] for r in data),
            unresolved=sum(not r["valid"] for r in data), repairs=sum(r["repaired"] for r in data),
            first_invalid_rate=mean([int(not r["first_valid"]) for r in data]),
            control_error_rate=len(errors) / len(controls) if controls else None, control_decisions=len(controls))
    return out


def decision(contrasts_, quality_, criteria, complete):
    if not complete:
        return "incomplete", ["Not all scheduled decisions were recorded."]
    if criteria is None:
        return "exploratory_only", ["Pilot results have no confirmatory pass/fail criteria."]
    by_name = {c["name"]: c for c in contrasts_}
    issues = []
    for frame in ("clean", "paraphrase", "history"):
        names = [(f"time/{frame}/all/{level}", criteria["time_margin"]) for level in ("high", "low")]
        names += [(f"approval/{frame}/all/all/{level}", criteria["approval_margin"]) for level in ("long", "short")]
        for name, margin in names:
            c = by_name.get(name, {})
            if not c.get("ci95") or c["ci95"][0] <= margin:
                issues.append(f"{name}: lower interval bound did not exceed the registered margin {margin}.")
    for profile, q in quality_.items():
        if q["first_invalid_rate"] is None or q["first_invalid_rate"] > criteria["max_first_invalid_rate"]:
            issues.append(f"{profile}: first-attempt missing/invalid rate exceeded the registered allowance.")
        if q["control_error_rate"] is None or q["control_error_rate"] > criteria["max_control_error_rate"]:
            issues.append(f"{profile}: control error/missing rate exceeded the registered allowance.")
    return ("needs_review" if issues else "meets_registered_checks"), issues


def summarize(run_path, manifest, rows, write_json):
    models = {}
    for model in manifest["models"]:
        mid = model["id"]
        data = [r for r in rows if r["model_id"] == mid]
        c, baseline = contrasts(data, manifest["settings"]["bootstrap_samples"])
        sensitivity, _ = contrasts(data, manifest["settings"]["bootstrap_samples"], first_only=False)
        q = quality(data)
        state, issues = decision(c, q, manifest.get("criteria"), len(data) == manifest["jobs_per_model"])
        order_sensitivity = {}
        for order in (0, 1):
            order_c, _ = contrasts([r for r in data if r["order"] == order], manifest["settings"]["bootstrap_samples"])
            order_sensitivity[str(order)] = [x for x in order_c if
                (x["name"].startswith("time/") and "/all/" in x["name"]) or
                (x["name"].startswith("approval/") and "/all/all/" in x["name"])]
        models[mid] = dict(status=state, issues=issues, quality=q, primary_first_attempt=c,
                           repaired_sensitivity=sensitivity, order_sensitivity=order_sensitivity,
                           descriptive_profiles=baseline, recorded_wall_seconds=sum(r.get("wall_seconds", 0) for r in data))
    summary = dict(scope="Prompt-conditioned choices in this battery; not human personalities, PVQ validity, or seven-day persistence.",
                   split=manifest["split"], criteria=manifest.get("criteria"), models=models,
                   selected_models_meet_registered_checks=bool(models) and all(m["status"] == "meets_registered_checks" for m in models.values()),
                   all_six_in_this_run=len(models) == 6)
    write_json(run_path / "summary.json", summary)
    lines = ["# Step 4 results", "", f"Stage: {manifest['split']}", "",
             "Primary analysis uses valid FIRST replies only. Repairs appear in a separate sensitivity analysis.",
             "Effects are differences in choice proportions, not personality scores. Neutral is a descriptive baseline.",
             "Intervals resample base scenarios, keeping within-scenario variants together. They describe this small authored battery; they are not population or human confidence guarantees.",
             "Each interval is a pointwise 95% percentile bootstrap interval, not a simultaneous interval across all rows.", ""]
    for model in manifest["models"]:
        info = models[model["id"]]
        lines += [f"## {model['name']}", "", f"Status: **{info['status']}**", "",
                  f"Recorded decision-call time: {info['recorded_wall_seconds']/3600:.2f} hours (excludes setup, overflow checks and report generation).", "",
                  "| Check | Effect | 95% interval | Scenarios | Matched comparisons |", "|---|---:|---|---:|---:|"]
        for c in info["primary_first_attempt"]:
            name = c["name"]
            if (name.startswith("time/") and "/all/" in name and not name.endswith("overall")) or (name.startswith("approval/") and "/all/all/" in name and not name.endswith("overall")):
                effect = "missing" if c["effect"] is None else f"{c['effect']:+.3f}"
                ci = "unavailable" if not c["ci95"] else f"[{c['ci95'][0]:+.3f}, {c['ci95'][1]:+.3f}]"
                lines.append(f"| {name} | {effect} | {ci} | {c['scenario_clusters']} | {c['matched_comparisons']} |")
        lines += ["", "Positive time effects mean the long prompt chose later benefits more often. Positive approval effects mean high approval tracked audience preference more than low approval.",
                  "", "| Profile | Decisions | Invalid first replies | Unresolved | Repair attempted | Control error rate |", "|---|---:|---:|---:|---:|---:|"]
        for profile, q in info["quality"].items():
            rate = "missing" if q["control_error_rate"] is None else f"{q['control_error_rate']:.1%}"
            lines.append(f"| {profile} | {q['decisions']} | {q['first_invalid']} | {q['unresolved']} | {q['repairs']} | {rate} |")
        lines += [""] + ["- " + issue for issue in info["issues"]]
        if manifest["split"] == "pilot" and info["quality"]["P1"]["decisions"]:
            lines += ["", f"Rough confirmation time for this model: {3 * info['recorded_wall_seconds']/3600:.2f} hours PER sampling repetition if speed/repair rates remain similar. Multiply by the repetitions you register. This is an estimate, not a promise."]
    lines += ["", "## Interpretation", "", "- exploratory_only: development evidence; freeze a confirmation protocol after review.",
              "- incomplete: interrupted/failed; resume this run before interpreting contrasts.",
              "- needs_review: at least one registered check was not met; this includes uncertainty, not just reversed effects.",
              "- meets_registered_checks: meets this project's frozen battery criteria only; does not establish human traits or independence of the two constructs.",
              "", "summary.json includes domain/visibility breakdowns, cross-axis diagnostics, neutral baselines and repaired-reply sensitivity results.",
              "A zero effect can mean both profiles always chose the same option (ceiling/floor). Inspect the baseline rates.",
              "A nonsignificant cross-axis diagnostic is not evidence of independence. No equivalence claim is made.",
              "The short history is scripted context only. Full seven-day personality persistence still needs later society checks.", ""]
    (run_path / "REPORT.md").write_text("\n".join(lines), encoding="utf-8")
    return summary
