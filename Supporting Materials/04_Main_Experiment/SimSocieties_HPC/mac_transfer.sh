#!/bin/bash
# Run on the Mac that will upload the experiment.
set -euo pipefail
ROOT=$(cd -- "$(dirname -- "$0")" && pwd)
ASSETS="$ROOT/assets"
HOST="10.1.45.201"
RELEASE="https://github.com/ollama/ollama/releases/download/v0.40.13"
LINUX="ollama-linux-amd64.tar.zst"
LINUX_SHA="c9490e0f520be21271d969e6703f012268b1d39f8b70dd58854e5bfef7a75bb6"
DARWIN="ollama-darwin.tgz"
DARWIN_SHA="bae29252232b9e1358cf5801a7d65a07442af18fb5467cb68c7fc3711f59c511"

hash() {
    shasum -a 256 "$1" | awk '{print $1}'
}

download() {
    local name="$1" wanted="$2" target="$ASSETS/$1"
    if [[ -f "$target" && "$(hash "$target")" == "$wanted" ]]; then
        return
    fi
    curl --fail --location --retry 3 "$RELEASE/$name" -o "$target.part"
    if [[ "$(hash "$target.part")" != "$wanted" ]]; then
        echo "Checksum mismatch for $name. Re-run prepare to download it again." >&2
        exit 1
    fi
    mv -f "$target.part" "$target"
}

cache_manifest() {
    local name="${1%%:*}" tag="${1#*:}"
    printf '%s/models/manifests-v2/ollama.com/library/%s/%s\n' "$ASSETS" "$name" "$tag"
}

models_cached() {
    local model expected manifest
    while IFS=$'\t' read -r model expected; do
        manifest=$(cache_manifest "$model")
        [[ -f "$manifest" && "$(hash "$manifest")" == "$expected" ]] || return 1
    done < "$ROOT/hpc/models.tsv"
}

prepare() {
    mkdir -p "$ASSETS"
    download "$LINUX" "$LINUX_SHA"
    if models_cached; then
        echo "The four pinned manifests are already staged."
        return
    fi

    download "$DARWIN" "$DARWIN_SHA"
    mkdir -p "$ASSETS/mac_ollama" "$ASSETS/models"
    if [[ ! -f "$ASSETS/mac_ollama/.extracted" ]]; then
        tar -xzf "$ASSETS/$DARWIN" -C "$ASSETS/mac_ollama"
        touch "$ASSETS/mac_ollama/.extracted"
    fi
    local ollama port model expected manifest attempt
    ollama=$(find "$ASSETS/mac_ollama" -type f -name ollama -print | sed -n '1p')
    if [[ -z "$ollama" || ! -x "$ollama" ]]; then
        echo "The pinned macOS archive did not contain an executable Ollama CLI." >&2
        exit 1
    fi
    export OLLAMA_MODELS="$ASSETS/models"
    export OLLAMA_NOPRUNE=1
    port=$((23000 + RANDOM))
    export OLLAMA_HOST="127.0.0.1:$port"
    "$ollama" serve > "$ASSETS/mac_ollama.log" 2>&1 &
    server_pid=$!
    finish_download_server() {
        kill "$server_pid" 2>/dev/null || true
        wait "$server_pid" 2>/dev/null || true
    }
    trap finish_download_server EXIT
    for ((attempt=0; attempt<90; attempt++)); do
        if ! kill -0 "$server_pid" 2>/dev/null; then
            cat "$ASSETS/mac_ollama.log" >&2
            exit 1
        fi
        if grep -Fq "Listening on 127.0.0.1:$port" "$ASSETS/mac_ollama.log" &&
           curl -fsS "http://$OLLAMA_HOST/api/version" >/dev/null 2>&1; then
            break
        fi
        sleep 1
    done
    if (( attempt == 90 )); then
        echo "Ollama did not start. See assets/mac_ollama.log." >&2
        exit 1
    fi
    while IFS=$'\t' read -r model expected; do
        manifest=$(cache_manifest "$model")
        if [[ -f "$manifest" && "$(hash "$manifest")" == "$expected" ]]; then
            continue
        fi
        "$ollama" pull "$model"
        if [[ ! -f "$manifest" || "$(hash "$manifest")" != "$expected" ]]; then
            echo "Registry returned a different build for $model. Follow the exact Windows cache transfer in the PDF." >&2
            exit 1
        fi
    done < "$ROOT/hpc/models.tsv"
    echo "The four pinned builds and the Linux Ollama archive are staged."
}

case "${1:-}" in
    prepare)
        prepare
        ;;
    upload|collect)
        username="${2:-}"
        if [[ ! "$username" =~ ^[a-zA-Z0-9._-]+$ ]]; then
            echo "Pass your own Plaksha username after $1." >&2
            exit 1
        fi
        remote="$username@$HOST"
        if [[ "$1" == "upload" ]]; then
            if [[ ! -f "$ASSETS/$LINUX" || "$(hash "$ASSETS/$LINUX")" != "$LINUX_SHA" ]] || ! models_cached; then
                echo "Run bash mac_transfer.sh prepare first, or copy in the exact model cache from the PDF." >&2
                exit 1
            fi
            ssh "$remote" 'mkdir -p "$HOME/SimSocieties_HPC/logs" "/scratch/$USER/SimSocieties_HPC_assets"'
            rsync -aP --exclude=/assets/ --exclude=/HPC_Results/ --exclude=/logs/ --exclude=/hpc_state/ \
                --exclude=/Step_8_Experiment/results/main/ --exclude=/Step_8_Experiment/reports/main/ \
                --exclude=.DS_Store --exclude=__pycache__ \
                "$ROOT/" "$remote:~/SimSocieties_HPC/"
            rsync -aP "$ASSETS/$LINUX" "$ASSETS/models" "$remote:/scratch/$username/SimSocieties_HPC_assets/"
            echo "Upload complete. Log in, then cd ~/SimSocieties_HPC."
        else
            ssh "$remote" 'grep -Fq "24/24 societies completed." "$HOME/SimSocieties_HPC/Step_8_Experiment/reports/main/REPORT.md"' ||
                { echo "Generate the complete 24/24 report on HPC before collecting." >&2; exit 1; }
            mkdir -p "$ROOT/HPC_Results"
            for layout in Step_8_Experiment/results/main Step_8_Experiment/reports/main hpc_state logs; do
                mkdir -p "$ROOT/HPC_Results/$layout"
                rsync -aP "$remote:~/SimSocieties_HPC/$layout/" "$ROOT/HPC_Results/$layout/"
            done
            echo "Saved raw runs, reports, Slurm logs and validation results in $ROOT/HPC_Results."
        fi
        ;;
    *)
        echo "Usage: bash mac_transfer.sh prepare | upload YOUR_USERNAME | collect YOUR_USERNAME" >&2
        exit 1
        ;;
esac
