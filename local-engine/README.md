# VANNDIK Local AI 3D Engine (experimental)

This optional local worker connects the static GitHub Pages app to the open-source TripoSR image-to-3D model. It does not use a paid API or upload images to a VANNDIK server. The image is sent only to the user's own machine at 127.0.0.1.

## Requirements
- Windows 10/11, Git, Python 3.10 recommended.
- NVIDIA GPU with about 6 GB VRAM is recommended for practical generation. TripoSR can fall back to CPU, but CPU generation may be extremely slow and memory-intensive.
- Free disk space for Python packages and model weights (several GB).
- This is a local optional engine, not hosted GPU inference. GitHub Pages and Cloudflare static hosting do not run the model.

## Setup (Windows)
1. Open this folder in PowerShell.
2. Clone the upstream MIT-licensed model:
   `git clone https://github.com/VAST-AI-Research/TripoSR.git TripoSR`
3. Run `start-local-engine.bat`. It creates a virtual environment, installs dependencies, and starts the local API on http://127.0.0.1:7861.
4. Keep the terminal open while generating. Open the VANNDIK Studio website and use the AI Image-to-3D option when the local engine reports ready.

The first generation may download model weights from Hugging Face and can take longer. You must have internet access for initial dependency/model downloads.

## Privacy and safety
- API binds only to 127.0.0.1; it is not exposed to the LAN or public internet.
- Only the GitHub Pages origin and local development origins are allowed by CORS.
- Upload limit is 15 MB; only one job can run at a time; temporary input/output files are removed when the request finishes.
- No automatic publishing, no cloud inference, and no paid fallback.

## Limitations
- Single-image reconstruction estimates hidden geometry; it cannot know unseen details with certainty.
- The current adapter exports GLB using TripoSR's built-in GLB output mode. This experimental integration needs testing on a supported GPU before production use.
- On low-spec Intel integrated graphics / CPU-only laptops, the model may be impractically slow. Use the browser Relief mode there, or run the local worker on a separate PC with a compatible GPU.

## Upstream
- Model/code: https://github.com/VAST-AI-Research/TripoSR
- License: MIT (review upstream license and model terms before commercial redistribution).
