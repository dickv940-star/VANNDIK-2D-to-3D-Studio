# VANNDIK Local AI 3D Engine

The optional local worker connects the static VANNDIK Studio website to the open-source TripoSR image-to-3D model. It uses no paid API, hosted inference quota, or VANNDIK cloud upload. Uploaded images are sent to the user's own computer at 127.0.0.1.

## Requirements
- Windows 10/11 x64, Git, Python 3.10 x64.
- NVIDIA GPU with approximately 6 GB VRAM recommended for practical generation. The Windows launcher installs CPU-only PyTorch by default so it does not require NVIDIA hardware; CPU generation can be very slow and memory-intensive. For an NVIDIA workstation, install a matching CUDA-enabled PyTorch build in the virtual environment before launching.
- Several GB of free disk space for dependencies and model weights.
- Internet is needed for initial source, package, and model-weight downloads. After setup and model caching, inference can run locally.
- GitHub Pages and Cloudflare static hosting do not provide GPU inference.

## Setup (Windows)
1. Download/clone this repository and open `local-engine`.
2. Run `start-local-engine.bat`. It clones the upstream TripoSR repository if needed, creates a Python 3.10 virtual environment, installs dependencies, and starts the API at `http://127.0.0.1:7861`.
3. Keep the terminal open. In VANNDIK Studio, click **Cek koneksi AI lokal**.
4. When the status says TripoSR is ready, upload a PNG/JPG/WEBP image and click **AI Image-to-3D · TripoSR lokal**.
5. Wait for generation to finish. The first run can take longer while model weights are downloaded. Then rotate, edit materials, add primitive parts, and export GLB.

If setup fails, read the full error in the terminal. Do not treat the website's static deployment as proof that AI inference is working.

## API and safeguards
- API binds only to `127.0.0.1`; it is not exposed to the LAN or public internet.
- CORS is restricted to the VANNDIK GitHub Pages origin, the configured VANNDIK Pages domain, and localhost development origins.
- Upload limit: 15 MB. Images must be valid PNG/JPG/WEBP, at least 16×16, and no larger than 20 megapixels.
- One inference job at a time; concurrent jobs receive HTTP 429.
- Inference timeout: 30 minutes. Temporary input/output files are removed after the request.
- No automatic publishing, cloud inference, paid fallback, or paid API key.

## Hardware reality
This is self-hosted compute, not free unlimited cloud GPU. The model and source are open-source, but the computer still supplies CPU/RAM/GPU resources. On a CPU-only Intel laptop, inference may be impractically slow or run out of memory. For regular use, run the same local worker on a separate PC with a compatible NVIDIA GPU. No GPU server is bundled or paid for by this project.

## Reconstruction limitations
TripoSR estimates a 3D object from one image. It cannot reliably recover unseen geometry, the true back side, or independently editable semantic parts such as skin, clothing, wheels, or accessories. For more accurate geometry, provide multiple views in a future multi-view workflow or manually edit the generated mesh in a dedicated 3D editor.

## Upstream
- TripoSR code and weights: https://github.com/VAST-AI-Research/TripoSR
- Upstream license: MIT. Review upstream model and dependency licenses before commercial redistribution.
