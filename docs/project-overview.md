# Présentation du projet — NT3D

## 1. Analyse

NT3D combine **trois projets en un** :

1. **Un moteur de simulation scientifique** (Python / NumPy) : le cœur du système.
2. **Une application Web** (FastAPI + Next.js) : l'interface de laboratoire.
3. **Un support pédagogique** : chaque concept physique est documenté, codé, testé, visualisé.

Le risque principal d'un tel projet est de vouloir tout faire d'un coup (3D, humidité,
interface Web…) et de n'avoir rien qui fonctionne. D'où la règle : **une phase = un
logiciel exécutable, testé, documenté**.

## 2. Ce qui rend le projet difficile

| Difficulté | Réponse du projet |
|---|---|
| La physique atmosphérique est complexe | Commencer par des **solutions analytiques** dont on connaît la réponse exacte |
| Les simulations numériques peuvent diverger | Garde-fous (CFL, résolution, NaN) introduits dès qu'une boucle temporelle existe |
| On peut « voir » un vortex sans qu'il soit physique | Chaque figure est accompagnée de **chiffres** (diagnostics) et de **tests** |
| Le frontend peut dévorer le temps | Le Web n'arrive qu'au MVP 1.0, quand le moteur est solide |
| Les résultats dépendent de la résolution | Étude de convergence dès le MVP 0.1 (test d'ordre 2) |

## 3. Ce que le MVP 0.1 livre

```text
Créer un domaine 2D  +  Créer un vortex  +  Calculer la vorticité  +  Afficher le champ
```

- `Grid2D` — grille cartésienne à cellules centrées ;
- `VelocityField` — champ (u, v) validé, superposable ;
- `SolidBodyRotation`, `RankineVortex`, `GaussianVortex` — trois vortex analytiques ;
- `VorticityCalculator` — ω_z, divergence, circulation par différences finies ;
- `compute_diagnostics` / `check_resolution` — chiffres-clés et garde-fou de résolution ;
- `MatplotlibVisualizer` — quatre figures PNG ;
- `main.py` — orchestration + `summary.json`.

## 4. Ce qu'il ne fait pas encore

Pas de boucle temporelle, pas de pression, pas de température, pas de 3D. Le champ
est **imposé** (cinématique), il n'est pas **calculé** par les équations du mouvement
(dynamique). Ce passage cinématique → dynamique est le grand saut des MVP 0.2 à 0.4.
