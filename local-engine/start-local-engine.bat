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
  echo Python 3.10 x64 belum terpasang.
  echo TripoSR belum dijamin kompatibel dengan Python 3.14.
  echo Install Python 3.10 x64 dari python.org lalu jalankan ulang.
  pause
  exit /b 1
)
where git >nul 2>nul
if errorlevel 1 (
  echo Git tidak ditemukan. Install Git for Windows lalu jalankan ulang.
  pause
  exit /b 1
)
if not exist "TripoSR\run.py" (
  echo Mengunduh kode TripoSR open-source...
  git clone https://github.com/VAST-AI-Research/TripoSR.git TripoSR
  if errorlevel 1 (
    echo Gagal mengunduh TripoSR.
    pause
    exit /b 1
  )
)
if not exist ".venv\Scripts\python.exe" py -3.10 -m venv .venv
if errorlevel 1 (
  echo Gagal membuat virtual environment.
  pause
  exit /b 1
)
call ".venv\Scripts\activate.bat"
python -m pip install --upgrade pip
if errorlevel 1 goto install_failed
pip install -r requirements-server.txt
if errorlevel 1 goto install_failed
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
if errorlevel 1 goto install_failed
pip install -r "TripoSR\requirements.txt"
if errorlevel 1 goto install_failed
python -m uvicorn server:app --host 127.0.0.1 --port 7861
goto end

:install_failed
echo Instalasi gagal. Baca pesan error di atas, periksa koneksi internet dan ruang disk.
pause
exit /b 1

:end
