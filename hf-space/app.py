import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import gradio as gr
import spaces
import torch

TRIPOSR_DIR = Path("/tmp/TripoSR")
MAX_UPLOAD_BYTES = 15 * 1024 * 1024
MAX_PIXELS = 20_000_000

def ensure_engine():
    if not (TRIPOSR_DIR / "run.py").is_file():
        subprocess.run(
            ["git", "clone", "--depth", "1", "https://github.com/VAST-AI-Research/TripoSR.git", str(TRIPOSR_DIR)],
            check=True, capture_output=True, text=True, timeout=180,
        )
    return TRIPOSR_DIR / "run.py"

@spaces.GPU(duration=300)
def generate(image_path):
    if not image_path:
        raise gr.Error("Unggah satu gambar terlebih dahulu.")
    source = Path(image_path)
    if not source.is_file() or source.stat().st_size > MAX_UPLOAD_BYTES:
        raise gr.Error("File tidak valid atau melebihi 15 MB.")
    try:
        from PIL import Image
        with Image.open(source) as im:
            w, h = im.size
            im.verify()
        if w < 64 or h < 64 or w * h > MAX_PIXELS:
            raise gr.Error("Resolusi harus minimal 64×64 dan maksimal 20 megapiksel.")
    except gr.Error:
        raise
    except Exception as exc:
        raise gr.Error("File bukan gambar yang valid.") from exc

    if not torch.cuda.is_available():
        raise gr.Error("GPU ZeroGPU belum dialokasikan. Coba lagi nanti.")
    run_script = ensure_engine()
    job_dir = Path(tempfile.mkdtemp(prefix="vanndik-trip-sr-"))
    out_dir = job_dir / "output"
    out_dir.mkdir()
    command = [
        "python", str(run_script), str(source),
        "--device", "cuda:0",
        "--output-dir", str(out_dir),
        "--model-save-format", "glb",
        "--mc-resolution", "256",
        "--chunk-size", "8192",
    ]
    try:
        proc = subprocess.run(
            command, cwd=TRIPOSR_DIR, capture_output=True, text=True,
            timeout=270, check=False,
            env={**os.environ, "PYTHONUNBUFFERED": "1"},
        )
        if proc.returncode != 0:
            detail = (proc.stderr or proc.stdout or "TripoSR gagal memproses gambar.")[-2500:]
            raise gr.Error(detail)
        model = out_dir / "0" / "mesh.glb"
        if not model.is_file() or model.stat().st_size < 20:
            raise gr.Error("Proses selesai tetapi file GLB tidak ditemukan.")
        return str(model)
    except subprocess.TimeoutExpired as exc:
        raise gr.Error("Proses melebihi batas waktu GPU. Coba gambar yang lebih sederhana.") from exc
    finally:
        # Keep successful output for Gradio's file serving; remove it after session cleanup.
        pass

with gr.Blocks(title="VANNDIK TripoSR Web 3D") as demo:
    gr.Markdown("# VANNDIK · AI 2D to 3D")
    gr.Markdown("Unggah satu gambar untuk merekonstruksi mesh 3D. GPU gratis memiliki kuota dan antrean; hasil dari satu foto memperkirakan sisi yang tidak terlihat.")
    image = gr.Image(type="filepath", label="Gambar sumber", sources=["upload"])
    submit = gr.Button("Generate 3D", variant="primary")
    output = gr.File(label="Unduh model 3D (GLB)")
    submit.click(generate, inputs=image, outputs=output, api_name="generate")

demo.queue(max_size=8, default_concurrency_limit=1).launch()
