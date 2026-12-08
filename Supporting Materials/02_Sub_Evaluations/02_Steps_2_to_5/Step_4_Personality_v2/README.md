# Step 4 personality pilot version 2

Read START_HERE.md first. It lists exactly which numbered launchers to run.

Read HOW_V2_WORKS.md for the prompt revisions, behavioral tasks, uncertainty, diagnostics and interpretation. Read LITERATURE_AND_CHANGES.md for the claim-to-source mapping.

This new folder is independent of step 5 and preserves version 1 evidence. The main modules are runner.py (workflow), battery.py (questions/profiles), analysis.py (paired diagnostic estimates), and transport.py (local Ollama adapter extracted from v1). config contains the models, settings, analysis plan and provenance. tests contains offline software verification.

No real-model v2 results are included. The default development stage compares both prompt wordings; confirmation evaluates the revised wording across all six models on fresh cases. It does not assign a universal validated-personality pass label.

