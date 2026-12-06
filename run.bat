@echo off
REM Free Design Studio — one-command run (Windows)
cd /d %~dp0
if not exist .venv (
  python -m venv .venv
  .venv\Scripts\pip install -r requirements.txt
)
.venv\Scripts\python -m design_studio.main
