@echo off
setlocal

cd /d "%~dp0"

if not exist ".venv\" (
  echo Creating virtual environment...
  python -m venv .venv
)

call ".venv\Scripts\activate.bat"

echo Installing requirements...
pip install -r requirements.txt

echo Starting SMS Generator on http://127.0.0.1:8080
uvicorn app.main:app --host 127.0.0.1 --port 8080

