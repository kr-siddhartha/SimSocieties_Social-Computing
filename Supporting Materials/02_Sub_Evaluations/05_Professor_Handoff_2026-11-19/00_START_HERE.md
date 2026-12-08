# SimSocieties · Professor review package

Garvit Jain and Siddhartha Kumar  
New Version evidence through 19 November 2026

## Start here

1. [PowerPoint project review](01_Presentation/SimSocieties_Project_Review.pptx) — 43 editable slides with speaker notes. Covers the research question, society and water rules, evidence through Step 5, the remaining work, and what the final submission will show.
2. [Methodology, results and completion plan](02_Report/SimSocieties_Methodology_Results_and_Completion_Plan.pdf) — the detailed written report. Chapter 6 gives the sequence from Step 6 through the final paper, with acceptance evidence and unresolved decisions.
3. [Annotated research library](03_Research_Library/Annotated_Research_Library.pdf) — paper-by-paper relevance, limitations and the location of each available soft copy. The [source index](03_Research_Library/Research_Source_Index.csv) records exact URLs and file checksums.

## Current research status

| Workplan stage | Evidence available at this review |
| --- | --- |
| 1 · Specify the experiment | Current proposed v0.3 rules and JSON. The model-composition decision remains open. |
| 2 · Prepare the human reference | Scored 719-person German-language volunteer reference, with a 713-person sensitivity. Human–agent comparability remains an empirical question. |
| 3 · Test model interfaces | Six selected models cleared the saved constructed-history preflight on the local setup. |
| 4 · Evaluate the dispositions | v1, v2 and v3 pilot evidence. The v3 Qwen holdout supported approval direction in 6/6 water contrasts and time direction in 0/6. |
| 5 · Implement the world | 53 software tests passed, all nine scripted government–supply cells ran seven days, and deterministic replay passed. |
| 6–10 · Complete the study | Integrate persistent agents, validate questionnaire and behavioral measures, pilot live societies, freeze and replicate, then analyse and write the paper. |

## Find the original evidence

| Read this | What it contains |
| --- | --- |
| [Original overview](04_Project_Files/SimSocieties%20NewVersion%20.pdf) and [ten-stage workplan](04_Project_Files/Workplan.png) | Presentation and workplan that define the project’s original scope. |
| [v0.3 rulebook](04_Project_Files/Step_2_Exact_Rules_v0_3.md) and [configuration](04_Project_Files/pilot_config_v0_3.json) | Full current pilot rules, validation behavior and precise world mechanics. |
| [Human reference README](04_Project_Files/Human_Reference/README.md) and [primary results](04_Project_Files/Human_Reference/results/human_reference_primary_five.csv) | Scoring script, mapping, provenance, source syntax, de-identified derived scores, uncertainty and the 19-value chart. |
| [Step 3 saved status](04_Project_Files/Step_3_Local_PC/results/FINAL_STEP3_STATUS.json) | Exact model configurations and synthetic history results. Original model results, earlier failures and run guides are in the same kit. |
| [Step 4 v1/v2 comparison](04_Project_Files/Step_4_Personality_v3/V1_V2_RESULTS_AND_V3_PLAN.md) and [v3 confirmation](04_Project_Files/Step_4_Personality_v3/results/confirmation_20261118T091019Z_beab57/REPORT.md) | Protocol evolution, mixed findings and Qwen’s held-out result. Each version’s code, manifests, reports and decision tables are included. |
| [Step 5 guide](04_Project_Files/Step_5_World/START_HERE.md), [all-supply batch](04_Project_Files/Step_5_World/results/all_supplies_20261113T123318Z_afe3504f/BATCH_STATUS.json) and [replay receipt](04_Project_Files/Step_5_World/results/verification_20261113T123355Z_27e4f700/VERIFICATION.json) | How to reproduce the world and the exact saved engineering evidence. |
| [Original literature report](04_Project_Files/reports/Step%204%20disposition%20literature.md) | Earlier literature review adopted by the disposition pilot. Topic-level notes are under `04_Project_Files/research_notes`. |

## Inspect or reproduce a run

- Extract the main ZIP to a short local path if you need to run the scripts. The filenames and folder hierarchy under `04_Project_Files` preserve the project layout. The original instructions may refer to the team’s Windows paths and locally installed dependencies.
- Step 5 uses Python and scripted actions. Read its guide, check original reference hashes with launcher 00, verify software with 01, run the scarcity and all-supply batches with 02/03, and verify the newest complete output with 04. New runs write new dated directories.
- Steps 3 and 4 use Ollama and the recorded local model tags. Read the guides and reports before replaying costly GPU tests. Use versioned protocols for interpretation. Preserve the Step 4 confirmation holdout record.
- `05_Raw_Run_Evidence` holds lossless per-run archives of individual Step 4 calls and decisions. The [archive inventory](05_Raw_Run_Evidence/Run_Archive_Inventory.csv) identifies versions and counts. For inspection, list a bundle with `tar -tf <bundle.tar.gz>`. To rejoin it to the readable project snapshot, extract that bundle into `04_Project_Files` with `tar -xf <bundle.tar.gz> -C 04_Project_Files`. Routine review only requires the existing summaries.
- To audit the human scoring, use the derived results, [OSF source](https://osf.io/hgkaz/), the preserved authors’ R syntax and the project Python pipeline. The two copies of the raw respondent CSV contain source identifiers and IP fields and remain outside this professor-facing distribution. The included derivative removes direct identifiers and provenance records the input hash.

## Coverage and integrity

- [Source inventory](04_Project_Files/Source_File_Inventory.csv) maps copied project files to their original relative paths and SHA-256 hashes.
- [Exclusions and read errors](04_Project_Files/Exclusions_and_Read_Errors.csv) documents source data, transient files and any unavailable originals.
- iCloud could not download the historical `pilot_config_v0_2.json` during packaging. The historical v0.2 rulebook and complete current v0.3 configuration are included.
- The original literature notes and annotated library identify reference-only citations where a full-text copy could not be verified.
- Evidence from technical fixtures, authored choice batteries and deterministic simulations is reported at its own level. Full live LLM society results and human–agent comparisons are planned research.
