# SimSocieties on Plaksha HPC

Start with **SimSocieties_HPC_Instructions.pdf** in this folder. It covers Mac
setup, cluster login, one short H200 check, the first full society, submission
of the remaining 23, recovery, and collection of the final reports.

`mac_transfer.sh` stages the pinned model files and Ollama runtime, uploads the
study, and retrieves the completed results. `hpc/submit.sh` is the cluster
launcher. The included Step 8 plan, engine, prompts, questionnaire, reference
data, scoring and archived pilots are copied from the desktop experiment.
The HPC launcher supplies the local Ollama port for each job.

The staged Linux binary and four exact model builds are fetched by the setup
script. The cache needs about 25 GB of downloads on the Mac. The short H200
check verifies the model artifact hashes, the archived pilots, and the
original transport before any live main society starts.

The fresh HPC plan starts at 0/24. HPC results use a separate copy and the
Mac collection command writes to `HPC_Results/`.
