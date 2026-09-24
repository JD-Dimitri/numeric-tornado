#!/usr/bin/env bash
# Crée l'environnement Python du moteur de simulation (Linux / macOS / Git Bash).
set -euo pipefail
cd "$(dirname "$0")/../simulation"
python3 -m venv .venv
source .venv/bin/activate 2>/dev/null || source .venv/Scripts/activate
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
echo "Environnement prêt. Activez-le avec : source simulation/.venv/bin/activate"
