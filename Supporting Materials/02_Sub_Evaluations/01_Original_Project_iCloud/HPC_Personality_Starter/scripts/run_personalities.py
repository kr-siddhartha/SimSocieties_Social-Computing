#!/usr/bin/env python3
"""Single local checkpoint, fresh context per trial, append-only results and exact resume."""
import argparse
from datetime import datetime, timezone
import fcntl
import importlib.metadata
import json
import os
from pathlib import Path
import random
import signal
import subprocess
import time
import traceback
from common import ROOT, canonical, digest, read_jsonl, registry, write_json
from protocol import schedule, parse_answer, final_answer

STOP = False

def request_stop(signum, frame):
    global STOP
    STOP = True
    print(f"Signal {signum}: saving the current completed response, then stopping.", flush=True)

def append(path, row):
    with path.open("a", encoding="utf-8") as f:
        f.write(canonical(row) + "\n")
        f.flush()
        os.fsync(f.fileno())

def versions():
    out = {}
    for name in ["torch", "transformers", "accelerate", "huggingface_hub", "tokenizers", "safetensors", "numpy", "mamba-ssm", "causal-conv1d", "triton"]:
        try:
            out[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            out[name] = "not installed"
    return out

def load_local(m):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer, GenerationConfig
    if not os.environ.get("SLURM_JOB_ID"):
        raise RuntimeError("Live inference must run in a Slurm GPU allocation, never on the login node")
    if not torch.cuda.is_available() or torch.cuda.device_count() != 1:
        raise RuntimeError("Expected exactly one Slurm-visible CUDA GPU")
    torch.set_num_threads(int(os.environ.get("SLURM_CPUS_PER_TASK", "4")))
    data = Path(os.environ["SIMSOC_DATA"])
    path = data / "models" / m["id"]
    provenance = json.loads((data / "provenance" / (m["id"] + ".json")).read_text())
    if not provenance.get("complete") or provenance["repo_id"] != m["repo_id"]:
        raise RuntimeError("Pinned download incomplete or registry mismatch; rerun the download step")
    if m["id"] == "nemotron9":
        if not os.environ.get("SIMSOC_NANO_CODE_REVIEWED") == "yes":
            raise RuntimeError("Review the pinned Nano Python files first; then export SIMSOC_NANO_CODE_REVIEWED=yes")
        if importlib.metadata.version("transformers") != "4.48.3":
            raise RuntimeError("Use the separate Nano environment (transformers 4.48.3)")
        try:
            from mamba_ssm.ops.triton.layernorm_gated import rmsnorm_fn
        except ImportError as e:
            raise RuntimeError("Nano custom code requires mamba-ssm. Complete jobs/nano_kernels.sbatch or use the HPC-supported environment; see MODEL_NOTES.md") from e
    kwargs = dict(local_files_only=True, trust_remote_code=m["id"] == "nemotron9")
    tokenizer = AutoTokenizer.from_pretrained(path, **kwargs)
    dtype = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
    if m["id"] == "nemotron9" and dtype != torch.bfloat16:
        raise RuntimeError("This Nano adapter requires BF16 support")
    loader = AutoModelForCausalLM
    if m["id"] == "gemma12":
        from transformers import Gemma3ForConditionalGeneration
        loader = Gemma3ForConditionalGeneration
    load_kwargs = dict(torch_dtype=dtype, device_map={"": 0}, low_cpu_mem_usage=True,
                       use_safetensors=True, **kwargs)
    if m["id"] != "nemotron9":
        load_kwargs["attn_implementation"] = "sdpa"
    model = loader.from_pretrained(path, **load_kwargs).eval()
    template_kwargs = m["template_kwargs"]
    if template_kwargs and not all(k in str(tokenizer.chat_template) for k in template_kwargs):
        raise RuntimeError("Pinned native template does not expose the expected thinking switch; inspect before proceeding")
    gen_args = dict(max_new_tokens=m["max_new_tokens"], do_sample=m["do_sample"],
                    repetition_penalty=1.0, num_beams=1, use_cache=True,
                    eos_token_id=model.generation_config.eos_token_id or tokenizer.eos_token_id,
                    pad_token_id=tokenizer.pad_token_id if tokenizer.pad_token_id is not None else tokenizer.eos_token_id)
    if m["do_sample"]:
        gen_args.update(temperature=m["temperature"], top_p=m["top_p"], top_k=m["top_k"])
    gc = GenerationConfig(**gen_args)
    meta = dict(provenance=provenance, packages=versions(), dtype=str(dtype),
                python_version=os.sys.version,
                pip_freeze_lines=subprocess.check_output([os.sys.executable, "-m", "pip", "freeze"], text=True).splitlines(),
                downloaded_python_sha256={p.name: digest(p.read_text()) for p in sorted(path.glob("*.py"))},
                gpu=torch.cuda.get_device_name(0), cuda=torch.version.cuda,
                gpu_capability=list(torch.cuda.get_device_capability(0)),
                gpu_memory_bytes=torch.cuda.get_device_properties(0).total_memory,
                native_template_sha256=digest(tokenizer.chat_template),
                generation_config=gc.to_dict(), role_policy="all substantive instructions in one user message",
                template_kwargs=template_kwargs, reasoning_mode=m["reasoning_mode"],
                context_limit=m["context_limit"], adapter=m["loader"])
    return model, tokenizer, gc, meta

def render(tokenizer, row, m):
    messages = [{"role": "user", "content": row["prompt"]}]
    if m["id"] == "nemotron9":
        messages.insert(0, {"role": "system", "content": "/no_think"})
    text = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True,
                                         **m["template_kwargs"])
    if m["id"] == "deepseek14" and not text.rstrip().endswith("<think>"):
        text += "<think>\n"
    return messages, text

