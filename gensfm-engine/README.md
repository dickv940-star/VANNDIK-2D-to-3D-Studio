# VANNDIK GenSfM Multi-view Engine

This optional self-hosted worker adds genuine multi-view reconstruction. It uses the MIT-licensed GenSfM code and its pretrained model bundle. It is separate from VANNDIK Local AI Node and has no paid API or cloud inference fallback.

## What it does

- Accepts 2–4 photographs of the same object; four views around the object are recommended.
- Estimates camera poses and reconstructs a shared textured 3D object.
- Returns a textured GLB for the VANNDIK browser editor.
- Supports foreground removal for RGB images through the upstream pipeline.
- Keeps uploads and temporary outputs on the computer running this worker.

## Hardware and platform requirements

- Linux, NVIDIA GPU, CUDA toolkit and `nvcc` are required by upstream GenSfM.
- Upstream default environment: Python 3.12, PyTorch 2.9.1, CUDA 12.8.
- First inference downloads approximately 5.8 GB of pretrained weights plus the DINOv2 image encoder.
- GitHub Pages is only the static frontend; it does not provide GPU inference.
- A CPU-only Intel UHD laptop cannot run this engine. Do not use TripoSR or browser relief as a pretend substitute for multi-view reconstruction.

## Install (Linux + NVIDIA)

Install Miniforge/Mamba, Git, and a CUDA toolkit compatible with the NVIDIA driver. From this repository's `gensfm-engine` folder, run:

```bash
git clone --recurse-submodules https://github.com/dotb1ue/GenSfm.git
cd GenSfm
. ./setup.sh --new-env --basic --spconv --mipgaussian --nvdiffrast
mamba activate gensfm
cd ..
bash start-gensfm.sh
```

The worker listens only on `127.0.0.1:7862`. Keep its terminal open. In the browser, check the GenSfM connection, upload 2–4 views, then generate. The first run downloads model weights; allow disk space and network access.

## Input guidance

- Every file must show the same single object from a different angle.
- Use front, side, rear and/or 3/4 views with the whole object visible.
- Keep scale and object identity consistent; avoid different poses or changing parts.
- For people/characters, use a stable neutral pose and consistent clothing/hair between views.
- The browser can accept either 2–4 individual view files or one four-panel turnaround sheet arranged as four equal-width vertical columns. For other sheet layouts, crop each view into its own image first.
- Inspect foreground masks when the background is cluttered; background removal can erase thin parts.

## API

- `GET /health`: reports model path and CUDA availability.
- `POST /api/generate-multiview`: multipart field `files`, 2–4 image files.
- Upload limits: 15 MB per image, 50 MB total, 20 MP per image.
- One job at a time; additional requests receive HTTP 429.
- 45-minute inference timeout.
- Binds to loopback only; CORS is limited to VANNDIK Pages and localhost development.

## Quality and verification

GenSfM is a multi-view reconstruction engine, not a guarantee of exact reproduction. Its own reprojection images should be inspected against the source views. Hair strands, fingers, thin accessories, facial likeness and deformable poses can still be reconstructed imperfectly. The target turnaround image remains the acceptance reference; production readiness requires testing on a supported NVIDIA system and reviewing all four rendered sides.

## Upstream references

- Code: https://github.com/dotb1ue/GenSfm
- Model: https://huggingface.co/dotblue/GenSfm
- Upstream code license: MIT. Review third-party notices and model/dataset terms before redistribution.
