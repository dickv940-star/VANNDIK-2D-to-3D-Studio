from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import threading
from pathlib import Path
from io import BytesIO

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from PIL import Image, UnidentifiedImageError

APP_DIR = Path(__file__).resolve().parent
SF3D_DIR = Path(os.environ.get("SF3D_DIR", APP_DIR / "stable-fast-3d")).resolve()
MODEL_ID = os.environ.get("SF3D_MODEL", "stabilityai/stable-fast-3d")
MAX_UPLOAD = 15 * 1024 * 1024
MAX_PIXELS = 20_000_000
JOB_TIMEOUT = 30 * 60
ALLOWED_ORIGINS = [
    "https://dickv940-star.github.io",
    "https://vanndik.pages.dev",
    "http://localhost:8000",
    "http://127.0.0.1:8000",
]
app = FastAPI(title="VANNDIK Standalone Stable Fast 3D Engine", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
job_lock = threading.Lock()


def runtime_status() -> dict:
    try:
        import torch
        cuda = torch.cuda.is_available()
        device = torch.cuda.get_device_name(0) if cuda else "CPU (sangat lambat untuk model 3D)"
        return {"torch": True, "cuda": cuda, "device": device}
    except Exception as exc:
        return {"torch": False, "cuda": False, "device": f"PyTorch belum siap: {exc}"}


@app.get("/health")
def health():
    script = SF3D_DIR / "run.py"
    runtime = runtime_status()
    ready = script.is_file() and runtime["torch"]
    return {
        "status": "ready" if ready else "setup_required",
        "engine": "Stable Fast 3D",
        "engine_path_configured": script.is_file(),
        "cuda_available": runtime["cuda"],
        "device": runtime["device"],
        "model": MODEL_ID,
        "message": (
            "Stable Fast 3D siap menerima satu gambar."
            if ready and runtime["cuda"]
            else "Engine tersedia tetapi CUDA tidak terdeteksi. CPU tidak direkomendasikan untuk pemrosesan praktis."
            if ready
            else "Kode Stable Fast 3D atau PyTorch belum terpasang."
        ),
    }


@app.post("/api/generate")
async def generate_3d(file: UploadFile = File(...)):
    suffix = Path(file.filename or "image.png").suffix.lower()
    if suffix not in {".png", ".jpg", ".jpeg", ".webp"}:
        raise HTTPException(status_code=415, detail="Gunakan PNG, JPG, atau WEBP.")
    payload = await file.read(MAX_UPLOAD + 1)
    if not payload or len(payload) > MAX_UPLOAD:
        raise HTTPException(status_code=413, detail="Ukuran gambar maksimal 15 MB.")
    try:
        with Image.open(BytesIO(payload)) as image:
            width, height = image.size
            image.verify()
        if width < 64 or height < 64 or width * height > MAX_PIXELS:
            raise HTTPException(status_code=413, detail="Gambar minimal 64×64 dan maksimal 20 megapiksel.")
    except HTTPException:
        raise
    except (UnidentifiedImageError, OSError, ValueError):
        raise HTTPException(status_code=415, detail="File bukan gambar valid atau formatnya rusak.")

    runtime = runtime_status()
    if not runtime["torch"]:
        raise HTTPException(status_code=503, detail=runtime["device"])
    script = SF3D_DIR / "run.py"
    if not script.is_file():
        raise HTTPException(status_code=503, detail="Stable Fast 3D belum dipasang. Ikuti sf3d-engine/README.md.")
    if not runtime["cuda"]:
        raise HTTPException(status_code=503, detail="CUDA/NVIDIA GPU tidak tersedia. Tidak ada fallback ke VANNDIK Local AI Node atau layanan cloud.")

    if not job_lock.acquire(blocking=False):
        raise HTTPException(status_code=429, detail="Stable Fast 3D sedang memproses tugas lain.")
    try:
        with tempfile.TemporaryDirectory(prefix="vanndik_sf3d_") as temp:
            root = Path(temp)
            input_path = root / f"input{suffix}"
            output_dir = root / "output"
            output_dir.mkdir()
            input_path.write_bytes(payload)
            command = [
                sys.executable, str(script), str(input_path),
                "--output-dir", str(output_dir),
                "--pretrained-model", MODEL_ID,
                "--texture-resolution", "1024",
                "--remesh_option", "none",
            ]
            try:
                result = subprocess.run(
                    command, cwd=SF3D_DIR, capture_output=True, text=True,
                    timeout=JOB_TIMEOUT, check=False,
                    env={**os.environ, "PYTHONUNBUFFERED": "1"},
                )
            except subprocess.TimeoutExpired:
                raise HTTPException(status_code=504, detail="Stable Fast 3D melewati batas 30 menit.")
            if result.returncode != 0:
                detail = (result.stderr or result.stdout or "Stable Fast 3D gagal.")[-3000:]
                raise HTTPException(status_code=500, detail=detail)
            model_path = output_dir / "0" / "mesh.glb"
            if not model_path.is_file() or model_path.stat().st_size < 20:
                raise HTTPException(status_code=500, detail="Proses selesai tetapi mesh.glb tidak ditemukan atau kosong.")
            return Response(
                content=model_path.read_bytes(),
                media_type="model/gltf-binary",
                headers={
                    "Content-Disposition": "attachment; filename=vanndik-sf3d-model.glb",
                    "Cache-Control": "no-store",
                    "X-Content-Type-Options": "nosniff",
                    "X-VANNDIK-ENGINE": "Stable-Fast-3D",
                },
            )
    finally:
        job_lock.release()
