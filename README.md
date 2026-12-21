# VANNDIK 2D to 3D Studio

A browser-based image-to-depth-to-mesh workspace. The primary generation path runs in the visitor's browser; no backend, GPU server, API key, subscription, credits, or paid inference service is required.

## Browser AI engine

- Model: [Depth Anything V2 Small ONNX](https://huggingface.co/onnx-community/depth-anything-v2-small), Apache-2.0.
- Runtime: [Transformers.js](https://github.com/huggingface/transformers.js), loaded from a public CDN.
- Execution: WebGPU where supported; automatic WASM/CPU fallback.
- The model weights are fetched from the Hugging Face model repository on first use and cached by the browser where possible.
- The model estimates relative depth from one image. VANNDIK converts the depth map into a textured Three.js surface mesh and exports it as GLB.
- After the initial model download, inference does not require a remote GPU service. Device performance, memory, browser compatibility and connectivity determine speed and practical limits.

## Use

1. Open the GitHub Pages site in a modern browser.
2. Upload a PNG, JPG or WEBP image.
3. Select **Generate 3D dengan AI Browser**.
4. Wait for the model's first download and browser inference.
5. Rotate the mesh, adjust depth/detail, edit material or add primitive components.
6. Export the result as GLB.

## Important geometry limitation

This is AI depth estimation followed by a surface-mesh conversion. It is **not** full object reconstruction: one 2D image does not reveal the real hidden back/sides, and this method does not create a watertight, production-ready object automatically. It is best for relief, bas-relief, depth surfaces, and visual prototypes. Inspect the exported model before manufacturing or production use.

## Rp0 policy

- No paid APIs, GPU rental, hosted inference quotas, paid credits, or automatic paid fallback.
- The browser path has no per-generation service charge or server quota.
- The visitor's device performs inference. This means compute is not unlimited in the physical sense: CPU/GPU speed, RAM, thermal limits, browser restrictions and battery can limit usage.
- Internet access is needed to fetch the JavaScript runtime and model weights. The model download is from public open-source hosting; normal internet/data charges from the user's own connection may apply.
- If the model cannot be downloaded or the browser cannot run it, the app reports an error. It must not switch to a paid service.

## Development / deployment

This is a static website and can be hosted on GitHub Pages. No Python server, local AI node, Ollama, Hugging Face Space, or GPU worker is part of the browser-only path.

## Licenses

- Depth Anything V2 Small ONNX model: Apache-2.0 (see model card).
- Transformers.js: see upstream repository license.
- Three.js: MIT.
- Check upstream licenses and notices before redistribution or commercial packaging.
