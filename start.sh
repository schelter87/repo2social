#!/usr/bin/env bash
# Linux / macOS: einmal ausführbar machen mit  chmod +x start.sh
cd "$(dirname "$0")"
if [ ! -d .venv ]; then
  echo "Erster Start: richte alles ein (dauert 1–2 Minuten) …"
  python3 -m venv .venv
  .venv/bin/pip install -q -r requirements.txt
  .venv/bin/python -m playwright install chromium
fi
.venv/bin/python app.py
