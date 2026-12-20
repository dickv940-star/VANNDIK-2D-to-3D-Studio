from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response

APP_DIR = Path(__file__).resolve().parent
TRIPOSR_DIR = Path(os.environ.get("TRIPOSR_DIR", APP_DIR / "TripoSR")).resolve()
MAX_UPLOAD = 15 * 1024 * 1024
JOB_TIMEOUT = 30 * 60
ALLOWED_ORIGINS = [
    "https://dickv940-star.github.io",
    "http://localhost:8000",
    "http://127.0.0.1:8000",
]

app = FastAPI(title="VANNDIK Local 3D Engine", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
job_lock = threading.Lock()


@app.get("/health")
def health():
    run_script = TRIPOSR_DIR / "run.py"
    return {
        "status": "ready" if run_script.is_file() else "setup_required",
        "engine": "TripoSR",
        "engine_path_configured": run_script.is_file(),
        "message": "Local engine ready" if run_script.is_file() else "Clone TripoSR into local-engine/TripoSR and install its requirements.",
    }


@app.post("/api/generate")
async def generate_3d(file: UploadFile = File(...)):
    suffix = Path(file.filename or "image.png").suffix.lower()
    if suffix not in {".png", ".jpg", ".jpeg", ".webp"}:
        raise HTTPException(status_code=415, detail="Gunakan PNG, JPG, atau WEBP.")

    payload = await file.read(MAX_UPLOAD + 1)
    if not payload or len(payload) > MAX_UPLOAD:
        raise HTTPException(status_code=413, detail="Ukuran gambar maksimal 15 MB.")
    if not (TRIPOSR_DIR / "run.py").is_file():
        raise HTTPException(status_code=503, detail="Mesin TripoSR belum dipasang. Ikuti local-engine/README.md.")

    if not job_lock.acquire(blocking=False):
        raise HTTPException(status_code=429, detail="Mesin lokal sedang memproses tugas lain.")

    try:
        with tempfile.TemporaryDirectory(prefix="vanndik3d_") as temp:
            root = Path(temp)
            input_path = root / f"input{suffix}"
            output_dir = root / "output"
            output_dir.mkdir()
            input_path.write_bytes(payload)

            command = [
                sys.executable,
                str(TRIPOSR_DIR / "run.py"),
                str(input_path),
                "--output-dir", str(output_dir),
                "--model-save-format", "glb",
                "--chunk-size", "2048",
                "--mc-resolution", "192",
            ]
            try:
                result = subprocess.run(
                    command,
                    cwd=TRIPOSR_DIR,
                    capture_output=True,
                    text=True,
                    timeout=JOB_TIMEOUT,
                    check=False,
                )
            except subprocess.TimeoutExpired:
                raise HTTPException(status_code=504, detail="Proses melewati batas 30 menit.")
            if result.returncode != 0:
                detail = (result.stderr or result.stdout or "TripoSR gagal dijalankan.")[-1800:]
                raise HTTPException(status_code=500, detail=detail)

            model_path = output_dir / "0" / "mesh.glb"
            if not model_path.is_file():
                raise HTTPException(status_code=500, detail="Model GLB tidak ditemukan pada hasil TripoSR.")
            model_bytes = model_path.read_bytes()
            return Response(
                content=model_bytes,
                media_type="model/gltf-binary",
                headers={"Content-Disposition": "attachment; filename=vanndik-ai-model.glb"},
            )
    finally:
        job_lock.release()
