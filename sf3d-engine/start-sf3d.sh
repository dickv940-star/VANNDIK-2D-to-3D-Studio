#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if ! command -v python3 >/dev/null 2>&1; then
  echo "Python 3 tidak ditemukan."; exit 1
fi
if [ ! -d "stable-fast-3d/.git" ]; then
  git clone https://github.com/Stability-AI/stable-fast-3d.git stable-fast-3d
fi
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip wheel "setuptools==69.5.1"
echo "Pastikan PyTorch versi CUDA yang sesuai sudah terpasang pada .venv."
echo "Model Stable Fast 3D memerlukan akses Hugging Face yang disetujui."
python -m pip install -r requirements.txt
python -m pip install -r stable-fast-3d/requirements.txt
python -m pip install -e stable-fast-3d
python -m uvicorn server:app --host 127.0.0.1 --port 7863
