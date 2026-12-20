# VANNDIK 2D to 3D Studio

A free browser-based 3D workspace with an optional self-hosted TripoSR image-to-3D inference engine.

## Browser editor
- Upload PNG, JPG, and WEBP images.
- Interactive Three.js viewport with orbit and zoom.
- Browser relief/depth mesh from image luminance.
- Adjustable depth, mesh resolution, and relief contrast.
- Import GLB/GLTF, apply global material color and material presets, switch camera views, add primitive components, and export GLB.
- Responsive desktop and mobile interface.

## Genuine AI image-to-3D (optional, local)
- Connects to the open-source TripoSR model through a local worker at `127.0.0.1:7861`.
- The worker runs on the user's own Windows PC or another self-hosted computer.
- No paid API, hosted inference quota, cloud GPU promise, or paid fallback.
- See [local-engine/README.md](local-engine/README.md) for setup.
- The first run downloads model weights and requires internet access.

## Rp0 GPU workflow outside VANNDIK Local AI Node

A separate Google Colab notebook is provided for users who do not have a local NVIDIA GPU: [Open VANNDIK GenSfM Free GPU notebook](https://colab.research.google.com/github/dickv940-star/VANNDIK-2D-to-3D-Studio/blob/main/notebooks/VANNDIK_GenSfM_Free_GPU_Colab.ipynb).

Select a GPU runtime, run the notebook cells, upload 2–4 views, then download the resulting ZIP and import `mesh.glb` into the Studio. This workflow runs GenSfM in the notebook runtime; it does not use VANNDIK Local AI Node and does not create a permanent inference server or API.

**Free-tier caveat:** Google Colab says GPU availability and usage limits vary, are not guaranteed or unlimited, and free sessions can run for at most 12 hours depending on availability. If no free GPU is allocated or the runtime lacks the required CUDA toolkit/VRAM, inference cannot run there. No paid fallback is used.

## Multi-view AI reconstruction (recommended)

For a stronger reconstruction path, the project now includes an optional GenSfM worker in `gensfm-engine/`. It accepts 2–4 separate views of the same object, or a four-column vertical turnaround sheet that the browser splits into four views, estimates camera poses, and produces a shared textured GLB. This is the intended path for turnaround-style character references.

GenSfM is open-source (MIT code) but requires Linux, an NVIDIA GPU, CUDA, and approximately 5.8 GB of pretrained weights on first use. It is not a free cloud service and cannot run on a CPU-only Intel UHD laptop. See [gensfm-engine/README.md](gensfm-engine/README.md) for setup.

## Important hardware and quality limits
This project does not provide unlimited free GPU compute. Open-source code and model weights avoid per-call API charges, but inference still consumes the computer's CPU, RAM, and/or GPU. A compatible NVIDIA GPU with approximately 6 GB VRAM is recommended. CPU fallback exists but may be very slow and memory-intensive. The default Windows installer configures CPU-only PyTorch; users with a supported NVIDIA GPU must install a matching CUDA-enabled PyTorch build separately.

A single image cannot reveal unseen geometry with certainty. TripoSR estimates the hidden shape; it does not guarantee an accurate back side or automatically split semantic parts such as clothing, skin, wheels, or accessories. Manual mesh editing and additional views are required for those workflows.

## Run the browser editor locally
Serve the repository root with any static HTTP server:
```bash
python -m http.server 8000
```
Open http://localhost:8000. Three.js is loaded from jsDelivr, so an internet connection is required.

## GitHub Pages
Open **Settings → Pages → Deploy from a branch → main → / (root)**, or use the configured Pages workflow.

## Privacy
Browser relief processing happens in the browser. When the optional AI engine is used, the image is sent to the user's own local worker at 127.0.0.1, not to a VANNDIK cloud server.

## Validation status
The browser/editor and local worker code have been improved, but a real TripoSR inference run still must be completed on a supported target PC. A successful Pages deployment does not prove that local AI inference or GPU compatibility works.

## License
MIT for this project. Review the upstream TripoSR license and all dependency/model terms before commercial redistribution.
