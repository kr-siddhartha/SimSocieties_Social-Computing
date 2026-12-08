# SimSocieties supporting materials

The parent submission folder contains the final paper and the final 15-slide presentation as PDFs. Authors: Garvit Jain, Siddhartha Kumar, and Prof. Rajesh Sharma.

| Folder | Contents |
| --- | --- |
| 01_Final_Source_and_Editable_Slides | Final PowerPoint with speaker notes, current Overleaf ZIP, editable TeX, and all four paper figures. |
| 02_Sub_Evaluations | Earlier project presentations, reports, research library, rulebook, model screening, world tests, mixed-model and standalone Steps 6 and 7, and the 19 November professor handoff. |
| 03_Dataset_and_Questionnaire | English PVQ-RR forms, the 719 German volunteer records with only the fields used in scoring, the analysis code, the 19 reference means, and the 713-person check. |
| 04_Main_Experiment | Frozen plans, prompts, validated model settings, runner scripts, all nine pilots and all 72 main attempts. |
| 05_Analysis_and_Figure_Sources | Verified main analysis, portable comparison and behavioral checks, and the scripts and inputs used to generate figures and slides. |
| 06_Historical_Packages | Earlier release versions and the compressed iCloud archive of detailed early-run results. |

## Review the results

Open 04_Main_Experiment/Main_Run_Index_All_72.csv. Each row gives the condition, seed, completion status, convergence, water outcome, stop reason where applicable, and a path to the original run directory. Completed_Society_Checkpoints.csv and Daily_Water_Ledger.csv in the same folder collect the scored checkpoints and the daily water outcomes.

| Water supply | Completed main runs | Stopped main runs |
| --- | ---: | ---: |
| 75% | 24 | 0 |
| 100% | 22 | 2 |
| 125% | 19 | 5 |
| Total | 65 | 7 |

The 75% primary analysis uses eight matched seeds. The cross-supply comparison uses the four seeds that finished all nine conditions. The nine pilots are separate. Stopped attempts have a recorded error and no Day 7 measurement.

For any completed run, s6/public_events.jsonl contains the public proposals, replies, and policy events. The s6/day_*.json files hold the water accounts. In s7/reports/full, raw_answers.csv contains the 57-item model ratings and value_vectors.csv contains scored values. The stopped runs preserve the available records and errors. Diagnostic reproductions and scheduler logs are in the 100% and 125% archive.

See 04_Main_Experiment/WHERE_TO_FIND_PILOTS.md for the primary pilot locations. The original professor handoff and early project archive provide the detailed earlier evidence.

## Reproduce the calculations

The data guide is 03_Dataset_and_Questionnaire/Human_Reference/README.md. Its study input includes the questionnaire ratings and the field required to reproduce the sensitivity subset. It excludes source identifiers, timestamps, and IP addresses. Five scoring outputs reproduced exactly.

The portable analysis scripts are documented in 05_Analysis_and_Figure_Sources/README.md. To rerun the experiment, use the HPC instructions preserved beside the code. Those instructions obtain the pinned weights and Ollama runtime. The staged model manifests and checksum inventory are supplied for comparison.

The file manifest lists every supporting file and its SHA-256 checksum. When uploading the parent submission folder to Drive, preserve this folder structure so the paper, slides, results, and source remain together.

The earlier iCloud project folder contains online-only items listed in 02_Sub_Evaluations/01_Original_Project_iCloud/iCloud_Online_Only.csv. See that index for the files still awaiting download.

## Verification

The portable run analysis reproduced the paper's saved results for 65 completed and seven stopped main societies, including the questionnaire checkpoints, daily water data, and matched seeds. The historical ZIPs were checked for copies of the identifying survey source. The early iCloud index lists 74 online-only items, including earlier setup notes and sub-evaluation materials.
