# Local AI engine validation checklist

The adapter is experimental. Before relying on it, validate on the actual target PC:

- [ ] Python 3.10 x64 environment created.
- [ ] TripoSR dependencies install without errors.
- [ ] NVIDIA CUDA is detected by the installed PyTorch build (if using GPU).
- [ ] `GET http://127.0.0.1:7861/health` reports `ready`.
- [ ] Upload a small JPG and confirm the API returns a valid GLB.
- [ ] Open the generated GLB in the Studio viewport and rotate/zoom.
- [ ] Export the loaded model again from the Studio.
- [ ] Confirm temporary files are removed after each request.
- [ ] Test a second request while the first is running; it should receive HTTP 429.
- [ ] Test a file larger than 15 MB; it should be rejected.
- [ ] Confirm the service listens only on 127.0.0.1.

No real AI inference test has been completed by the repository automation. A successful static-site deployment does not prove that local GPU inference works.
