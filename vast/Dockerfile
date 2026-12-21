# Vast Gödel image: CUDA llama.cpp server for the newest Heretic model + Lean 4 + FastAPI UI.
# Build (optional; the default path uses a stock PyTorch image and vast/onstart.sh installs everything):
#   docker build -t vast-godel -f vast/Dockerfile .
FROM pytorch/pytorch:2.8.0-cuda12.8-cudnn9-runtime

ENV DEBIAN_FRONTEND=noninteractive \
    ELAN_HOME=/opt/elan \
    PATH=/opt/elan/bin:/opt/llama:$PATH \
    LLAMA_TAG=b13561

RUN apt-get update && apt-get install -y --no-install-recommends \
      curl ca-certificates git aria2 build-essential bubblewrap libgomp1 python3 python3-pip \
 && rm -rf /var/lib/apt/lists/*

# Lean 4 (elan, stable toolchain)
RUN curl -sSf https://elan.lean-lang.org/elan-init.sh | sh -s -- -y --default-toolchain stable

# llama.cpp prebuilt CUDA 12.8 server
RUN mkdir -p /opt/llama && cd /opt/llama \
 && curl -sL https://github.com/ggml-org/llama.cpp/releases/download/${LLAMA_TAG}/llama-${LLAMA_TAG}-bin-ubuntu-cuda-12.8-x64.tar.gz | tar -xz --strip-components=1 \
 && curl -sL https://github.com/ggml-org/llama.cpp/releases/download/${LLAMA_TAG}/cudart-llama-${LLAMA_TAG}-bin-ubuntu-cuda-12.8-x64.tar.gz | tar -xz --strip-components=1 || true

WORKDIR /opt/vast-godel
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .

EXPOSE 8080
CMD ["bash", "vast/onstart.sh"]
