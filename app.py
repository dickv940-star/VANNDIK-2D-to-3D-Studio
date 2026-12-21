import os
import subprocess
import sys
import tempfile
from pathlib import Path

import gradio as gr
import numpy as np
import rembg
import spaces
import torch
from PIL import Image

TRIPOSR_DIR = Path("/tmp/TripoSR")
if not (TRIPOSR_DIR / "run.py").is_file():
    subprocess.run(
        ["git", "clone", "--depth", "1", "https://github.com/VAST-AI-Research/TripoSR.git", str(TRIPOSR_DIR)],
        check=True, capture_output=True, text=True, timeout=180,
    )
sys.path.insert(0, str(TRIPOSR_DIR))

from tsr.system import TSR
from tsr.utils import remove_background, resize_foreground, to_gradio_3d_orientation

# ZeroGPU's CUDA emulation expects the model to be initialized at module scope.
model = TSR.from_pretrained(
    "stabilityai/TripoSR",
    config_name="config.yaml",
    weight_name="model.ckpt",
)
model.renderer.set_chunk_size(8192)
model.to("cuda")
rembg_session = rembg.new_session()

def prepare_image(path):
    image = remove_background(Image.open(path).convert("RGB"), rembg_session)
    image = resize_foreground(image, 0.85)
    image = np.asarray(image).astype(np.float32) / 255.0
    image = image[:, :, :3] * image[:, :, 3:4] + (1 - image[:, :, 3:4]) * 0.5
    return Image.fromarray((image * 255.0).astype(np.uint8))

@spaces.GPU(duration=60)
def generate(image_path):
    if not image_path:
        raise gr.Error("Unggah satu gambar terlebih dahulu.")
    source = Path(image_path)
    if not source.is_file() or source.stat().st_size > 15 * 1024 * 1024:
        raise gr.Error("File tidak valid atau melebihi 15 MB.")
    try:
        with Image.open(source) as im:
            width, height = im.size
            im.verify()
        if width < 64 or height < 64 or width * height > 20_000_000:
            raise gr.Error("Resolusi minimal 64×64 dan maksimal 20 megapiksel.")
    except gr.Error:
        raise
    except Exception as exc:
        raise gr.Error("File bukan gambar yang valid.") from exc

    image = prepare_image(str(source))
    with torch.no_grad():
        scene_codes = model([image], device="cuda")
        mesh = model.extract_mesh(scene_codes, True, resolution=256)[0]
    mesh = to_gradio_3d_orientation(mesh)
    output = tempfile.NamedTemporaryFile(suffix=".glb", prefix="vanndik-", delete=False)
    output.close()
    mesh.export(output.name)
    return output.name

with gr.Blocks(title="VANNDIK TripoSR Web 3D") as demo:
    gr.Markdown("# VANNDIK · AI 2D to 3D")
    gr.Markdown(
        "Unggah satu gambar untuk merekonstruksi mesh 3D. "
        "GPU ZeroGPU gratis memiliki kuota dan antrean; hasil satu foto memperkirakan sisi yang tidak terlihat."
    )
    image = gr.Image(type="filepath", label="Gambar sumber", sources=["upload"])
    submit = gr.Button("Generate 3D", variant="primary")
    output = gr.File(label="Unduh model 3D (GLB)")
    submit.click(generate, inputs=image, outputs=output, api_name="generate")

demo.queue(max_size=8, default_concurrency_limit=1).launch()