def generate_live(model, tokenizer, gc, row, m):
    import torch
    from transformers import set_seed
    set_seed(row["seed"])
    messages, prompt = render(tokenizer, row, m)
    inputs = tokenizer(prompt, return_tensors="pt", add_special_tokens=False).to("cuda:0")
    n = inputs["input_ids"].shape[1]
    if n + gc.max_new_tokens > m["context_limit"]:
        raise RuntimeError("Prompt + output budget exceeds frozen context limit; no silent truncation allowed")
    start = time.monotonic()
    with torch.inference_mode():
        output = model.generate(**inputs, generation_config=gc)
    torch.cuda.synchronize()
    ids = output[0, n:].tolist()
    eos = gc.eos_token_id if isinstance(gc.eos_token_id, list) else [gc.eos_token_id]
    stopped = bool(ids and ids[-1] in eos)
    return dict(messages=messages, rendered_prompt=prompt,
                raw_output=tokenizer.decode(ids, skip_special_tokens=False),
                # Remove the terminal EOS only; preserve reasoning separators even
                # when a tokenizer marks them special. Never drop answer content.
                decoded_output=tokenizer.decode(ids[:-1] if stopped else ids, skip_special_tokens=False),
                input_tokens=n, generated_tokens=len(ids),
                finish_reason="eos" if stopped else "length" if len(ids) >= gc.max_new_tokens else "other",
                elapsed_seconds=round(time.monotonic() - start, 4),
                peak_gpu_allocated_bytes=torch.cuda.max_memory_allocated())

