#!/usr/bin/env bash
# Crée le repository GitHub JD-Dimitri/numeric-tornado et y pousse tout l'historique.
# Prérequis : GitHub CLI (https://cli.github.com) connecté avec `gh auth login`.
# À lancer depuis la racine du projet : ./scripts/create_github_repo.sh
set -euo pipefail

REPO="JD-Dimitri/numeric-tornado"
DESC="NT3D — Module météorologie de COCKPIT SCHOOL. Laboratoire pédagogique de simulation de vortex atmosphériques (Python, NumPy, Matplotlib) : grille 2D, vortex de Rankine et gaussien, vorticité, circulation."

gh repo create "$REPO" --public --description "$DESC" --homepage "https://jd-dimitri.github.io/numeric-tornado/standalone/nt3d-tornado-standalone.html" --source . --remote origin
git push -u origin main
git push origin develop
git push origin --tags

gh repo edit "$REPO" \
  --add-topic cockpit-school --add-topic numeric-tornado --add-topic python --add-topic numpy \
  --add-topic matplotlib --add-topic scientific-computing --add-topic fluid-dynamics \
  --add-topic computational-fluid-dynamics --add-topic vorticity --add-topic meteorology \
  --add-topic aviation-training --add-topic simulation --add-topic education --add-topic dwwm

echo "Repository prêt : https://github.com/$REPO"
