# VANNDIK Standalone Stable Fast 3D Engine

Independent single-image 3D inference worker. This service is separate from VANNDIK Local AI Node and Ollama. It does not call any hosted inference API and has no paid fallback.

## What it does
- Accepts one PNG/JPG/WEBP image.
- Runs Stability AI Stable Fast 3D (SF3D) locally.
- Produces a textured, UV-unwrapped GLB mesh.
- Returns the GLB to the browser editor.
- Keeps temporary uploads and output on the machine running this worker.

SF3D is a single-image mesh reconstruction model. It estimates unseen geometry from learned priors; it does not know the exact hidden details of a particular real object. It does not guarantee exact rear-side fidelity or generate verified orthographic reference images. Use the existing GenSfM multi-view worker when several real views are available.

## Requirements
- Linux recommended; Windows support is experimental upstream.
- NVIDIA GPU with CUDA. Upstream reports approximately 6 GB VRAM for one image.
- Python environment compatible with the upstream requirements.
- Several GB disk space for code, dependencies and model weights.
- Hugging Face account, approval to access the gated model, and a read token. This is an access requirement, not a paid API, but approval is not automatic.
- Install a CUDA-enabled PyTorch build matching the host's NVIDIA driver before launching the worker.

## Install and run
1. Install Git, Python 3, NVIDIA driver/CUDA and a CUDA-enabled PyTorch build in `.venv`.
2. Request access to `stabilityai/stable-fast-3d` on Hugging Face and authenticate with `hf auth login` in the same environment.
3. Run `bash start-sf3d.sh`. Review the upstream requirements if the install needs platform-specific CUDA packages.
4. The worker listens on `127.0.0.1:7863`.
5. In VANNDIK Studio, check the standalone SF3D engine, upload one image and generate.

## API
- `GET /health`
- `POST /api/generate` multipart field `file`; returns `model/gltf-binary`.
- 15 MB upload limit, maximum 20 MP.
- One job at a time; other jobs receive HTTP 429.
- 30-minute hard timeout.
- CORS is restricted to VANNDIK Pages and localhost development origins.
- Temporary files are removed after each request.

## Rp0 and privacy
No paid API, hosted GPU, Colab, VANNDIK Local AI Node, Ollama, or cloud inference fallback is used. Inference runs on the user's own NVIDIA computer. Electricity and hardware are not free; this worker cannot provide GPU compute if the host has no suitable GPU. The model weights are gated and require Hugging Face approval. Once code, dependencies and weights are cached, inference can run offline.

## Upstream
- Code: https://github.com/Stability-AI/stable-fast-3d
- Model card/access: https://huggingface.co/stabilityai/stable-fast-3d
- The upstream README describes SF3D as single-image reconstruction, notes Windows support is experimental, and reports around 6 GB VRAM. Review upstream code, model, and dependency licenses before redistribution or commercial use.
