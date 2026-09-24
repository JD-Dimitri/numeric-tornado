# Limites scientifiques

## Déclarations générales

- **This is not a weather forecasting model.** NT3D ne prévoit pas le temps qu'il fera.
- **This is not a validated tornado prediction model.** Aucun résultat NT3D ne doit être
  utilisé pour évaluer un risque réel.
- **Simplified numerical physics are used.** Les équations sont simplifiées
  (incompressible / anélastique, pas de rayonnement, pas de sol réaliste…).
- **Grid resolution strongly affects vortex behaviour.** Un vortex couvrant peu de mailles
  est lissé, affaibli ou déformé par la discrétisation.
- **Turbulence and cloud microphysics are simplified.** Les tourbillons plus petits que la
  maille ne sont pas résolus ; la condensation sera un modèle de saturation élémentaire.
- **Real tornado genesis remains scientifically complex.** La recherche actuelle, avec des
  modèles à très haute résolution et des observations radar, n'explique pas encore
  complètement pourquoi certains orages produisent des tornades et d'autres non.

## Limites spécifiques au MVP 0.1

| Limite | Conséquence |
|---|---|
| Champ **imposé** (cinématique), aucune équation du mouvement | le vortex ne peut ni se renforcer ni se dissiper |
| Stationnaire (pas de temps) | aucune évolution, pas de CFL |
| 2D horizontal | pas de courant ascendant, pas d'étirement vertical |
| Pas de pression, température, densité | pas de lien vent ↔ pression pour l'instant |
| Différences d'ordre 1 aux bords | erreur plus grande sur la première et la dernière ligne de la grille |
| Rankine : cassure de pente en r = R | erreur numérique locale (vorticité ≈ 0,30 au lieu d'une marche 0,53 → 0 ; petite vorticité négative parasite ≈ −0,003 s⁻¹ ; divergence parasite ≈ 0,05 s⁻¹ sur l'anneau r ≈ R) |
| Rotation solide | vitesse illimitée au loin (374 m/s au coin du domaine par défaut) : cas de test, pas un vortex réel |
| Vortex parfaitement axisymétrique | les vortex réels sont asymétriques, multiples, instationnaires |
| Rotation terrestre (Coriolis) ignorée | justifié à l'échelle de ~1 km, faux à l'échelle d'une supercellule entière |

## Garde-fous en place

- `SimulationConfig` : 8 ≤ nx, ny ≤ 4096 ; dimensions > 0.
- `VelocityField` : refuse NaN, infinis, formes incorrectes.
- `check_resolution` : `ResolutionWarning` si moins de 4 cellules par rayon de cœur.

Garde-fous prévus (MVP 0.4) : contrôle CFL, arrêt si NaN apparaît en cours de simulation,
arrêt si l'énergie cinétique explose, pas de temps adaptatif.
