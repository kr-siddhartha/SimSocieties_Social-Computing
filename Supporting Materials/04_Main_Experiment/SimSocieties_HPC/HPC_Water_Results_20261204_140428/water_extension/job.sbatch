#!/bin/bash
#SBATCH --job-name=simsocieties
#SBATCH --partition=h200
#SBATCH --cpus-per-task=8
#SBATCH --mem=48G
#SBATCH --time=03:00:00
#SBATCH --output=water_extension/logs/%x-%j.out
#SBATCH --error=water_extension/logs/%x-%j.err

set -eo pipefail
cd "$SLURM_SUBMIT_DIR"
module load python
set -u
level="$1"
phase="$2"
mode="$3"
ASSETS="/scratch/$USER/SimSocieties_HPC_assets"
RUNTIME="$ASSETS/ollama-0.40.13"

if [[ "$(uname -m)" != x86_64 ]]; then
    echo "This package stages the Linux x86_64 release. Check the allocated node architecture." >&2
    exit 1
fi
echo "Slurm $SLURM_JOB_ID on $(hostname)"
echo "CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-unset}"
nvidia-smi -L
if [[ -z "${CUDA_VISIBLE_DEVICES:-}" || "$CUDA_VISIBLE_DEVICES" == *,* ]]; then
    echo "Expected exactly one Slurm-assigned CUDA device." >&2
    exit 1
fi
if ! nvidia-smi --query-gpu=name --format=csv,noheader | grep -q H200; then
    echo "Expected an NVIDIA H200 on this compute node." >&2
    exit 1
fi

python3 -B hpc/study.py ready

if [[ ! -x "$RUNTIME/bin/ollama" || ! -d "$ASSETS/models" ]]; then
    echo "The staged Ollama installation or model cache is missing. See the setup steps." >&2
    exit 1
fi

unset OLLAMA_FLASH_ATTENTION OLLAMA_KV_CACHE_TYPE OLLAMA_LLM_LIBRARY OLLAMA_GO_TEMPLATE
unset LLAMA_ARG_FIT LLAMA_ARG_FIT_TARGET
export OLLAMA_MODELS="$ASSETS/models" OLLAMA_NOPRUNE=1 OLLAMA_NO_CLOUD=1
export OLLAMA_NUM_PARALLEL=1 OLLAMA_MAX_LOADED_MODELS=1
export OMP_NUM_THREADS="$SLURM_CPUS_PER_TASK"
export SIMSOCIETIES_JOB_PORT
SIMSOCIETIES_JOB_PORT=$(python3 -B -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')
export OLLAMA_HOST="127.0.0.1:$SIMSOCIETIES_JOB_PORT"
log_job="$SLURM_JOB_ID"
if [[ -n "${SLURM_ARRAY_TASK_ID:-}" ]]; then
    log_job="${SLURM_ARRAY_JOB_ID}_${SLURM_ARRAY_TASK_ID}"
fi
server_log="water_extension/logs/ollama-$log_job.log"
"$RUNTIME/bin/ollama" serve > "$server_log" 2>&1 &
server_pid=$!

cleanup() {
    kill "$server_pid" 2>/dev/null || true
    wait "$server_pid" 2>/dev/null || true
}
trap cleanup EXIT
trap 'exit 143' TERM
trap 'exit 130' INT

for ((attempt=0; attempt<120; attempt++)); do
    if ! kill -0 "$server_pid" 2>/dev/null; then
        tail -30 "$server_log" >&2
        exit 1
    fi
    if grep -Fq "Listening on $OLLAMA_HOST" "$server_log" &&
       curl -fsS "http://$OLLAMA_HOST/api/version" >/dev/null 2>&1; then
        break
    fi
    sleep 1
done
if (( attempt == 120 )); then
    echo "Ollama did not become ready. See $server_log." >&2
    exit 1
fi

case "$mode" in
    array)
        society=$(python3 -B water_extension/water.py job-id "$level" "$phase" "$SLURM_ARRAY_TASK_ID")
        python3 -B water_extension/water.py run "$level" "$phase" "$society"
        ;;
    fresh|resume|retry)
        python3 -B water_extension/water.py run "$level" "$phase" "$4" --recovery "$mode"
        ;;
    *)
        echo "Unknown water extension mode $mode." >&2
        exit 2
        ;;
esac
