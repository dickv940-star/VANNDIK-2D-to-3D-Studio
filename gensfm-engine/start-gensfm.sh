#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if ! command -v mamba >/dev/null 2>&1; then
  echo "Mamba tidak ditemukan. Install Miniforge/Mamba terlebih dahulu."
  exit 1
fi
if [ ! -x "GenSfm/.venv/bin/python" ] && [ ! -f "GenSfm/example_multi_image.py" ]; then
  echo "Clone GenSfM terlebih dahulu sesuai README.md."
  exit 1
fi
if [ ! -f "GenSfm/example_multi_image.py" ]; then
  echo "GENSFM_DIR harus menunjuk ke folder GenSfm yang berisi example_multi_image.py."
  exit 1
fi
eval "$(mamba shell hook --shell bash)"
mamba activate gensfm
export GENSFM_DIR="$(cd GenSfm && pwd)"
export ATTN_BACKEND=sdpa
export ATTN_BACKEND_WITH_ATTN_BIAS=sdpa
export SPCONV_ALGO=native
python -m pip install --upgrade fastapi uvicorn python-multipart pillow
python -m uvicorn server:app --host 127.0.0.1 --port 7862
