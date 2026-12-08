"""Local-only Ollama transport, durable records and optional GPU sampling."""
import csv
import datetime as dt
import hashlib
import json
import platform
import shutil
import statistics
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

from protocol import CheckFailed


def timestamp():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
    tmp.replace(path)


def command(args, timeout=10):
    try:
        result = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
        return {"command": args, "exit_code": result.returncode, "stdout": result.stdout, "stderr": result.stderr}
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"command": args, "error": str(exc)}


class Client:
    def __init__(self, base_url, timeout):
        parsed = urllib.parse.urlparse(base_url)
        if (parsed.scheme != "http" or parsed.hostname not in ("127.0.0.1", "localhost", "::1")
                or parsed.username or parsed.password or parsed.path not in ("", "/")
                or parsed.query or parsed.fragment):
            raise CheckFailed("Only a local http Ollama address is allowed by this kit")
        self.base = base_url.rstrip("/")
        self.timeout = timeout
        # Local requests must not be redirected through a corporate/environment proxy.
        self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())

    def call(self, endpoint, payload=None):
        body = None if payload is None else json.dumps(payload, allow_nan=False).encode("utf-8")
        request = urllib.request.Request(self.base + endpoint, data=body, headers={"Content-Type": "application/json"})
        try:
            with self.opener.open(request, timeout=self.timeout) as response:
                raw = response.read().decode("utf-8")
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise CheckFailed(f"Ollama HTTP {exc.code}: {detail}") from exc
        except (OSError, urllib.error.URLError) as exc:
            raise CheckFailed(f"Cannot reach local Ollama at {self.base}: {exc}. Open Ollama, then retry. No automatic retry or substituted action was used.") from exc
        try:
            value = json.loads(raw)
        except ValueError as exc:
            raise CheckFailed(f"Ollama returned non-JSON: {raw[:2000]}") from exc
        if not isinstance(value, dict) or "error" in value:
            raise CheckFailed(f"Ollama error response: {raw[:2000]}")
        return value


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise CheckFailed("Refusing an HTTP redirect from the local Ollama service")


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class Run:
    def __init__(self, root, config, mode):
        self.root = Path(root)
        suffix = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "_" + uuid.uuid4().hex[:8]
        results = (self.root / config["results_directory"]).resolve()
        if not results.is_relative_to(self.root.resolve()):
            raise CheckFailed("Results directory must stay inside the candidate pilot folder")
        self.path = results / f"{mode}_{suffix}"
        self.path.mkdir(parents=True, exist_ok=False)
        self.mode = mode
        self.config = config
        self.started = timestamp()
        self.records = []
        self.notes = []
        self.metadata = {}
        self.serial = 0
        self.sampler = Sampler(self.path)
        self.snapshot_sources()
        write_json(self.path / "config_snapshot.json", config)
        self.status("running")
        print(f"Results: {self.path}", flush=True)

    def snapshot_sources(self):
        hashes = {}
        for source in self.root.rglob("*"):
            if source.is_file() and source.suffix in (".py", ".json", ".md", ".cmd", ".txt") and not any(p in ("results", "diagnostics", "protocols", "model_locks", "preview", "__pycache__") for p in source.relative_to(self.root).parts):
                relative = source.relative_to(self.root)
                hashes[str(relative)] = file_hash(source)
                destination = self.path / "source_snapshot" / relative
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, destination)
        write_json(self.path / "source_hashes.json", hashes)

    def status(self, status, error=None):
        write_json(self.path / "status.json", {"status": status, "mode": self.mode, "started_utc": self.started, "updated_utc": timestamp(), "error": error})

    def event(self, kind, **fields):
        item = {"time_utc": timestamp(), "kind": kind, **fields}
        with (self.path / "events.jsonl").open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(item, ensure_ascii=False, allow_nan=False) + "\n")

    def artifact(self, label):
        self.serial += 1
        # Short IDs avoid Windows path-length failures in cloud-synced folders.
        path = self.path / "calls" / f"{self.serial:04}"
        path.mkdir(parents=True, exist_ok=False)
        write_json(path / "case.json", {"label": label})
        return path

    def finish(self, status, error=None):
        self.sampler.stop()
        if self.sampler.error:
            self.notes.append("GPU telemetry: " + self.sampler.error)
        self.status(status, error)
        write_json(self.path / "metadata.json", self.metadata)
        write_json(self.path / "call_metrics.json", self.records)
        if self.records:
            keys = sorted(set().union(*(r.keys() for r in self.records)))
            with (self.path / "call_metrics.csv").open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=keys)
                writer.writeheader()
                writer.writerows(self.records)
        valid = sum(bool(r.get("valid")) for r in self.records)
        repairs = sum(r.get("attempt", 0) == 1 for r in self.records)
        first = [r for r in self.records if r.get("attempt") == 0]
        invalid_first = sum(not r.get("valid") for r in first)
        summary = {"saved_attempts": len(self.records), "valid_attempts": valid, "repair_attempts": repairs,
                   "initial_attempts": len(first), "invalid_initial_attempts": invalid_first,
                   "invalid_initial_fraction": invalid_first / len(first) if first else None,
                   "by_stage": {}}
        for stage in sorted({r["stage"] for r in self.records}):
            group = [r for r in self.records if r["stage"] == stage]
            summary["by_stage"][stage] = {
                "attempts": len(group), "median_wall_seconds": statistics.median(r["wall_seconds"] for r in group),
                "total_wall_seconds": sum(r["wall_seconds"] for r in group),
                "max_input_tokens": max((r.get("prompt_tokens") or 0) for r in group),
                "max_model_vram_bytes": max(r.get("model_vram_bytes", 0) for r in group)}
        write_json(self.path / "summary.json", summary)
        lines = ["# Step 3 local model report", "", f"Status: **{status}**", f"Mode: `{self.mode}`", f"Started (UTC): {self.started}", "",
                 f"Saved model attempts: {len(self.records)}; valid attempts: {valid}; repair attempts: {repairs}.", "",
                 "This is engineering evidence only. It does not validate personality prompts, psychological measurement, human similarity, or governance conclusions.",
                 "A bounded synthetic context test does not establish complete seven-day full-history feasibility.", ""]
        if first:
            lines += [f"Initially invalid attempts: {invalid_first}/{len(first)} ({invalid_first / len(first):.1%}). Inspect initial failures even when repairs succeeded.", ""]
        if error:
            lines += ["## What stopped the run", "", str(error), ""]
        lines += ["## Notes", ""] + ["- " + n for n in self.notes]
        lines += ["", "## Files", "", "- `calls/`: exact requests, raw model replies, validation and per-call runtime state.",
                  "- `call_metrics.csv`: token counts, durations and validation results.", "- `gpu_samples.csv`: periodic GPU measurements when available.",
                  "- `metadata.json`: hardware, software, model digest and model details.", "- `source_snapshot/`: exact source used for this run.",
                  "- `status.json`: completion/failure/interruption state."]
        (self.path / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"{status}: {self.path / 'REPORT.md'}", flush=True)


