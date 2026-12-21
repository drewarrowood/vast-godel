#!/bin/bash
# Vast Gödel onstart: runs ON the Vast instance. Secret-free.
# 1) Lean 4 (elan) + sanity check, 2) llama.cpp CUDA + newest Heretic weights (converted to GGUF),
# 3) FastAPI + Web UI on $UI_PORT (default 8080), 4) optional cloudflared quick tunnel.
#
# Environment (all optional):
#   REPO_URL / REPO_REF     git source of this repository (default: https://github.com/drewarrowood/vast-godel main)
#   HERETIC_REPO            HF repo of the Heretic checkpoint (default newest: ApocalypseParty/Muse-Glimmer-1.5-30B-Heretic-t44-DPO)
#   QUANT                   GGUF quantisation (default Q5_K_M)
#   CTX                     context size (default 32768)
#   LLAMA_TAG               llama.cpp release (default b13561)
#   UI_PORT                 UI port (default 8080)
#   ENABLE_TUNNEL=1         start a cloudflared quick tunnel and write the URL to /workspace/vast-godel-run/public_url.txt
set -u
RUN=/workspace/vast-godel-run
SRC=/workspace/vast-godel-src
mkdir -p "$RUN"
exec > >(tee -a "$RUN/onstart.log") 2>&1
echo "[$(date '+%F %T')] === Vast Gödel onstart ==="

