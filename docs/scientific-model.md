# Modèle scientifique

Ce document décrit **ce que le modèle représente** à chaque version. Les équations
détaillées sont dans [`equations.md`](equations.md).

## 1. Représentation de l'atmosphère

L'atmosphère est découpée en une **grille discrète**. Chaque cellule porte des valeurs
moyennes sur son volume (ou sa surface en 2D).

| Version | Dimension | Variables par cellule |
|---|---|---|
| **0.1 (actuel)** | 2D (x, y) | u, v ; dérivés : \|v\|, ω_z, D |
| 0.2 | 2D | + p, T, ρ ; champ de convergence |
| 0.3 | 3D (x, y, z) | + w ; ω_x, ω_y, ω_z |
| 0.4 | 3D | + flottabilité B, θ |
| 0.6 | 3D | + humidité q_v, eau nuageuse q_c |

Unités SI partout : m, s, m/s, Pa, K, kg/m³.

## 2. MVP 0.1 : modèle **cinématique**

On *impose* un champ de vitesse donné par une formule, au lieu de le *calculer*.
C'est volontaire : on peut ainsi vérifier les outils numériques (dérivées, vorticité,
circulation) sur des cas dont la réponse exacte est connue, **avant** de les utiliser sur
des champs inconnus.

### Géométrie

- Domaine carré centré sur l'origine, 2 km de côté par défaut.
- Grille 128 × 128 → dx = 15,6 m.
- Points au centre des cellules : x_i = −L/2 + (i + ½)·dx.
- Tableaux de forme `(ny, nx)` : `field[j, i]` ↔ (x_i, y_j).

### Vortex axisymétriques

Un vortex axisymétrique est décrit par sa vitesse tangentielle v_θ(r) :

| Modèle | v_θ(r) | ω_z(r) | Intérêt |
|---|---|---|---|
| Rotation solide | Ω r | 2Ω | test exact ; non physique au loin |
| Rankine | V r/R (r ≤ R) ; V R/r (r > R) | 2V/R (r ≤ R) ; 0 sinon | modèle d'école des tourbillons atmosphériques |
| Gaussien (Lamb-Oseen) | Γ/(2πr)·(1 − e^(−r²/r_c²)) | Γ/(π r_c²)·e^(−r²/r_c²) | profil lisse, solution exacte d'un vortex visqueux |

Paramètres par défaut : V = 40 m/s, R = 150 m (ordre de grandeur d'un vortex intense de
petite échelle, choisi pour être lisible, sans prétention de réalisme).

La fabrique `build_vortex` règle les trois modèles pour qu'ils aient la **même vitesse
v_θ(R) = V**, afin de les comparer à paramètres égaux.

### Vorticité

ω_z = ∂v/∂x − ∂u/∂y, calculée par différences finies centrées d'ordre 2.
Validée contre les solutions exactes (voir `tests/test_vorticity.py`).

## 3. Trajectoire vers le modèle dynamique

```text
0.1  champ imposé                            (cinématique)
0.2  champ imposé + pression équilibrée      (équilibre cyclostrophique)
0.3  3D, champ imposé
0.4  boucle temporelle : advection + flottabilité  (premiers pas dynamiques)
0.5  cisaillement : inclinaison de la vorticité horizontale
0.6  humidité, condensation, chaleur latente
```

Le solveur de Navier-Stokes simplifié (projection de pression, advection
semi-lagrangienne, diffusion implicite) sera introduit à partir de 0.4 et documenté dans
une leçon dédiée.
