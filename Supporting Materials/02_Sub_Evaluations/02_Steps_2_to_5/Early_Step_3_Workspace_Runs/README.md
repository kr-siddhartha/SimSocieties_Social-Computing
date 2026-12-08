# SimSocieties — Step 3 local PC kit

**Current next action (13 November): follow [RETRY_QWEN_AND_PHI.md](RETRY_QWEN_AND_PHI.md). Run button 14, then button 11.**
Qwen and Phi need new complete checks after their recorded length failures. The four passing model interfaces and their saved results are preserved. This update has offline software checks; the team must run the actual model retries.

[FINISH_STEP3.md](FINISH_STEP3.md) explains the full six-model procedure and buttons 09-13.
The original 00-08 buttons and their results are preserved as the initial Llama kit.

Open **[START_HERE.md](START_HERE.md)** for the complete instructions and model suitability assessment.

Run the numbered `.cmd` files on Windows, starting with `00_verify_software.cmd`.
Open Ollama, check setup, explicitly download the selected model, then run the GPU checks.
Every invocation saves a separate folder under `results/`.

Python 3.10+ and Ollama for Windows are needed. No pip packages are required.
Prepared for the RTX 5070 (about 12 GB VRAM) and the v0.3 water/governance design.

**Scope:** real-model interface and engineering checks. Full society execution, disposition
validation and PVQ administration are later steps. Supplied example situations are synthetic.
The actual GPU checks are for the project team to run; preparation does not establish GPU success.
