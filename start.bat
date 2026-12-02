@echo off
REM Windows: Doppelklick
cd /d "%~dp0"
if not exist .venv (
  echo Erster Start: richte alles ein ^(dauert 1-2 Minuten^) ...
  py -3 -m venv .venv
  .venv\Scripts\pip install -q -r requirements.txt
  .venv\Scripts\python -m playwright install chromium
)
.venv\Scripts\python app.py
pause
