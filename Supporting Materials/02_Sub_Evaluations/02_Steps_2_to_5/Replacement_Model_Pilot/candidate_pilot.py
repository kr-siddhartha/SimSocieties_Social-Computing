"""Local Steps 3 and 4 for the four SimSocieties replacement candidates."""
import argparse
import os
import shutil
import subprocess

import finish_step3
from gpu import driver_query, technical_check
from model_support import ROOT, lookup
import runner
from transport import Client, StudyError, check_no_truncation, read_json, utc, write_json


def download(root, cfg, models, client):
    executable = shutil.which("ollama")
    if not executable:
        raise StudyError("Ollama was not found. Install or reopen Ollama and run 01 again.")
    env = dict(os.environ, OLLAMA_HOST=cfg["base_url"])
    receipt = {}
    for model in models:
        tag = model["runtime_reference"]
        path = root / "model_locks" / (model["id"] + ".json")
        try:
            installed = lookup(client.call("/api/tags").get("models", []), tag)
            if not installed:
                print(f"Downloading {model['name']} ({model['size_gb']} GB) ...", flush=True)
                result = subprocess.run([executable, "pull", tag], env=env, check=False)
                if result.returncode != 0:
                    raise StudyError(f"Ollama pull exited with code {result.returncode}")
                installed = lookup(client.call("/api/tags").get("models", []), tag)
            else:
                print(f"Already installed: {tag}", flush=True)
            if not installed or installed.get("remote_host") or installed.get("remote_model"):
                raise StudyError("A verified local Ollama tag was not found after the pull")
            digest = installed.get("digest")
            if not isinstance(digest, str) or len(digest) < 32:
                raise StudyError("Ollama did not report an immutable model digest")
            show = client.call("/api/show", {"model": tag})
            details = show.get("details", {})
            family = details.get("family")
            if family not in model["families"] or details.get("quantization_level") != "Q4_K_M":
                raise StudyError(f"Unexpected model family or quantization: {details}")
            identity = dict(model=tag, digest=digest, family=family, quantization="Q4_K_M")
            if path.exists() and any(read_json(path).get(k) != v for k, v in identity.items()):
                raise StudyError("Installed tag differs from the pilot's saved model identity")
            if not path.exists():
                write_json(path, identity)
            receipt[model["id"]] = dict(status="downloaded_or_present", **identity)
        except (OSError, ValueError) as exc:
            receipt[model["id"]] = dict(status="failed", model=tag, error=str(exc))
            print(f"{model['name']}: {exc}", flush=True)
        write_json(root / "results/downloads.json", dict(updated_utc=utc(), models=receipt))
    failed = sum(row["status"] == "failed" for row in receipt.values())
    print(f"{len(receipt)-failed}/{len(models)} local models prepared.")
    return int(bool(failed))


def technical(root, models, selected):
    driver_query()
    settings, registry = finish_step3.load_settings(root)
    client = finish_step3.Client(settings["base_url"], settings["timeout_seconds"])
    client.call("/api/version")
    outcomes = []
    for model in models:
        if selected and model["id"] != selected:
            continue
        try:
            outcomes.append(finish_step3.run_model(root, settings, registry, model, client=client))
        except (OSError, ValueError) as exc:
            outcomes.append(False)
            print(f"{model['name']}: {exc}", flush=True)
    finish_step3.show_status(root)
    return int(not all(outcomes))


def screen_preflight(root, cfg, models, client):
    driver_query()
    version = client.call("/api/version").get("version")
    if not isinstance(version, str) or not version:
        raise StudyError("Ollama did not report its version")
    identities = {}
    findings = {}
    for model in models:
        mid = model["id"]
        probe = None
        try:
            probe = technical_check(root, cfg, model, client)
            check_no_truncation(client, model, cfg, probe)
            digest = read_json(probe / "status.json")["digest"]
            identities[mid] = digest
            findings[mid] = dict(status="eligible_for_short_screen", digest=digest, probe=str(probe))
        except (OSError, ValueError) as exc:
            findings[mid] = dict(status="short_screen_unavailable", error=str(exc), probe=str(probe) if probe else None)
            print(f"{model['name']}: {exc}", flush=True)
    preflight = dict(utc=utc(), ollama_version=version, candidates=findings)
    write_json(root / "results/step4_preflight.json", preflight)
    return identities, preflight


def screen(root, cfg, models):
    if runner.find_runs(root, "bridge"):
        print("A screen already exists. Use 07 to resume it or 06 to read it.")
        return 0
    roster = [model for model in models if model["id"] in cfg["screen_model_ids"]]
    print("Screening " + ", ".join(model["name"] for model in roster) + ".", flush=True)
    with runner.Lock(root):
        client = Client(cfg)
        identities, preflight = screen_preflight(root, cfg, roster, client)
    if not identities:
        raise StudyError("No candidate passed the short interface check. See results/step4_preflight.json.")
    if len(identities) < len(roster):
        print(f"{len(identities)}/{len(roster)} passed the short interface check.")
        print("You can repair the failures and rerun 03, or start a comparison with only the eligible candidates.")
        if input("Type PARTIAL to start with the eligible models, or press Enter to stop: ").strip() != "PARTIAL":
            return 1
    return run_exit(runner.run(root, "bridge", client=client,
                              screening_identities=identities, screening_preflight=preflight))


def run_exit(path):
    status = read_json(path / "status.json")
    return int(status["status"] != "completed" or status.get("report_status") != "completed")


def quality_errors(rows, key):
    return f"{sum(row[key]['errors'] for row in rows)}/{sum(row[key]['n'] for row in rows)}"


