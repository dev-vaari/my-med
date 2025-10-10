#!/bin/bash
# Skrypt do uruchamiania testów parsera
cd "$(dirname "$0")" || exit 1
python3 -m unittest discover -s tests