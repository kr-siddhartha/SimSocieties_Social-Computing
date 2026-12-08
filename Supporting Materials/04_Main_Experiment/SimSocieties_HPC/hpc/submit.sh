#!/bin/bash
# Run on the Plaksha login node inside your uploaded SimSocieties_HPC folder.
set -eo pipefail
cd -- "$(dirname -- "$0")/.."
module load python
set -u
mkdir -p logs
gpu="${SIMSOCIETIES_H200_TYPE:-}"
if [[ -z "$gpu" ]]; then
    advertised=$(sinfo -h -p h200 -o '%G')
    if [[ "$advertised" =~ gpu:([[:alnum:]_.-]*[hH]200[[:alnum:]_.-]*): ]]; then
        gpu="${BASH_REMATCH[1]}"
    else
        gpu=h200
    fi
fi
if [[ ! "$gpu" =~ ^[a-zA-Z0-9_.-]+$ ]]; then
    echo "Set SIMSOCIETIES_H200_TYPE to the H200 resource name in sinfo." >&2
    exit 2
fi
settings=(-A rajesh.sharma "--gres=gpu:$gpu:1")
runtime="${SIMSOCIETIES_JOB_TIME:-03:00:00}"

case "${1:-}" in
    preflight)
        sbatch "${settings[@]}" --time=00:30:00 --job-name=ss-check hpc/job.sbatch preflight
        ;;
    first)
        python3 -B hpc/study.py ready
        sbatch "${settings[@]}" --time="$runtime" --job-name=ss-01a hpc/job.sbatch fresh 01a
        ;;
    remaining)
        parallel="${2:-1}"
        if [[ "$parallel" != 1 && "$parallel" != 2 ]]; then
            echo "Choose one or two concurrent H200 jobs." >&2
            exit 2
        fi
        indices=$(python3 -B hpc/study.py pending)
        if [[ -z "$indices" ]]; then
            echo "Every society has been started. See python3 -B hpc/study.py status."
            exit 0
        fi
        sbatch "${settings[@]}" --time="$runtime" "--array=$indices%$parallel" \
            --job-name=ss-main --output=logs/%x-%A_%a.out --error=logs/%x-%A_%a.err hpc/job.sbatch array
        ;;
    resume|retry)
        society="${2:-}"
        if [[ ! "$society" =~ ^0[1-8][acr]$ ]]; then
            echo "Pass a society ID such as 01a or 04c." >&2
            exit 2
        fi
        python3 -B hpc/study.py ready
        sbatch "${settings[@]}" --time="$runtime" "--job-name=ss-$society" hpc/job.sbatch "$1" "$society"
        ;;
    *)
        echo "Usage: bash hpc/submit.sh preflight | first | remaining [1|2] | resume SOCIETY | retry SOCIETY" >&2
        exit 2
        ;;
esac
