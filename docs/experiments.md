# Expériences numériques

## Principes

Une expérience NT3D doit être **reproductible** : mêmes paramètres ⇒ mêmes résultats.
Elle est entièrement décrite par un fichier JSON, et ses résultats sont enregistrés avec
les paramètres qui les ont produits.

Format cible (à partir du MVP 0.2) :

```json
{
  "experiment_id": "EXP-0001",
  "date": "2026-09-24T16:30:00+02:00",
  "nt3d_version": "0.2.0",
  "parameters": { "model": "rankine", "max_velocity_ms": 40, "radius_m": 150, "convergence_s": 0.0 },
  "initial_conditions": "analytical",
  "grid_resolution": { "nx": 128, "ny": 128, "lx_m": 2000, "ly_m": 2000 },
  "dt_s": null,
  "duration_s": null,
  "results": { "max_vorticity_s": 0.533, "max_speed_ms": 39.9 },
  "notes": ""
}
```

Au MVP 0.1, `summary.json` en est l'embryon (paramètres + grille + diagnostics).

## Règles d'interprétation

1. **Corrélation ≠ causalité.** Si deux paramètres varient ensemble, on ne peut pas savoir
   lequel agit. On ne varie **qu'un paramètre à la fois** par rapport à une référence.
2. **Toujours vérifier la résolution.** Un résultat qui change quand on double nx n'est pas
   un résultat physique, c'est un artefact numérique.
3. **Chiffres avant images.** Une figure convaincante ne prouve rien sans diagnostic.

## Expériences réalisables dès le MVP 0.1

| Id | Question | Commande |
|---|---|---|
| EXP-0.1-A | Les trois modèles ont-ils la même vorticité à V, R égaux ? | `--model solid_body` / `rankine` / `gaussian` |
| EXP-0.1-B | Comment l'erreur sur ω_z varie-t-elle avec la résolution ? | `--nx 32`, `64`, `128`, `256` (voir le garde-fou à 32) |
| EXP-0.1-C | Que devient la vorticité si le vortex tourne en sens horaire ? | `--rotation -1` |
| EXP-0.1-D | Vortex plus petit à vitesse égale : que devient ω_z ? | `--radius 75` vs `--radius 300` |

Résultats de référence (grille 128², V = 40 m/s, R = 150 m) :

| Modèle | ω_z max numérique | ω_z max exact | Écart | Γ (disque r < 800 m) |
|---|---|---|---|---|
| Rotation solide | 0,5333 s⁻¹ | 0,5333 s⁻¹ | 0,00 % | (croît sans limite) |
| Rankine | 0,5333 s⁻¹ | 0,5333 s⁻¹ | 0,00 % | 37 699 m²/s (= 2πRV) |
| Gaussien | 0,9241 s⁻¹ | 0,9304 s⁻¹ | 0,67 % | 52 700 m²/s |

Observation : à vitesse maximale égale, le vortex gaussien concentre davantage sa
vorticité au centre (pic ≈ 1,7 × Rankine).

## Expériences planifiées (MVP 0.2)

| Id | Description |
|---|---|
| Experiment 001 | Vortex without convergence |
| Experiment 002 | Vortex with weak convergence |
| Experiment 003 | Vortex with strong convergence |
