#!/bin/bash
# Submit from the Plaksha login node. Inference runs on the assigned H200.
set -eo pipefail
cd -- "$(dirname -- "$0")/.."
module load python
set -u

level="${1:-}"
action="${2:-}"
case "$level:$action:$#" in
    100:pilots:2|125:pilots:2|100:first:2|125:first:2|100:remaining:2|125:remaining:2) ;;
    100:resume:4|125:resume:4|100:retry:4|125:retry:4) ;;
    *)
        echo "Usage: bash water_extension/submit.sh {100|125} {pilots|first|remaining|resume PHASE ID|retry PHASE ID}" >&2
        exit 2
        ;;
esac

mkdir -p water_extension/logs
exec 9>water_extension/submission.lock
if ! flock -n 9; then
    echo "A water extension submission is already in progress." >&2
    exit 2
fi
active=$(squeue -h -u "$USER" -o '%j')
if grep -q '^ssw-' <<< "$active"; then
    echo "A water extension job is already queued or running. See squeue -u \"$USER\"." >&2
    exit 2
fi

assets="/scratch/$USER/SimSocieties_HPC_assets"
if [[ ! -x "$assets/ollama-0.40.13/bin/ollama" || ! -d "$assets/models" ]]; then
    echo "The staged 75% Ollama setup is missing. See the guide before submitting." >&2
    exit 2
fi

advertised=$(sinfo -h -p h200 -o '%G')
if [[ "$advertised" =~ gpu:([[:alnum:]_.-]*[hH]200[[:alnum:]_.-]*): ]]; then
    gpu="${BASH_REMATCH[1]}"
else
    gpu=h200
fi
settings=(-A rajesh.sharma "--gres=gpu:$gpu:1")

case "$action" in
    pilots|remaining)
        indices=$(python3 -B water_extension/water.py queue "$level" "$action")
        if [[ -z "$indices" ]]; then
            echo "No unstarted societies for this stage. See the status and recovery instructions."
            exit 0
        fi
        phase=pilot
        if [[ "$action" == remaining ]]; then
            phase=main
        fi
        sbatch "${settings[@]}" "--array=$indices%1" "--job-name=ssw-$level-$phase" \
            --output=water_extension/logs/%x-%A_%a.out --error=water_extension/logs/%x-%A_%a.err \
            water_extension/job.sbatch "$level" "$phase" array
        ;;
    first)
        society=$(python3 -B water_extension/water.py queue "$level" first)
        sbatch "${settings[@]}" "--job-name=ssw-$level-$society" \
            water_extension/job.sbatch "$level" main fresh "$society"
        ;;
    resume|retry)
        society=$(python3 -B water_extension/water.py queue "$level" "$action" "$3" "$4")
        sbatch "${settings[@]}" "--job-name=ssw-$level-$society" \
            water_extension/job.sbatch "$level" "$3" "$action" "$society"
        ;;
esac
