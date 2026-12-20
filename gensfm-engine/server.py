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
from PIL import Image, UnidentifiedImageError

APP_DIR = Path(__file__).resolve().parent
GENSFM_DIR = Path(os.environ.get("GENSFM_DIR", APP_DIR / "GenSfm")).resolve()
MODEL_ID = os.environ.get("GENSFM_MODEL", "dotblue/GenSfm")
MAX_UPLOAD_EACH = 15 * 1024 * 1024
MAX_TOTAL_UPLOAD = 50 * 1024 * 1024
MAX_PIXELS = 20_000_000
JOB_TIMEOUT = 45 * 60
ALLOWED_ORIGINS = [
    "https://dickv940-star.github.io",
    "https://vanndik.pages.dev",
    "http://localhost:8000",
    "http://127.0.0.1:8000",
]
app = FastAPI(title="VANNDIK GenSfM Multi-view Engine", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
job_lock = threading.Lock()


def gpu_status() -> tuple[bool, str]:
    try:
        import torch
        if not torch.cuda.is_available():
            return False, "CUDA/NVIDIA GPU tidak tersedia. GenSfM memerlukan GPU NVIDIA."
        return True, str(torch.cuda.get_device_name(0))
    except Exception as exc:
        return False, f"PyTorch/CUDA belum siap: {exc}"


@app.get("/health")
def health():
    script = GENSFM_DIR / "example_multi_image.py"
    gpu_ok, device = gpu_status()
    ready = script.is_file() and gpu_ok
    return {
        "status": "ready" if ready else "setup_required",
        "engine": "GenSfM",
        "engine_path_configured": script.is_file(),
        "cuda_available": gpu_ok,
        "device": device,
        "model": MODEL_ID,
        "message": "GenSfM siap menerima 2–4 view." if ready else (
            "Kode GenSfM belum ditemukan. Ikuti gensfm-engine/README.md."
            if not script.is_file() else device
        ),
    }


@app.post("/api/generate-multiview")
async def generate_multiview(files: list[UploadFile] = File(...)):
    if not 2 <= len(files) <= 4:
        raise HTTPException(status_code=400, detail="Unggah 2 sampai 4 gambar dari objek yang sama.")
    if not job_lock.acquire(blocking=False):
        raise HTTPException(status_code=429, detail="Mesin GenSfM sedang memproses tugas lain. Tunggu hingga selesai.")

    try:
        gpu_ok, device = gpu_status()
        if not gpu_ok:
            raise HTTPException(status_code=503, detail=device)
        script = GENSFM_DIR / "example_multi_image.py"
        if not script.is_file():
            raise HTTPException(status_code=503, detail="Kode GenSfM belum dipasang. Ikuti gensfm-engine/README.md.")

        total = 0
        payloads: list[tuple[str, bytes]] = []
        for index, upload in enumerate(files):
            suffix = Path(upload.filename or "").suffix.lower()
            if suffix not in {".png", ".jpg", ".jpeg", ".webp"}:
                raise HTTPException(status_code=415, detail="Semua view harus PNG, JPG, atau WEBP.")
            data = await upload.read(MAX_UPLOAD_EACH + 1)
            if not data or len(data) > MAX_UPLOAD_EACH:
                raise HTTPException(status_code=413, detail="Setiap gambar maksimal 15 MB.")
            total += len(data)
            if total > MAX_TOTAL_UPLOAD:
                raise HTTPException(status_code=413, detail="Total unggahan maksimal 50 MB.")
            try:
                with Image.open(__import__("io").BytesIO(data)) as im:
                    width, height = im.size
                    im.verify()
                if width < 64 or height < 64 or width * height > MAX_PIXELS:
                    raise HTTPException(status_code=413, detail="Dimensi setiap view minimal 64×64 dan maksimal 20 megapiksel.")
            except HTTPException:
                raise
            except (UnidentifiedImageError, OSError, ValueError):
                raise HTTPException(status_code=415, detail="Salah satu file bukan gambar valid.")
            payloads.append((f"{index:02d}{suffix}", data))

        with tempfile.TemporaryDirectory(prefix="vanndik_gensfm_") as temp:
            root = Path(temp)
            input_dir = root / "views"
            output_dir = root / "output"
            input_dir.mkdir()
            for name, data in payloads:
                (input_dir / name).write_bytes(data)

            command = [
                sys.executable, str(script),
                "--input-dir", str(input_dir),
                "--pretrained", MODEL_ID,
                "--output-dir", str(output_dir),
                "--remove-background",
            ]
            try:
                result = subprocess.run(
                    command, cwd=GENSFM_DIR, capture_output=True,
                    text=True, timeout=JOB_TIMEOUT, check=False,
                    env={**os.environ, "ATTN_BACKEND": "sdpa",
                         "ATTN_BACKEND_WITH_ATTN_BIAS": "sdpa",
                         "SPCONV_ALGO": "native"},
                )
            except subprocess.TimeoutExpired:
                raise HTTPException(status_code=504, detail="Rekonstruksi GenSfM melewati batas 45 menit.")
            if result.returncode != 0:
                detail = (result.stderr or result.stdout or "GenSfM gagal dijalankan.")[-3000:]
                raise HTTPException(status_code=500, detail=detail)

            model_path = output_dir / "mesh.glb"
            if not model_path.is_file() or model_path.stat().st_size < 20:
                raise HTTPException(status_code=500, detail="GenSfM selesai tetapi mesh.glb tidak ditemukan atau kosong.")
            return Response(
                content=model_path.read_bytes(),
                media_type="model/gltf-binary",
                headers={
                    "Content-Disposition": "attachment; filename=vanndik-gensfm-model.glb",
                    "Cache-Control": "no-store",
                    "X-Content-Type-Options": "nosniff",
                    "X-VANNDIK-ENGINE": "GenSfM",
                    "X-VANNDIK-VIEWS": str(len(payloads)),
                },
            )
    finally:
        job_lock.release()
