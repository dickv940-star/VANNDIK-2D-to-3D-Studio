from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
import tempfile
import threading
from io import BytesIO
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from PIL import Image, UnidentifiedImageError

APP_DIR = Path(__file__).resolve().parent
TRIPOSR_DIR = Path(os.environ.get("TRIPOSR_DIR", APP_DIR / "TripoSR")).resolve()
MAX_UPLOAD = 15 * 1024 * 1024
MAX_PIXELS = 20_000_000
JOB_TIMEOUT = 30 * 60
REQUIRED_MODULES = ("torch", "rembg", "xatlas", "PIL", "transformers", "huggingface_hub")
ALLOWED_ORIGINS = [
    "https://dickv940-star.github.io",
    "https://vanndik.pages.dev",
    "http://localhost:8000",
    "http://127.0.0.1:8000",
]
app = FastAPI(title="VANNDIK Local 3D Engine", version="0.2.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
job_lock = threading.Lock()


def missing_dependencies() -> list[str]:
    missing = []
    for module in REQUIRED_MODULES:
        try:
            if importlib.util.find_spec(module) is None:
                missing.append(module)
        except (ImportError, ValueError):
            missing.append(module)
    return missing


@app.get("/health")
def health():
    run_script = TRIPOSR_DIR / "run.py"
    missing = missing_dependencies()
    model_path_ready = run_script.is_file()
    ready = model_path_ready and not missing
    device = "CUDA otomatis jika tersedia; selain itu CPU"
    return {
        "status": "ready" if ready else "setup_required",
        "dependencies_ready": not missing,
        "missing_dependencies": missing,
        "engine": "TripoSR",
        "engine_path_configured": model_path_ready,
        "device": device,
        "message": (
            "TripoSR lokal siap menerima gambar."
            if ready
            else (
                "Kode TripoSR belum ditemukan. Jalankan setup dari local-engine/README.md."
                if not model_path_ready
                else "Dependensi belum lengkap: " + ", ".join(missing)
            )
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
        if width < 16 or height < 16 or width * height > MAX_PIXELS:
            raise HTTPException(
                status_code=413,
                detail="Dimensi gambar harus minimal 16×16 dan maksimal 20 megapiksel.",
            )
    except HTTPException:
        raise
    except (UnidentifiedImageError, OSError, ValueError):
        raise HTTPException(status_code=415, detail="File bukan gambar valid atau formatnya rusak.")

    run_script = TRIPOSR_DIR / "run.py"
    if not run_script.is_file():
        raise HTTPException(status_code=503, detail="Kode TripoSR belum dipasang. Ikuti local-engine/README.md.")
    missing = missing_dependencies()
    if missing:
        raise HTTPException(
            status_code=503,
            detail="Dependensi TripoSR belum lengkap: " + ", ".join(missing) + ". Jalankan ulang start-local-engine.bat.",
        )

    if not job_lock.acquire(blocking=False):
        raise HTTPException(status_code=429, detail="Mesin lokal sedang memproses tugas lain. Tunggu hingga selesai.")

    try:
        with tempfile.TemporaryDirectory(prefix="vanndik3d_") as temp:
            root = Path(temp)
            input_path = root / f"input{suffix}"
            output_dir = root / "output"
            output_dir.mkdir()
            input_path.write_bytes(payload)
            command = [
                sys.executable,
                str(run_script),
                str(input_path),
                "--output-dir", str(output_dir),
                "--model-save-format", "glb",
                "--chunk-size", "1024",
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
                raise HTTPException(status_code=504, detail="Proses TripoSR melewati batas 30 menit.")
            if result.returncode != 0:
                detail = (result.stderr or result.stdout or "TripoSR gagal dijalankan.")[-1800:]
                raise HTTPException(status_code=500, detail=detail)

            model_path = output_dir / "0" / "mesh.glb"
            if not model_path.is_file() or model_path.stat().st_size < 20:
                raise HTTPException(status_code=500, detail="TripoSR selesai tetapi file GLB tidak ditemukan atau kosong.")
            return Response(
                content=model_path.read_bytes(),
                media_type="model/gltf-binary",
                headers={
                    "Content-Disposition": "attachment; filename=vanndik-ai-model.glb",
                    "Cache-Control": "no-store",
                    "X-Content-Type-Options": "nosniff",
                },
            )
    finally:
        job_lock.release()
