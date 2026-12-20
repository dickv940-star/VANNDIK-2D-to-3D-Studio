# VANNDIK 2D to 3D Studio

A free browser-based image depth and 3D relief workspace.

## Current MVP
- Upload PNG, JPG, and WEBP images.
- Interactive Three.js viewport with orbit and zoom.
- Depth Effect mode: displaces a subdivided plane using image luminance.
- 3D Mesh mode: textured relief mesh.
- Adjustable depth, mesh resolution, and relief contrast.
- Export binary GLB.
- Responsive desktop and mobile interface.

## Run locally
Serve the repository root with any static HTTP server, for example:
```bash
python -m http.server 8000
```
Open http://localhost:8000. Three.js is loaded from jsDelivr, so an internet connection is required.

## GitHub Pages
Open **Settings → Pages → Deploy from a branch → main → / (root)**.

## Important limitation
This MVP generates a 3D relief/depth surface from one image. It does not infer hidden geometry, a true back side, or a complete watertight object. Genuine single-image-to-3D reconstruction requires a dedicated inference model and significant compute. No paid API is used.

## Privacy
Image processing happens in the browser. Images are not uploaded to a VANNDIK server by this application.

## License
MIT


## Optional local AI image-to-3D engine (Rp0)
The `local-engine/` folder contains an optional local adapter for TripoSR. It runs on the user's own computer, not on GitHub Pages or Cloudflare. See [local-engine/README.md](local-engine/README.md). A compatible NVIDIA GPU is recommended; CPU fallback can be extremely slow. No paid API or hosted inference is used.


## Universal 3D editor additions
- Import existing GLB/GLTF files into the viewport.
- Apply a global material color tint to the current model.
- Change material response between original, matte, glossy, and metallic.
- Switch camera to front, back, left, and right views.
- Add basic box, sphere, torus, and cylinder components to the scene.
- Export the edited scene as binary GLB.

The editor tools work with the browser-generated relief mesh, a locally generated TripoSR model when the optional engine is available, and imported GLB/GLTF models. Component placement is a basic starter workflow; it is not automatic semantic attachment or rigging. Global tinting does not independently identify skin, clothing, or product sub-parts. The single-image reconstruction limitation remains: unseen geometry is not guaranteed to be accurate.

## Local AI engine reality check
The TripoSR adapter is optional and runs on the user's own machine. It is not deployed as an always-on public inference service by GitHub Pages. A supported GPU is strongly recommended; CPU inference may be impractically slow. This project does not silently switch to a paid service.
