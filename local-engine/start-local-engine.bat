@echo off
setlocal
cd /d "%~dp0"
if not exist "TripoSR\run.py" (
  echo [VANNDIK] Folder TripoSR belum tersedia.
  echo Jalankan: git clone https://github.com/VAST-AI-Research/TripoSR.git TripoSR
  pause
  exit /b 1
)
if not exist ".venv\Scripts\python.exe" (
  py -3.10 -m venv .venv
  if errorlevel 1 py -3 -m venv .venv
)
call ".venv\Scripts\activate.bat"
python -m pip install --upgrade pip
pip install -r requirements-server.txt
pip install -r "TripoSR\requirements.txt"
python -m uvicorn server:app --host 127.0.0.1 --port 7861