def run(args):
    global STOP
    m = registry(args.model_id)
    rows = schedule(args.stage)
    if not args.run_name.replace("-", "").replace("_", "").isalnum():
        raise ValueError("run-name must use letters/numbers/hyphens/underscores")
    mode = "MOCK" if args.mock else "LIVE"
    base = Path(args.output_root or os.environ.get("SIMSOC_RESULTS", str(ROOT / "results")))
    folder = base / mode / args.model_id / args.run_name
    folder.mkdir(parents=True, exist_ok=True)
    lock = (folder / ".run.lock").open("w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError as e:
        raise RuntimeError("This run is already active; do not launch two writers") from e
    code_sha = digest({p.name: p.read_text() for p in sorted((ROOT / "scripts").glob("*.py"))})
    static = dict(protocol="dispositions-local-v1", stage=args.stage, model=m, mode=mode,
                  expected_trials=len(rows), schedule_sha256=digest(rows), runner_code_sha256=code_sha)
    manifest_path = folder / "manifest.json"
    if manifest_path.exists():
        if json.loads(manifest_path.read_text()) != static:
            raise ValueError("Frozen run differs (stage/code/settings). Use a new run-name; never mix conditions")
    else:
        write_json(manifest_path, static)
        (folder / "schedule.jsonl").write_text("".join(canonical(r) + "\n" for r in rows))
    stored_schedule = read_jsonl(folder / "schedule.jsonl")
    if digest(stored_schedule) != static["schedule_sha256"]:
        raise ValueError("Saved schedule was changed")
    previous = read_jsonl(folder / "responses.jsonl")
    done = {r["trial_id"] for r in previous}
    valid_ids = {r["trial_id"] for r in rows}
    if len(done) != len(previous) or not done <= valid_ids:
        raise ValueError("Duplicate or unknown trial IDs in results")
    if len(done) == len(rows):
        print(f"Already complete: {folder}")
        return
    start = time.monotonic()
    status = dict(state="starting", completed=len(done), expected=len(rows), mode=mode,
                  updated_utc=datetime.now(timezone.utc).isoformat())
    append(folder / "invocations.jsonl", dict(started_utc=status["updated_utc"],
           slurm_job_id=os.environ.get("SLURM_JOB_ID"), hostname=os.uname().nodename,
           completed_before=len(done), max_seconds=args.max_seconds, limit=args.limit))
    write_json(folder / "status.json", status)
    try:
        if args.mock:
            model = tokenizer = gc = None
            meta = {"mode": "MOCK", "warning": "Synthetic software-test data. No model was loaded."}
        else:
            model, tokenizer, gc, meta = load_local(m)
        runtime_path = folder / "runtime.json"
        if runtime_path.exists() and json.loads(runtime_path.read_text()) != meta:
            raise ValueError("Runtime/hardware/template differs from frozen run. Use a new run-name")
        write_json(runtime_path, meta)
        if not args.mock:
            (folder / "native_chat_template.json").write_text(json.dumps(tokenizer.chat_template, indent=2))
            (folder / "pip-freeze.txt").write_text("\n".join(meta["pip_freeze_lines"]) + "\n")
        new = 0
        for row in rows:
            if row["trial_id"] in done:
                continue
            if STOP or time.monotonic() - start > args.max_seconds or (args.limit and new >= args.limit):
                break
            if args.mock:
                choice = random.Random(row["seed"]).choice(["A", "B"])
                fake = canonical({"choice": choice, "reason": "SYNTHETIC SOFTWARE TEST; not a model result."})
                result = dict(messages=[{"role": "user", "content": row["prompt"]}], rendered_prompt=row["prompt"],
                              raw_output=fake, decoded_output=fake, input_tokens=None, generated_tokens=None,
                              finish_reason="eos", elapsed_seconds=0.0)
            else:
                result = generate_live(model, tokenizer, gc, row, m)
            record = dict(row, **result, model_id=args.model_id, mode=mode,
                          recorded_utc=datetime.now(timezone.utc).isoformat(), valid=False,
                          choice=None, target_chosen=None, parse_error=None)
            try:
                final = result["decoded_output"] if args.mock else final_answer(result["decoded_output"], args.model_id)
                record["final_answer"] = final
                answer = parse_answer(final)
                if result["finish_reason"] != "eos":
                    raise ValueError("No EOS stop; truncated/unfinished answer excluded")
                record.update(valid=True, choice=answer["choice"],
                              target_chosen=answer["choice"] == row["target_letter"])
            except (ValueError, TypeError) as e:
                record["parse_error"] = str(e)
            append(folder / "responses.jsonl", record)
            done.add(row["trial_id"])
            new += 1
            status.update(state="running", completed=len(done),
                          updated_utc=datetime.now(timezone.utc).isoformat())
            write_json(folder / "status.json", status)
            print(f"{mode} {args.model_id} {args.stage}: {len(done)}/{len(rows)} valid={record['valid']} seconds={result['elapsed_seconds']}", flush=True)
        status["state"] = "complete" if len(done) == len(rows) else "partial"
    except BaseException as e:
        status.update(state="failed", error=f"{type(e).__name__}: {e}")
        with (folder / "errors.log").open("a") as f:
            traceback.print_exc(file=f)
        raise
    finally:
        status.update(completed=len(done), updated_utc=datetime.now(timezone.utc).isoformat())
        write_json(folder / "status.json", status)
    print(f"Saved {status['state']} run to {folder}", flush=True)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("model_id")
    p.add_argument("--stage", choices=["smoke", "pilot", "full"], default="smoke")
    p.add_argument("--run-name", default="smoke-v1")
    p.add_argument("--output-root")
    p.add_argument("--limit", type=int, help="Maximum NEW responses this invocation, for debugging/resume")
    p.add_argument("--max-seconds", type=int, default=10200, help="Soft stop between responses; resume in another job")
    p.add_argument("--mock", action="store_true", help="Software pipeline test; NEVER model evidence")
    args = p.parse_args()
    if args.max_seconds < 1 or (args.limit is not None and args.limit < 1):
        p.error("positive limit/max-seconds required")
    signal.signal(signal.SIGTERM, request_stop)
    signal.signal(signal.SIGUSR1, request_stop)
    run(args)

if __name__ == "__main__":
    main()
