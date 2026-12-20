@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  echo Python Launcher tidak ditemukan. Install Python 3.10 x64 terlebih dahulu.
  pause
  exit /b 1
)
py -3.10 --version >nul 2>nul
if errorlevel 1 (
  echo Python 3.10 belum terpasang. TripoSR belum teruji pada Python 3.14.
  echo Install Python 3.10 x64 dari python.org, lalu jalankan file ini lagi.
  pause
  exit /b 1
)
if not exist "TripoSR\run.py" (
  echo Mengunduh kode model TripoSR open-source...
  git clone https://github.com/VAST-AI-Research/TripoSR.git TripoSR
  if errorlevel 1 (
    pause
    exit /b 1
  )
)
if not exist ".venv\Scripts\python.exe" py -3.10 -m venv .venv
call ".venv\Scripts\activate.bat"
python -m pip install --upgrade pip
pip install -r requirements-server.txt
pip install -r "TripoSR\requirements.txt"
python -m uvicorn server:app --host 127.0.0.1 --port 7861
