# VANNDIK 2D to 3D Studio

Browser-based 3D workspace with an independent, self-hosted AI inference engine.

## Main workflow
- Upload one PNG/JPG/WEBP image.
- Generate a textured 3D mesh using the standalone Stable Fast 3D engine.
- Preview and rotate the generated object in the Three.js viewport.
- Import/export GLB/GLTF, adjust material color/presets, switch camera views, and add primitive components.
- Optionally use the separate GenSfM worker when 2–4 real views of the same object are available.

## Standalone single-image AI engine (primary)
The primary one-image workflow uses Stability AI Stable Fast 3D (SF3D), served by the independent worker in `sf3d-engine/` on `127.0.0.1:7863`.

- Does **not** use VANNDIK Local AI Node or Ollama.
- Does not call paid APIs, hosted inference services, Colab, or paid GPU fallback.
- Runs inference on the user's own NVIDIA computer; uploads and temporary output remain on that computer.
- Produces a textured, UV-unwrapped GLB mesh from one image.
- Requires Linux recommended, NVIDIA CUDA GPU, and approximately 6 GB VRAM according to upstream documentation.
- The upstream model is gated on Hugging Face: users must request access and authenticate with a read token. This is not a paid API, but access approval is required.
- See [sf3d-engine/README.md](sf3d-engine/README.md) for installation and setup.

SF3D estimates unseen geometry from learned priors. It cannot know exact hidden details from one photograph, and its output is not guaranteed to reproduce the exact back side. It creates a mesh directly; it does not claim to generate verified front/right/left/rear reference images.

## Multi-view reconstruction (optional)
The separate GenSfM worker in `gensfm-engine/` accepts 2–4 separate views of the same object or a four-column vertical turnaround sheet. It estimates camera poses and reconstructs a shared textured GLB.

GenSfM requires Linux, NVIDIA CUDA and approximately 5.8 GB of pretrained weights. See [gensfm-engine/README.md](gensfm-engine/README.md). This is optional and does not replace the primary single-image workflow.

## Browser editor and local development
- Browser relief/depth mesh remains available as a non-AI visual effect only.
- Import GLB/GLTF, orbit/zoom, material tint/presets, camera presets, primitive parts, and export GLB.
- Run a static server from the repository root:
  ```bash
  python -m http.server 8000
  ```
  Open http://localhost:8000. Three.js is loaded from jsDelivr, so the editor needs internet access unless its frontend dependencies are self-hosted.

## Hardware and Rp0 reality
Open-source code and self-hosted model weights avoid per-generation API fees, but AI inference still needs GPU compute, electricity, storage and a compatible computer. This project does not promise unlimited free cloud GPU. The current Intel UHD / approximately 8 GB RAM laptop is suitable for frontend development and browser editing, not practical SF3D or GenSfM inference. A separate compatible NVIDIA GPU computer is needed for the intended AI workflow.

After the source, dependencies and model weights have been installed and cached, inference can run without a third-party inference service. Initial installation and model download require internet access.

## Validation status
The standalone SF3D worker and browser integration are newly added. Code/CI checks do not prove real model inference. A supported NVIDIA machine, approved Hugging Face model access, and an end-to-end GLB test are still required before calling this production-ready.

## License
This project is MIT-licensed. Review Stable Fast 3D's upstream code license, gated model terms, and all dependency licenses before redistribution or commercial use.
