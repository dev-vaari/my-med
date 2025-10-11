#!/bin/bash
# Skrypt do uruchamiania aplikacji webowej Flask
cd "$(dirname "$0")/backend" || exit 1
if [ -x "../.venv/bin/python" ]; then
    ../.venv/bin/python app_working.py
else
    python3 app_working.py
fi
