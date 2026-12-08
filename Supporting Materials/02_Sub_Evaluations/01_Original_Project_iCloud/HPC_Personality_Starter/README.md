# SimSocieties HPC personality starter

Open **START_HERE.md** for the complete ordered instructions. **START_HERE.html** is the same guide in a browser-friendly format. If both are available, start with the HTML file.

- `START_HERE`: login -> upload -> environment -> local model download -> smoke -> personality pilot -> retrieval -> viewing results -> optional Slurm builder.
- `MODEL_NOTES.md`: ten checkpoints, per-model adapters, access requirements and extra Nano setup.
- `SCRIPTS_EXPLAINED.md`: every script and command, parsing, resuming and analysis.
- `TROUBLESHOOTING.md`: jobs, packages, quota, network, CUDA, truncation and recovery.
- `SOURCES.md`, `VALIDATION.md`: grounding and what was actually checked.
- `run_models/`: ten model-specific submission scripts.
- `results_downloads/`: ready destination for retrieved HPC results.

Start with Mistral7's 20-response smoke test, inspect it, then run the balanced 240-response pilot. Repeat one model at a time. The optional full battery is 2400/model and needs separate budget planning. All jobs use student RTX slices; none requests H200.

These are new local-checkpoint conditions. No live HPC inference has been performed in preparing this pack, and there are no fabricated model findings.