REPO_URL=${REPO_URL:-https://github.com/drewarrowood/vast-godel}
REPO_REF=${REPO_REF:-main}
HERETIC_REPO=${HERETIC_REPO:-ApocalypseParty/Muse-Glimmer-1.5-30B-Heretic-t44-DPO}
QUANT=${QUANT:-Q5_K_M}
CTX=${CTX:-32768}
LLAMA_TAG=${LLAMA_TAG:-b13561}
UI_PORT=${UI_PORT:-8080}
MODEL_PORT=${MODEL_PORT:-8081}

export DEBIAN_FRONTEND=noninteractive
apt-get update -qq && apt-get install -y -qq curl ca-certificates git aria2 cmake build-essential bubblewrap libgomp1 python3 python3-pip python3-venv >/dev/null 2>&1 || true

# Source
if [ -d /opt/vast-godel/server ]; then
  SRC=/opt/vast-godel
elif [ ! -d "$SRC/.git" ] && [ ! -f "$SRC/server/app.py" ]; then
  git clone --depth 1 -b "$REPO_REF" "$REPO_URL" "$SRC" || { echo "source unavailable: $REPO_URL"; }
fi
cd "$SRC" || exit 1

# 1) Lean 4
export ELAN_HOME=${ELAN_HOME:-/opt/elan}
export PATH="$ELAN_HOME/bin:$PATH"
if ! command -v lean >/dev/null 2>&1; then
  curl -sSf https://elan.lean-lang.org/elan-init.sh | sh -s -- -y --default-toolchain stable
fi
lean --version | tee "$RUN/lean_version.txt"
python3 lean/lean_runner.py lean/examples/DiagonalLemma.lean > "$RUN/lean_smoke_diagonal.json" || true
python3 lean/lean_runner.py lean/examples/TruthVsProvability.lean > "$RUN/lean_smoke_truth.json" || true
python3 -c 'import json; print("lean smoke:", [json.load(open(f))["verified"] for f in ("'"$RUN"'/lean_smoke_diagonal.json", "'"$RUN"'/lean_smoke_truth.json")])' || true

# 2) llama.cpp CUDA + Heretic weights
LLAMA_DIR=$RUN/llama-$LLAMA_TAG
if [ ! -x "$LLAMA_DIR/llama-server" ]; then
  mkdir -p "$LLAMA_DIR" && cd "$LLAMA_DIR"
  curl -sL https://github.com/ggml-org/llama.cpp/releases/download/$LLAMA_TAG/llama-$LLAMA_TAG-bin-ubuntu-cuda-12.8-x64.tar.gz | tar -xz --strip-components=1
  curl -sL https://github.com/ggml-org/llama.cpp/releases/download/$LLAMA_TAG/cudart-llama-$LLAMA_TAG-bin-ubuntu-cuda-12.8-x64.tar.gz | tar -xz --strip-components=1 || true
  cd "$SRC"
fi
export LD_LIBRARY_PATH="$LLAMA_DIR:${LD_LIBRARY_PATH:-}"
MODEL_DIR=$RUN/models
mkdir -p "$MODEL_DIR"
GGUF=$MODEL_DIR/heretic-$QUANT.gguf
if [ ! -s "$GGUF" ]; then
  if [ -n "${HERETIC_GGUF_URL:-}" ]; then
    aria2c -q -x 16 -s 16 -d "$MODEL_DIR" -o "$(basename "$GGUF")" "$HERETIC_GGUF_URL"
  else
    echo "[$(date '+%F %T')] downloading $HERETIC_REPO (BF16 safetensors) and converting to $QUANT"
    python3 -m pip install -q --break-system-packages huggingface_hub numpy sentencepiece 2>/dev/null || pip install -q huggingface_hub numpy sentencepiece
    if [ ! -d "$RUN/llama.cpp-src" ]; then
      git clone --depth 1 --branch "$LLAMA_TAG" https://github.com/ggml-org/llama.cpp "$RUN/llama.cpp-src" || git clone --depth 1 https://github.com/ggml-org/llama.cpp "$RUN/llama.cpp-src"
    fi
    python3 -c "from huggingface_hub import snapshot_download; snapshot_download('$HERETIC_REPO', local_dir='$MODEL_DIR/hf', allow_patterns=['*.safetensors','*.json','*.jinja','tokenizer*'])"
    python3 "$RUN/llama.cpp-src/convert_hf_to_gguf.py" "$MODEL_DIR/hf" --outtype auto --outfile "$MODEL_DIR/heretic-f16.gguf"
    "$LLAMA_DIR/llama-quantize" "$MODEL_DIR/heretic-f16.gguf" "$GGUF" "$QUANT"
    rm -f "$MODEL_DIR/heretic-f16.gguf"
    rm -rf "$MODEL_DIR/hf"
  fi
fi
echo "[$(date '+%F %T')] weights: $(ls -lh "$GGUF" | awk '{print $5, $9}')"

if ! curl -s localhost:$MODEL_PORT/health >/dev/null 2>&1; then
  nohup "$LLAMA_DIR/llama-server" -m "$GGUF" --alias vast-godel --host 127.0.0.1 --port $MODEL_PORT \
    -ngl 999 -c "$CTX" -fa on --jinja > "$RUN/llama-server.log" 2>&1 &
  echo $! > "$RUN/llama-server.pid"
fi
for i in $(seq 1 180); do curl -s localhost:$MODEL_PORT/health 2>/dev/null | grep -q ok && break; sleep 5; done

# 3) FastAPI + UI
python3 -m pip install -q --break-system-packages -r requirements.txt 2>/dev/null || pip install -q -r requirements.txt
export VAST_GODEL_VAST_URL=http://127.0.0.1:$MODEL_PORT/v1
export VAST_GODEL_VAST_MODEL=vast-godel
export VAST_GODEL_HERETIC_REPO="$HERETIC_REPO"
if ! curl -s localhost:$UI_PORT/api/state >/dev/null 2>&1; then
  nohup python3 -m uvicorn server.app:app --host 0.0.0.0 --port $UI_PORT > "$RUN/ui.log" 2>&1 &
  echo $! > "$RUN/ui.pid"
fi

# 4) optional tunnel
if [ "${ENABLE_TUNNEL:-0}" = "1" ]; then
  if [ ! -x /usr/local/bin/cloudflared ]; then
    curl -sL -o /usr/local/bin/cloudflared https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64 && chmod +x /usr/local/bin/cloudflared
  fi
  nohup /usr/local/bin/cloudflared tunnel --no-autoupdate --url http://127.0.0.1:$UI_PORT > "$RUN/cloudflared.log" 2>&1 &
  for i in $(seq 1 30); do
    url=$(grep -o 'https://[a-z0-9-]*\.trycloudflare\.com' "$RUN/cloudflared.log" | head -1)
    [ -n "$url" ] && { echo "$url" > "$RUN/public_url.txt"; echo "UI: $url"; break; }
    sleep 2
  done
fi
echo "[$(date '+%F %T')] === onstart done: UI on port $UI_PORT, model on 127.0.0.1:$MODEL_PORT ==="