class Sampler:
    def __init__(self, path):
        self.path = Path(path)
        self.signal = threading.Event()
        self.thread = None
        self.error = None

    def start(self):
        self.thread = threading.Thread(target=self.sample, daemon=True)
        self.thread.start()

    def stop(self):
        self.signal.set()
        if self.thread:
            self.thread.join(timeout=7)

    def sample(self):
        args = ["nvidia-smi", "--query-gpu=index,name,memory.total,memory.used,utilization.gpu,temperature.gpu,power.draw", "--format=csv,noheader,nounits"]
        try:
            with (self.path / "gpu_samples.csv").open("w", newline="", encoding="utf-8") as stream:
                writer = csv.writer(stream)
                writer.writerow(["time_utc", "gpu_index", "name", "total_memory_MiB", "used_memory_MiB", "utilization_percent", "temperature_C", "power_W"])
                while not self.signal.is_set():
                    result = command(args, timeout=5)
                    if result.get("exit_code") != 0:
                        self.error = str(result)
                        return
                    for row in csv.reader(result["stdout"].splitlines()):
                        if row:
                            writer.writerow([timestamp()] + [x.strip() for x in row])
                    stream.flush()
                    self.signal.wait(1)
        except OSError as exc:
            self.error = str(exc)


def environment():
    data = {"python": sys.version, "platform": platform.platform(), "python_executable": sys.executable,
            "nvidia_smi": command(["nvidia-smi"]), "ollama_cli": command(["ollama", "--version"])}
    usage = shutil.disk_usage(Path(__file__).resolve().parent)
    data["project_disk_bytes"] = {"total": usage.total, "used": usage.used, "free": usage.free}
    if sys.platform == "win32":
        try:
            import ctypes
            class MemoryStatus(ctypes.Structure):
                _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [
                    (name, ctypes.c_ulonglong) for name in ("physical_total", "physical_available", "page_total", "page_available", "virtual_total", "virtual_available", "extended_available")]
            status = MemoryStatus()
            status.length = ctypes.sizeof(status)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
                data["system_ram_bytes"] = {"total": status.physical_total, "available": status.physical_available}
            else:
                data["system_ram_error"] = "Windows did not return physical memory information"
        except (AttributeError, OSError) as exc:
            data["system_ram_error"] = str(exc)
    return data
