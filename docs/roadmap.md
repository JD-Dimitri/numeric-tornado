# Roadmap

Règle : **chaque version reste exécutable et testée** avant de passer à la suivante.

## ✅ MVP 0.1 — Domaine 2D et vortex *(livré)*

- [x] Grille 2D (`Grid2D`, `SimulationConfig` validée)
- [x] Champ de vitesse (`VelocityField`, superposition)
- [x] Vortex : rotation solide, Rankine, gaussien (Lamb-Oseen)
- [x] Vorticité, divergence, circulation (différences finies d'ordre 2)
- [x] Visualisation : vecteurs, vorticité, lignes de courant, profils radiaux
- [x] Diagnostics + garde-fou de résolution
- [x] 60 tests pytest (dont convergence d'ordre 2)

## MVP 0.2 — Pression, température, convergence

- [ ] `AtmosphereState` (u, v, p, T, ρ) + équation d'état p = ρ R_d T
- [ ] Pression d'équilibre cyclostrophique du vortex (minimum au centre)
- [ ] Champ de convergence radial superposé au vortex
- [ ] Expériences 001 / 002 / 003 (sans / faible / forte convergence)
- [ ] Premier format JSON d'expérience (`data/presets/`)
- [ ] `BoundaryConditions`
- [ ] Benchmark 2D (32² → 256²)

## MVP 0.3 — Dimension verticale

- [ ] `Grid3D` (nz, ny, nx), champs (u, v, w)
- [ ] Vortex 3D (colonne, puis profil variant avec z)
- [ ] ω_x, ω_y, ω_z ; coupes XY, XZ, YZ
- [ ] Premier rendu volumique (PyVista)

## MVP 0.4 — Flottabilité et ascendance

- [ ] Boucle temporelle `FluidSolver` + condition CFL + garde-fous (NaN, explosion)
- [ ] Advection semi-lagrangienne, diffusion
- [ ] Flottabilité B = g (T − T_env) / T_env ; bulle chaude au sol
- [ ] `SimulationRecorder`, `ExperimentRunner`

## MVP 0.5 — Cisaillement vertical

- [ ] Profils u(z), v(z) ; vorticité horizontale
- [ ] Inclinaison de la vorticité par un courant ascendant

## MVP 0.6 — Humidité

- [ ] q_v, humidité relative, saturation (Tetens)
- [ ] Condensation + chaleur latente simplifiée

## MVP 1.0 — Laboratoire interactif

- [ ] API FastAPI (START / PAUSE / RESET / STEP / SAVE / LOAD)
- [ ] Frontend Next.js : dashboard, contrôles, Learning Mode
- [ ] Visualisation 3D React Three Fiber
- [ ] Système d'expériences + page de comparaison
- [ ] Analyse automatique (apparition, durée de vie, renforcement/dissipation)
- [ ] Docker Compose, GitHub Actions, PostgreSQL
