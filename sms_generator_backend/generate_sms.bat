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

echo Generating SMS (server must be running on 127.0.0.1:8080)...
python demo_generate.py

