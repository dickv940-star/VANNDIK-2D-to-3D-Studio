# Local AI engine validation checklist

The adapter has not yet been verified by an end-to-end inference run on the target computer. Complete this checklist before claiming production readiness.

- [ ] Python 3.10 x64 is installed and the virtual environment is created.
- [ ] TripoSR source and all requirements install without errors.
- [ ] `GET http://127.0.0.1:7861/health` returns `status: ready` and `dependencies_ready: true`.
- [ ] Confirm whether CUDA is available; otherwise note that generation will run on CPU.
- [ ] Upload a small JPG and confirm the API returns `model/gltf-binary`.
- [ ] Open the returned GLB in the Studio viewport and rotate/zoom.
- [ ] Apply a material color and export the edited scene as GLB.
- [ ] Confirm temporary input/output files are removed after each request.
- [ ] Start a second request while one is running; it should receive HTTP 429.
- [ ] Test a file larger than 15 MB and an image larger than 20 megapixels; both should be rejected.
- [ ] Confirm the service listens only on 127.0.0.1.

A successful GitHub Pages build proves only that the static site deployed. It does not prove local AI inference, GPU compatibility, model download, or GLB loading.
