---
title: VANNDIK 2D to 3D Studio
emoji: 🧊
colorFrom: cyan
colorTo: blue
sdk: gradio
app_file: app.py
python_version: "3.12"
pinned: false
---

# VANNDIK 2D to 3D Studio

## Native browser AI (no GPU server / Rp0)
The Studio includes a browser-side depth-to-mesh path using Transformers.js and `onnx-community/depth-anything-v2-small` (Apache-2.0). The model is downloaded from Hugging Face on first use and inference runs in the visitor's browser using WebGPU when available, with a WASM/CPU fallback. The resulting depth map is converted into a textured Three.js mesh and exported as GLB. There is no per-request API, server GPU, token, subscription, or usage quota for this path. Usage is limited by the visitor's own device performance, browser memory, and internet access for the initial model download. This produces a depth-based surface mesh, not a watertight object reconstruction; hidden back-side geometry is not recovered from one image.

**Important:** This is browser computation, not remote unlimited cloud compute. Users do not install a separate engine, but their device performs the inference while the web page is open.

Model source: https://huggingface.co/onnx-community/depth-anything-v2-small (Apache-2.0). Transformers.js: https://github.com/huggingface/transformers.js.

Browser-based 3D workspace with a web-hosted open-source AI engine.

## Web-only workflow
- Open the Studio in a browser; no Python, Ollama, VANNDIK Local AI Node, GPU driver, or AI engine is installed on the user's device.
- Upload one PNG/JPG/WEBP image.
- The browser sends the image to the VANNDIK TripoSR Gradio Space.
- The Space requests Hugging Face ZeroGPU for inference and returns a GLB file.
- The Studio loads the GLB into its Three.js viewport for rotation, material editing, import/export.

## AI engine and hosting
The Hugging Face Space entrypoint is at the repository root (\`app.py\` and \`requirements.txt\`); the reference copy is in [hf-space/](hf-space/). It uses [TripoSR](https://github.com/VAST-AI-Research/TripoSR), an MIT-licensed single-image 3D reconstruction project. The Space is designed for Hugging Face ZeroGPU using `spaces.GPU`.

**Deployment is not automatic from GitHub Pages.** The Space must first be created from the `hf-space/` folder in a Hugging Face Gradio Space repository, and its Hardware setting must be set to ZeroGPU. Then paste its public URL into the Studio's AI Space field. This account-side step cannot be completed from GitHub alone.

### ZeroGPU limits
- Free personal accounts in good standing may host up to two ZeroGPU Spaces; eligibility and account requirements apply.
- ZeroGPU usage is quota-limited (current Hugging Face documentation lists 5 GPU minutes/day for a free account), shared and subject to queue availability.
- It is not unlimited, guaranteed uptime, or a production capacity commitment. If quota is exhausted or no GPU slot is available, generation must wait.
- No paid API or paid GPU fallback is configured. Do not add a paid fallback without explicit approval.

## Model limitations
A single photograph cannot reveal exact unseen geometry. TripoSR predicts plausible hidden shape; it cannot guarantee the exact back, side details, or geometry of the real object. It produces a complete estimated mesh, not a verified scan. Check the generated GLB from all sides before relying on it.

TripoSR upstream states approximately 6 GB VRAM for single-image inference on conventional hardware; ZeroGPU uses shared NVIDIA RTX Pro 6000 Blackwell allocation. See [TripoSR README](https://github.com/VAST-AI-Research/TripoSR) and [Hugging Face ZeroGPU documentation](https://huggingface.co/docs/hub/spaces-zerogpu).

## Browser editor
- Three.js viewport with orbit and zoom.
- Browser relief/depth mesh is a visual effect only, not AI reconstruction.
- Import GLB/GLTF, adjust material color/presets, camera views, add primitive components, export GLB.
- Responsive desktop and mobile layout.

## Validation status
The web Space source and browser API integration are committed for review. They have not yet been deployed to a Hugging Face Space or tested with a live ZeroGPU inference request. Do not describe the hosted generator as operational until the Space builds and a real GLB round-trip test succeeds.

## Rp0 policy
The browser-side Depth Anything V2 path has no paid API, paid GPU, paid fallback, or hosted inference quota. It runs inside the browser on the visitor's own hardware; performance varies by device. The optional TripoSR ZeroGPU path remains quota-limited and is not unlimited. No paid fallback is configured.

## License
This Studio's code is MIT. TripoSR code and model are upstream MIT-licensed. Review all dependencies and current upstream terms before commercial redistribution.
