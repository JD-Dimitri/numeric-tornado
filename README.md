# Numeric Tornado — NT3D

**Interactive Atmospheric Vortex Simulation Laboratory** · DWWM NUMERIC TORNADO 3D PROJECT

Module de météorologie de [COCKPIT SCHOOL](https://github.com/JD-Dimitri/cockpit-school).

Plateforme pédagogique et scientifique pour étudier **numériquement** la formation,
l'évolution et la dissipation de vortex atmosphériques dans un environnement simulé.

> **Version actuelle : MVP 0.1** — domaine 2D, vortex analytiques, vorticité, visualisation.

## Essayer tout de suite (standalone)

| Fichier | Utilisation |
|---|---|
| [`standalone/nt3d-tornado-standalone.html`](standalone/nt3d-tornado-standalone.html) | Double-clic : laboratoire interactif dans le navigateur, hors ligne, sans installation |
| [`standalone/nt3d_standalone.py`](standalone/nt3d_standalone.py) | `pip install numpy matplotlib` puis `python nt3d_standalone.py` (ou `--self-test`) |

Les deux donnent les mêmes résultats que le moteur `simulation/` (Rankine, 128² : ω_z = 0,5333 s⁻¹, Γ = 37 699 m²/s).

---

## Project

NT3D est construit **progressivement**, phase par phase, chaque phase restant
exécutable et testée avant de passer à la suivante. Le projet sert aussi de support
d'apprentissage DWWM (Python, POO, tests, API REST, React / Next.js, Git, DevOps).

## Objectives

Question scientifique centrale :

> *Dans quelles conditions un vortex initial se renforce-t-il, reste-t-il stable ou se dissipe-t-il ?*

L'objectif est de **comprendre les mécanismes** (vorticité, convergence, flottabilité,
cisaillement…), pas seulement d'afficher une jolie tornade.

## Scientific scope

| Inclus (à terme) | Exclu |
|---|---|
| Mécanique des fluides simplifiée (Navier-Stokes simplifié, advection, diffusion) | Prévision météorologique opérationnelle |
| Vorticité, circulation, convergence, cisaillement | Modèle validé de prédiction de tornades |
| Flottabilité, convection, humidité, condensation simplifiées | Microphysique nuageuse complète |
| Expériences numériques reproductibles | Tout dispositif physique réel |

Voir [`docs/scientific-model.md`](docs/scientific-model.md) et [`docs/equations.md`](docs/equations.md).

## Architecture

```text
Moteur Python de référence (nt3d, NumPy)  ──portage TypeScript + tests de parité──►  COCKPIT SCHOOL
                                                                                     (React · TypeScript · Three.js · Symfony)
```

NT3D est le moteur scientifique de référence ; l'interface est celle de COCKPIT SCHOOL, où NT3D fournit les
laboratoires du chapitre **Météorologie** (atmosphère, pression et vent, convection, humidité, cisaillement,
orages et tourbillons). Le même moteur de fluides servira ensuite au chapitre **Physique du vol**
(circulation Γ et portance, L = ρ·V·Γ).

```text
numeric-tornado/
├── docs/                  documentation scientifique, architecture, leçons
├── simulation/            moteur Python (package nt3d) + tests
│   ├── src/main.py        point d'entrée MVP 0.1
│   ├── src/nt3d/          core · vortex · numerics · analysis · visualization
│   │                      (+ physics · atmosphere · experiments, réservés)
│   └── tests/             pytest
├── standalone/            versions en un seul fichier (HTML et Python)
├── api/                   réservé (l'API sera celle de COCKPIT SCHOOL)
├── frontend/              réservé (l'interface sera celle de COCKPIT SCHOOL)
├── data/                  presets et résultats de simulations
├── notebooks/             explorations Jupyter
└── scripts/               outils (setup, benchmarks)
```

Détails et justification de chaque choix : [`docs/architecture.md`](docs/architecture.md).

## Installation

Prérequis : **Python ≥ 3.10**, Git.

```bash
cd simulation
python -m venv .venv
# Linux / macOS
source .venv/bin/activate
# Windows (PowerShell)
# .venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
```

Ou, sous Linux / macOS / Git Bash : `./scripts/setup_env.sh`.

## Running the simulation

Depuis `simulation/` :

```bash
python run_simulation.py                 # vortex de Rankine, grille 128×128
python src/main.py --model gaussian      # vortex gaussien (Lamb-Oseen)
python src/main.py --model solid_body    # rotation solide
python src/main.py --nx 256 --vmax 60 --radius 100 --rotation -1
python src/main.py --help
```

Sorties (dans `simulation/outputs/` par défaut) :

| Fichier | Contenu |
|---|---|
| `velocity_field.png` | vecteurs vitesse sur fond de norme \|v\| |
| `vorticity_field.png` | carte de vorticité ω_z (rouge antihoraire, bleu horaire) |
| `streamlines.png` | lignes de courant |
| `radial_profiles.png` | v_θ(r) et ω_z(r) : numérique vs solution exacte |
| `summary.json` | paramètres + diagnostics (vitesse max, vorticité, erreur, circulation) |

Exemple de sortie console :

```text
Modèle               : Vortex de Rankine
Grille               : 128 x 128  (dx = 15.62 m)
Cellules / rayon     : 9.6
Vitesse max          : 39.93 m/s
Vorticité max/min    : +0.5333 / -0.0033 s⁻¹
Pic exact |ω_z|      : 0.5333 s⁻¹  (écart numérique 0.00 %)
Circulation (disque) : 37699 m²/s
```

## Running the API

Pas encore disponible (MVP 1.0). Voir [`api/README.md`](api/README.md).

## Running the frontend

Pas encore disponible (MVP 1.0). Voir [`frontend/README.md`](frontend/README.md).

## Tests

```bash
cd simulation
pytest            # 60 tests : grille, champ de vitesse, vortex, vorticité, garde-fous, bout-en-bout
```

## Roadmap

MVP 0.1 (2D + vortex + vorticité) → 0.2 (pression, température, convergence) → 0.3 (3D)
→ 0.4 (flottabilité) → 0.5 (cisaillement) → 0.6 (humidité) → 1.0 (Web, 3D interactive, expériences).
Détails : [`docs/roadmap.md`](docs/roadmap.md).

## Limitations

This is **not** a weather forecasting model and **not** a validated tornado prediction model.
Les champs du MVP 0.1 sont **analytiques et stationnaires** (aucune évolution temporelle).
Voir [`docs/limitations.md`](docs/limitations.md).

## Safety

NT3D est **exclusivement un simulateur informatique** à but pédagogique et scientifique.
Il ne contient et ne contiendra aucun plan, protocole ou dispositif destiné à produire ou
influencer un phénomène météorologique réel. Les presets (y compris « supercell-inspired »)
sont des **environnements de recherche numérique simplifiés**.

## Documentation

- [Présentation du projet](docs/project-overview.md)
- [Modèle scientifique](docs/scientific-model.md) · [Équations](docs/equations.md)
- [Architecture](docs/architecture.md) · [Workflow Git](docs/git-workflow.md)
- [Leçon MVP 0.1](docs/lessons/mvp-0.1.md) — ce que nous codons, pourquoi, comment
- [Glossaire](docs/glossary.md) · [Expériences](docs/experiments.md) · [Limites](docs/limitations.md)
- [Spécification d'origine](docs/specification.md)

## License

MIT — voir [`LICENSE`](LICENSE).
