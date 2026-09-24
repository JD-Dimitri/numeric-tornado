# Architecture

## 1. Vue d'ensemble

```text
┌────────────────────────┐   HTTP/JSON   ┌──────────────┐   import   ┌──────────────────────────┐
│ Next.js + React + R3F  │ ────────────▶ │  FastAPI     │ ─────────▶ │  nt3d (moteur Python)     │
│ (MVP 1.0)              │ ◀──────────── │  (MVP 1.0)   │ ◀───────── │  NumPy / SciPy / Numba    │
└────────────────────────┘               └──────────────┘            └──────────────────────────┘
                                                │                                │
                                                ▼                                ▼
                                         PostgreSQL (plus tard)        data/ (JSON, NPZ)
```

**Règle d'or : le moteur `nt3d` ne connaît ni l'API ni le Web.** Il s'utilise en ligne de
commande, dans un test, dans un notebook ou derrière FastAPI, sans modification.

## 2. Choix technologiques

| Besoin | Choix | Pourquoi |
|---|---|---|
| Calcul | **Python + NumPy** | standard scientifique, opérations vectorisées (pas de boucles Python lentes), lisible |
| Algorithmes avancés | **SciPy** (dès 0.2) | solveurs de Poisson / systèmes linéaires pour la pression |
| Accélération | **Numba** (si mesuré nécessaire) | compile les boucles Python en code machine, sans changer de langage |
| GPU | CuPy / JAX (plus tard, peut-être) | API proche de NumPy ; pertinent seulement au-delà de 128³ |
| Figures 2D | **Matplotlib** | référence scientifique, PNG reproductibles, fonctionne sans écran (tests, CI) |
| Figures interactives | Plotly (0.2+) | zoom / survol dans le navigateur ou un notebook |
| 3D scientifique | **PyVista (VTK)** (0.3+) | coupes, isosurfaces, lignes de courant 3D, export VTK |
| API | **FastAPI** | typage Python + validation Pydantic + documentation OpenAPI automatique |
| Frontend | **Next.js + React + TypeScript** | objectifs DWWM, écosystème riche |
| 3D Web | **React Three Fiber** (Three.js) | 3D déclarative en React ; particules et champs vectoriels |
| Tests | **pytest** | concis, fixtures, paramétrage |
| Qualité | **ruff** | linter + formateur rapide |

## 3. Structure du moteur (`simulation/src/nt3d/`)

| Paquet | Rôle | Contenu MVP 0.1 |
|---|---|---|
| `core/` | objets de base, sans physique | `SimulationConfig`, `Grid2D`, `VelocityField` |
| `vortex/` | vortex analytiques | `VortexModel` (abstrait), `SolidBodyRotation`, `RankineVortex`, `GaussianVortex`, `build_vortex` |
| `numerics/` | opérateurs discrets | `VorticityCalculator` (vorticité, divergence, circulation) |
| `analysis/` | observer, mesurer, alerter | `compute_diagnostics`, `check_resolution`, `ResolutionWarning` |
| `visualization/` | rendu | `MatplotlibVisualizer` |
| `physics/` | équations physiques | *réservé* (pression, état, flottabilité) |
| `atmosphere/` | état atmosphérique | *réservé* (`AtmosphereState`) |
| `experiments/` | reproductibilité | *réservé* (`ExperimentRunner`, `SimulationRecorder`) |

**Améliorations par rapport à la structure proposée :**

1. **Package nommé `nt3d`** sous `src/` (au lieu de `src/core`, `src/physics`… directement) :
   les imports deviennent `from nt3d.core import Grid2D`, sans ambiguïté avec d'autres
   paquets nommés `core`. C'est le « src layout » recommandé en Python.
2. **Paquet `analysis/` ajouté** : les diagnostics ne sont ni de la physique ni de la
   visualisation ; ils préparent l'analyse automatique (§20 de la spécification).
3. **`docs/lessons/`** : une leçon par MVP au format imposé (quoi, pourquoi, équation,
   algorithme, code, test, limites).
4. **`simulation/pyproject.toml`** : configuration pytest et ruff au même endroit.
5. **`simulation/run_simulation.py`** : la commande `python run_simulation.py` demandée,
   sans dupliquer `src/main.py`.

## 4. Principes appliqués

| Principe | Application concrète |
|---|---|
| Separation of Concerns | `Grid2D` ne contient aucune donnée physique ; `VorticityCalculator` ne dessine rien ; le visualiseur ne calcule rien |
| **S**ingle responsibility | une classe = une responsabilité (voir tableau ci-dessus) |
| **O**pen/closed | nouveau vortex = nouvelle sous-classe de `VortexModel`, aucun autre fichier modifié |
| **L**iskov | tout `VortexModel` s'utilise de la même façon (`velocity_field(grid)`) |
| **I**nterface segregation | interfaces petites (`tangential_velocity`, `analytical_vorticity`, `core_radius`) |
| **D**ependency inversion | `main.py` dépend de l'abstraction `VortexModel` via la fabrique `build_vortex` |
| DRY | la conversion polaire → cartésien n'existe qu'une fois (`VortexModel.velocity_field`) |
| KISS | pas de base de données, pas d'API, pas de 3D tant que le 2D n'est pas solide |
| Fail fast | `SimulationConfig` et `VelocityField` refusent les entrées invalides (NaN, formes, bornes) |

## 5. Conventions

- Unités SI partout, précisées dans les docstrings et les noms (`max_speed_ms`, `radius_m`).
- Tableaux `(ny, nx)` ; en 3D ce sera `(nz, ny, nx)`.
- `float64` par défaut (précision avant vitesse ; on mesurera avant d'optimiser).
- Code et noms en anglais (standard du métier), commentaires et docs en français (pédagogie).

## 6. Classes prévues (spécification §29)

| Classe | Arrive en | Rôle |
|---|---|---|
| `SimulationConfig` | ✅ 0.1 | paramètres validés |
| `Grid2D` / `Grid3D` | ✅ 0.1 / 0.3 | géométrie |
| `VorticityCalculator` | ✅ 0.1 | ∇×v |
| `AtmosphereState` | 0.2 | ensemble des champs (u, v, w, p, T, ρ, q) |
| `BoundaryConditions` | 0.2 | bords (périodique, mur, ouvert) |
| `PressureSolver` | 0.2 | équilibre cyclostrophique, puis projection (Poisson) |
| `AdvectionSolver` | 0.4 | transport par le vent |
| `FluidSolver` | 0.4 | boucle temporelle, CFL |
| `SimulationRecorder` | 0.4 | sauvegarde des instantanés |
| `ExperimentRunner` | 0.4 | lance une expérience décrite en JSON |