def comparison(root, cfg, models):
    results = root / "results"
    index_path = root / finish_step3.INDEX
    index = read_json(index_path).get("models", {}) if index_path.exists() else {}
    preflight_path = results / "step4_preflight.json"
    preflight = read_json(preflight_path).get("candidates", {}) if preflight_path.exists() else {}
    lines = ["# Replacement candidate comparison", "",
             "The technical results describe local actions and constructed history checks. The personality results describe behaviour on the listed v3 tasks.", "",
             "| Candidate | Step 3 | Full history input | Step 4 interface |",
             "|---|---|---:|---|"]
    for model in models:
        mid = model["id"]
        row = index.get(mid, {})
        history = next((item for item in row.get("history_results", []) if item.get("fixture") == "day7"), {})
        long_input = history.get("measured_input_tokens_min")
        status = row.get("status", "pending")
        if status == "technical_ready" and not finish_step3.evidence_current(root, mid, row):
            status = "technical pass uses earlier code/settings"
        interface_status = (preflight.get(mid, {}).get("status", "pending")
                            if mid in cfg["screen_model_ids"] else "Excluded from Step 4")
        lines.append(f"| {model['name']} | {status} | {long_input or 'pending'} | {interface_status} |")
    for model in models:
        mid = model["id"]
        for finding in (index.get(mid, {}), preflight.get(mid, {})):
            if finding.get("error"):
                reason = str(finding["error"]).replace("\r", "").replace("\n", " ")
                lines.append(f"\n- {model['name']}: {reason}")
    for stage, title in [("bridge", "Shared development screen"), ("confirmation", "Fresh confirmation")]:
        lines.extend(["", "## " + title, ""])
        paths = runner.find_runs(root, stage)
        if not paths:
            lines.append("Pending.")
            continue
        path = paths[0]
        manifest = read_json(path / "manifest.json")
        saved_status = read_json(path / "status.json")
        lines.extend([f"Run: {path.name} ({saved_status['status']}).", ""])
        if not (path / "summary.json").exists():
            lines.append("The summary has not finished writing. See the run status.")
            continue
        summary = read_json(path / "summary.json")
        lines.extend(["| Candidate | Wording | Decisions | Time supported | Approval supported | Factual errors | Control errors |",
                      "|---|---|---:|---:|---:|---:|---:|"])
        mismatches = []
        for model in models:
            mid = model["id"]
            if mid not in cfg["screen_model_ids"] and mid not in summary["models"]:
                continue
            data = summary["models"].get(mid)
            if not data:
                lines.append(f"| {model['name']} | No results in this stage | — | — | — | — | — |")
                continue
            for variant, value in data["variants"].items():
                quality = [row for row in value["quality"] if row["profile"] in ("P1", "P2", "P3", "P4")]
                scores = value["supported"]
                count = sum(row["decisions"] for row in value["quality"])
                expected = data["expected"] // (3 if stage == "bridge" else 1)
                lines.append(f"| {model['name']} | {variant} | {count}/{expected} | "
                             f"{scores['time']['supported']}/{scores['time']['total']} | "
                             f"{scores['approval']['supported']}/{scores['approval']['total']} | "
                             f"{quality_errors(quality, 'comprehension')} | {quality_errors(quality, 'control')} |")
            tech = index.get(mid, {})
            if tech.get("status") == "technical_ready" and (
                tech.get("digest") != manifest["digests"].get(mid) or
                tech.get("ollama_version") != manifest.get("ollama_version")
            ):
                mismatches.append(f"{model['name']}: the technical and personality runs used different model or Ollama versions.")
        lines.extend(["", *mismatches, f"[Full results](step4/{path.name}/REPORT.md)", ""])
    lines.extend(["", "Review both traits, the size and uncertainty of the effects, factual and control errors, and full-history readiness. A short screen is exploratory."])
    results.mkdir(exist_ok=True)
    (results / "COMPARISON.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\nSaved report: {results / 'COMPARISON.md'}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("verify", "download", "step3", "screen", "freeze", "confirmation", "compare", "resume", "preview"))
    parser.add_argument("--model", choices=("olmo3", "apertus8", "smollm3", "deepseek8"),
                        help="Run Step 3 for one candidate")
    args = parser.parse_args(argv)
    try:
        cfg, models = runner.load(ROOT)
        if args.command == "verify":
            return 0 if runner.verify(ROOT) else 1
        if args.command == "preview":
            runner.preview(ROOT)
        elif args.command == "download":
            with runner.Lock(ROOT):
                return download(ROOT, cfg, models, Client(cfg))
        elif args.command == "step3":
            with runner.Lock(ROOT):
                return technical(ROOT, models, args.model)
        elif args.command == "screen":
            return screen(ROOT, cfg, models)
        elif args.command == "freeze":
            with runner.Lock(ROOT):
                runner.freeze(ROOT)
        elif args.command == "confirmation":
            pointer = ROOT / "protocols/latest_protocol.txt"
            if not pointer.exists():
                raise StudyError("Run 04 to freeze a confirmation plan first")
            if runner.find_runs(ROOT, "confirmation"):
                raise StudyError("Confirmation already exists. Use 07 to resume or 06 to read it.")
            protocol = read_json(runner.inside(pointer.read_text().strip(), ROOT, "protocols"))
            return run_exit(runner.run(ROOT, protocol=protocol))
        elif args.command == "compare":
            with runner.Lock(ROOT):
                comparison(ROOT, cfg, models)
        elif args.command == "resume":
            path = runner.select_run(ROOT, True)
            return run_exit(runner.run(ROOT, resume=path))
        return 0
    except (ValueError, OSError, KeyError, EOFError) as exc:
        print(f"Stopped: {exc}", flush=True)
        return 1
    except KeyboardInterrupt:
        print("Interrupted. Saved results remain in this folder.", flush=True)
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
