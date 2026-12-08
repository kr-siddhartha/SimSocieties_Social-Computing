# Analysis and figure sources

The verified main_verified.json supplies the 65 completed main societies, seven stopped main attempts, matched seeds, daily records, and questionnaire checkpoints used in the paper.

The portable analyze_main_runs.py reads the supplied HPC archive using paths relative to its own location. To reproduce the analysis without overwriting the archived JSON, run that script by its path from a separate working directory. It writes a main_verified.json into the working directory. The check_sensitivity_and_behavior.py script reads the archived JSON beside itself and the matching raw results. It computes the sensitivity contrasts and the exploratory 75% concern and sharing results. Install requirements.txt before running these scripts.

Original_Analysis_Sources and Presentation_Sources preserve the authoring and verification code for provenance. Some historical scripts retain their original machine paths. The editable paper and PowerPoint are usable without the original authoring environment.
