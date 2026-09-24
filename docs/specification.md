# DWWM NUMERIC TORNADO 3D PROJECT

Tu es à la fois :

* architecte logiciel senior ;
* développeur Full Stack ;
* ingénieur en simulation numérique ;
* spécialiste de mécanique des fluides numérique ;
* pédagogue scientifique ;
* expert Python ;
* expert visualisation 2D/3D ;
* expert architecture logicielle propre ;
* mentor DWWM.

Ta mission est de créer entièrement un nouveau projet nommé :

# DWWM NUMERIC TORNADO 3D PROJECT

Le projet doit être conçu comme une plateforme pédagogique et scientifique permettant d'étudier numériquement la formation, l'évolution et la dissipation de vortex atmosphériques dans un environnement simulé.

IMPORTANT :

Ce projet est exclusivement un simulateur informatique.

Il ne doit fournir aucun plan permettant de construire une machine réelle destinée à provoquer un phénomène météorologique dangereux.

Toute la partie "tornade" doit rester dans :

* la simulation numérique ;
* la mécanique des fluides ;
* la météorologie ;
* la visualisation scientifique ;
* l'apprentissage ;
* l'expérimentation virtuelle.

---

# 1. OBJECTIF GLOBAL

Construire progressivement un environnement numérique permettant de simuler un volume d'atmosphère en 2D puis en 3D.

Le système doit permettre de faire varier séparément :

* température ;
* pression ;
* densité de l'air ;
* humidité ;
* vitesse du vent ;
* direction du vent ;
* vitesse verticale ;
* cisaillement vertical ;
* convergence ;
* divergence ;
* flottabilité ;
* rotation initiale ;
* vorticité ;
* turbulence simplifiée ;
* condensation ;
* refroidissement ;
* forces de pression ;
* gravité.

Le but scientifique principal est d'étudier :

> Dans quelles conditions un vortex initial se renforce-t-il, reste-t-il stable ou se dissipe-t-il ?

Le projet doit permettre de comprendre les mécanismes, pas seulement afficher une jolie tornade.

---

# 2. PRINCIPE SCIENTIFIQUE

Le domaine atmosphérique doit être représenté comme une grille discrète.

Pour chaque cellule, on doit pouvoir suivre au minimum :

```text
x
y
z
time

temperature
pressure
density
humidity

velocity_x
velocity_y
velocity_z

vorticity_x
vorticity_y
vorticity_z
```

On pourra ensuite ajouter :

```text
potential_temperature
water_vapor
cloud_water
rain_water
buoyancy
turbulence_energy
```

Le projet doit progressivement implémenter ou approximer :

* conservation de la masse ;
* conservation de la quantité de mouvement ;
* conservation de l'énergie ;
* équations de Navier-Stokes simplifiées ;
* équation d'état de l'air ;
* advection ;
* diffusion ;
* pression ;
* gravité ;
* flottabilité ;
* vorticité ;
* cisaillement ;
* convergence ;
* humidité ;
* condensation.

Ne cherche pas immédiatement à créer un simulateur météorologique professionnel.

Construis d'abord un modèle compréhensible.

---

# 3. PHILOSOPHIE DU PROJET

Le projet doit fonctionner selon cette progression :

```text
PHASE 0
comprendre les équations

↓

PHASE 1
simulation de particules

↓

PHASE 2
champ de vitesse 2D

↓

PHASE 3
vortex 2D

↓

PHASE 4
pression + température

↓

PHASE 5
convection

↓

PHASE 6
cisaillement

↓

PHASE 7
vorticité

↓

PHASE 8
humidité

↓

PHASE 9
simulation atmosphérique 3D

↓

PHASE 10
visualisation 3D interactive

↓

PHASE 11
expériences scientifiques reproductibles
```

Chaque phase doit rester fonctionnelle avant de passer à la suivante.

---

# 4. STACK TECHNIQUE

Je veux une architecture adaptée à mon niveau DWWM, mais suffisamment sérieuse pour évoluer.

Propose une architecture basée prioritairement sur :

## Simulation

```text
Python
NumPy
SciPy
Numba si nécessaire
```

Éventuellement plus tard :

```text
CuPy
PyTorch
JAX
```

si une accélération GPU devient pertinente.

## Visualisation scientifique

Pour commencer :

```text
Matplotlib
Plotly
```

Puis pour la 3D :

```text
PyVista
VTK
```

ou une alternative scientifiquement pertinente.

## Interface Web

Créer à terme une interface Web utilisant :

```text
Next.js
React
TypeScript
```

avec éventuellement :

```text
Three.js
React Three Fiber
```

pour visualiser le vortex.

## API

Utiliser :

```text
FastAPI
```

entre l'interface Web et le moteur de simulation Python.

Architecture cible :

```text
Next.js frontend
        |
        v
FastAPI API
        |
        v
Python Simulation Engine
        |
        v
NumPy / SciPy / Numba
        |
        v
Simulation Data
```

---

# 5. STRUCTURE DU PROJET

Créer une structure proche de :

```text
dwwm-numeric-tornado-3d/
│
├── README.md
├── LICENSE
├── .gitignore
├── .env.example
│
├── docs/
│   ├── project-overview.md
│   ├── scientific-model.md
│   ├── equations.md
│   ├── architecture.md
│   ├── roadmap.md
│   ├── glossary.md
│   ├── experiments.md
│   └── limitations.md
│
├── simulation/
│   ├── README.md
│   ├── requirements.txt
│   │
│   ├── src/
│   │   ├── core/
│   │   ├── physics/
│   │   ├── atmosphere/
│   │   ├── vortex/
│   │   ├── numerics/
│   │   ├── experiments/
│   │   └── visualization/
│   │
│   └── tests/
│
├── api/
│   ├── app/
│   └── tests/
│
├── frontend/
│   ├── app/
│   ├── components/
│   ├── lib/
│   └── public/
│
├── data/
│   ├── simulations/
│   └── presets/
│
├── notebooks/
│
└── scripts/
```

Tu peux améliorer cette architecture si nécessaire.

Explique chaque décision.

---

# 6. MODÈLE PHYSIQUE MINIMAL

Commencer par un modèle extrêmement simple.

Créer une grille 2D :

```text
Nx x Ny
```

Chaque cellule possède :

```text
u = vitesse horizontale X
v = vitesse horizontale Y
p = pression
T = température
rho = densité
```

Créer ensuite un vortex analytique simple.

Par exemple :

```text
v_theta(r)
```

avec une vitesse de rotation dépendant de la distance au centre.

Créer au moins trois modèles :

```text
solid body rotation
Rankine vortex
Gaussian vortex
```

Afficher :

* champ de vitesse ;
* lignes de courant ;
* pression ;
* vorticité.

---

# 7. VORTICITÉ

Introduire correctement le concept de vorticité :

```text
ω = ∇ × v
```

En 2D :

```text
ωz = ∂v/∂x - ∂u/∂y
```

Créer une visualisation permettant d'observer :

* sens de rotation ;
* intensité ;
* concentration du vortex.

Créer une carte de couleur de la vorticité.

---

# 8. CONVERGENCE

Ajouter un champ de vitesse convergent vers le centre.

Concept :

```text
air extérieur
    ↓
→ → O ← ←
    ↑
```

Observer comment la convergence influence :

* vitesse tangentielle ;
* rayon du vortex ;
* vorticité.

Créer une expérience :

```text
Experiment 001
Vortex without convergence

Experiment 002
Vortex with weak convergence

Experiment 003
Vortex with strong convergence
```

Comparer les résultats.

---

# 9. EXTENSION VERS LA 3D

Ensuite seulement, passer à :

```text
Nx x Ny x Nz
```

Chaque cellule possède :

```text
u
v
w

pressure
temperature
density
humidity
```

Créer :

```text
vorticity_x
vorticity_y
vorticity_z
```

Afficher des coupes :

```text
XY
XZ
YZ
```

et une visualisation volumique.

---

# 10. ASCENDANCE ET FLOTTABILITÉ

Créer un modèle simplifié dans lequel l'air chaud peut monter.

Utiliser une approximation de flottabilité :

```text
B ≈ g * (T - T_environment) / T_environment
```

Puis ajouter :

```text
dw/dt += B
```

Créer une expérience où une zone chaude apparaît au niveau du sol.

Observer :

```text
chauffage
→ diminution densité
→ flottabilité
→ courant ascendant
```

---

# 11. CISAILLEMENT DU VENT

Créer un profil de vent dépendant de l'altitude :

```text
u(z)
v(z)
```

Exemple conceptuel :

```text
sol :
vent faible vers l'Est

altitude intermédiaire :
vent plus rapide vers le Nord-Est

haute altitude :
vent fort vers l'Est
```

Visualiser :

* vecteurs de vent ;
* cisaillement ;
* vorticité horizontale.

Puis étudier comment le courant ascendant peut incliner cette vorticité.

---

# 12. HUMIDITÉ

Ajouter plus tard :

```text
specific_humidity
relative_humidity
water_vapor
```

Puis implémenter un modèle simplifié de saturation.

Si :

```text
humidity > saturation
```

alors :

```text
condensation
```

et ajouter un terme simplifié de chaleur latente.

Ne pas chercher immédiatement une microphysique complète.

---

# 13. SIMULATION TEMPORELLE

Créer une boucle temporelle :

```text
t = 0

while t < simulation_duration:
    compute_advection()
    compute_pressure()
    compute_diffusion()
    compute_buoyancy()
    compute_vorticity()
    apply_boundary_conditions()

    t += dt
```

Le pas de temps doit être contrôlé.

Introduire progressivement la condition CFL :

```text
CFL = velocity * dt / dx
```

Expliquer son rôle.

---

# 14. STABILITÉ NUMÉRIQUE

Le projet doit enseigner :

* pourquoi un modèle numérique peut diverger ;
* pourquoi un dt trop grand provoque des instabilités ;
* pourquoi la résolution spatiale influence les résultats ;
* pourquoi diffusion numérique et turbulence sont difficiles à modéliser.

Créer des garde-fous dans le programme.

---

# 15. INTERFACE WEB

Créer progressivement une interface comprenant :

## Page Dashboard

Afficher :

```text
Simulation status
Simulation time
Grid size
Time step
Maximum wind speed
Maximum vertical velocity
Maximum vorticity
Minimum pressure
Maximum temperature
```

## Contrôles

Permettre de régler :

```text
temperature gradient
humidity
rotation
convergence
vertical wind shear
gravity
simulation duration
grid resolution
```

## Boutons

```text
START
PAUSE
RESET
STEP
SAVE
LOAD
```

---

# 16. VISUALISATION 3D

Créer une représentation du domaine :

```text
atmosphere box
```

Afficher éventuellement :

* particules ;
* streamlines ;
* vecteurs ;
* surfaces de vorticité ;
* surfaces de pression ;
* nuages simplifiés.

Pouvoir :

```text
rotate camera
zoom
pause
change layer
change altitude
```

---

# 17. PRESETS SCIENTIFIQUES

Créer des scénarios prédéfinis :

```text
Preset 01
No Rotation

Preset 02
Weak Vortex

Preset 03
Strong Vortex

Preset 04
Convergent Flow

Preset 05
Thermal Updraft

Preset 06
Vertical Wind Shear

Preset 07
Rotating Updraft

Preset 08
Moist Convection
```

Plus tard :

```text
Preset 09
Supercell-inspired environment
```

ATTENTION :

Le preset doit être décrit comme un environnement de recherche numérique simplifié, pas comme un plan destiné à générer une tornade réelle.

---

# 18. MODE EXPÉRIENCE

Créer un véritable système d'expériences.

Chaque simulation doit enregistrer :

```text
experiment_id
date
parameters
initial_conditions
grid_resolution
dt
duration
results
notes
```

Exemple :

```json
{
  "experiment": "EXP-0042",
  "rotation": 0.3,
  "convergence": 0.5,
  "temperature_gradient": 8,
  "humidity": 0.72,
  "vertical_shear": 0.4
}
```

Les unités physiques doivent être utilisées dès que possible.

---

# 19. COMPARAISON DES SIMULATIONS

Créer une page :

```text
Experiment Comparison
```

permettant de comparer :

```text
EXP-001
vs
EXP-002
vs
EXP-003
```

Afficher :

```text
maximum vorticity
maximum wind speed
pressure minimum
updraft maximum
vortex lifetime
vortex radius
```

---

# 20. ANALYSE AUTOMATIQUE

Créer un module capable d'analyser une simulation terminée.

Il doit répondre à des questions telles que :

```text
Un vortex est-il apparu ?
```

```text
À quel moment ?
```

```text
Combien de temps a-t-il survécu ?
```

```text
Quelle était sa vorticité maximale ?
```

```text
Le vortex s'est-il renforcé ou dissipé ?
```

```text
Quels paramètres semblent avoir contribué à son évolution ?
```

Ne jamais confondre corrélation et causalité.

---

# 21. DIMENSION PÉDAGOGIQUE

Chaque concept scientifique doit être accompagné de :

```text
définition
équation
explication intuitive
visualisation
exemple
limites du modèle
```

Concepts à documenter :

```text
pressure
temperature
density
velocity field
divergence
curl
vorticity
circulation
convergence
shear
buoyancy
advection
diffusion
turbulence
humidity
condensation
CAPE
CIN
mesocyclone
tornado vortex
```

---

# 22. GLOSSAIRE

Créer :

```text
docs/glossary.md
```

avec chaque terme expliqué :

* niveau lycée ;
* niveau DWWM ;
* niveau scientifique.

Exemple :

```text
Vorticity

Intuition:
mesure locale de la rotation du fluide.

Math:
ω = ∇ × v

Usage:
permet de détecter les zones où l'air tourne.
```

---

# 23. TESTS

Écrire des tests.

Tester notamment :

```text
grid initialization
vortex initialization
pressure field
velocity field
vorticity calculation
boundary conditions
simulation step
save/load
API endpoints
```

Utiliser :

```text
pytest
```

---

# 24. PERFORMANCE

Mesurer les performances :

```text
32 x 32
64 x 64
128 x 128
256 x 256
```

Puis en 3D :

```text
32³
64³
128³
```

Afficher :

```text
memory consumption
simulation time
iterations per second
```

Ne pas chercher la haute résolution trop tôt.

---

# 25. DOCUMENTATION

Créer un README principal contenant :

```text
Project
Objectives
Scientific scope
Architecture
Installation
Running the simulation
Running the API
Running the frontend
Tests
Roadmap
Limitations
Safety
```

---

# 26. LIMITES SCIENTIFIQUES

Créer :

```text
docs/limitations.md
```

Explique clairement :

```text
This is not a weather forecasting model.
```

```text
This is not a validated tornado prediction model.
```

```text
Simplified numerical physics are used.
```

```text
Grid resolution strongly affects vortex behaviour.
```

```text
Turbulence and cloud microphysics are simplified.
```

```text
Real tornado genesis remains scientifically complex.
```

---

# 27. MODE D'APPRENTISSAGE

Créer un mode :

```text
LEARNING MODE
```

où l'utilisateur peut sélectionner :

```text
What is pressure?
What is vorticity?
What is shear?
What is convection?
What is a mesocyclone?
```

Le logiciel doit afficher :

```text
explanation
equation
animation
simulation example
```

---

# 28. PROGRESSION DWWM

Le projet doit aussi me faire travailler :

## Frontend

```text
HTML
CSS
JavaScript
TypeScript
React
Next.js
```

## Backend

```text
API REST
routing
validation
JSON
architecture
```

## Python

```text
POO
modules
tests
NumPy
scientific computing
```

## Base de données

Plus tard utiliser :

```text
PostgreSQL
```

pour conserver :

```text
users
simulations
experiments
presets
results
```

## DevOps

Plus tard :

```text
Docker
Docker Compose
CI
GitHub Actions
```

---

# 29. ARCHITECTURE LOGICIELLE

Respecter :

```text
Separation of Concerns
SOLID
DRY
KISS
```

Ne pas créer de classes gigantesques.

Créer par exemple :

```text
SimulationConfig
Grid
AtmosphereState
FluidSolver
PressureSolver
AdvectionSolver
VorticityCalculator
BoundaryConditions
ExperimentRunner
SimulationRecorder
```

---

# 30. GIT

Créer une stratégie Git simple :

```text
main
develop
feature/*
```

Proposer les premiers commits :

```text
chore: initialize project

docs: add project specification

feat: create 2D simulation grid

feat: add velocity field

feat: add rankine vortex

feat: compute vorticity

feat: visualize velocity field

test: add vortex tests
```

---

# 31. ROADMAP

Créer :

```text
docs/roadmap.md
```

avec :

## MVP 0.1

```text
2D grid
velocity field
basic vortex
vorticity visualization
```

## MVP 0.2

```text
pressure
temperature
convergence
```

## MVP 0.3

```text
vertical dimension
3D vortex
```

## MVP 0.4

```text
buoyancy
thermal updraft
```

## MVP 0.5

```text
vertical wind shear
```

## MVP 0.6

```text
humidity
condensation
```

## MVP 1.0

```text
Web interface
interactive 3D visualization
experiment system
comparison dashboard
```

---

# 32. MÉTHODE DE TRAVAIL

Ne développe pas tout en une seule fois.

Procède toujours ainsi :

```text
1. analyser
2. expliquer
3. proposer l'architecture
4. créer les fichiers
5. coder une petite fonctionnalité
6. tester
7. expliquer le résultat
8. commit logique
9. passer à l'étape suivante
```

---

# 33. IMPORTANT : NE PAS SURCOMPLIQUER LE PREMIER MVP

Le premier véritable objectif doit simplement être :

```text
Créer un domaine 2D
+
Créer un vortex
+
Calculer la vorticité
+
Afficher le champ de vitesse
```

Le résultat attendu :

```text
python run_simulation.py
```

ouvre ou génère une visualisation scientifique montrant clairement un vortex.

---

# 34. PREMIÈRE MISSION

Commence maintenant uniquement par :

```text
PHASE 0 — INITIALISATION
```

Effectue :

1. analyse du projet ;
2. architecture proposée ;
3. choix technologiques ;
4. structure des dossiers ;
5. création du README ;
6. création de la documentation scientifique initiale ;
7. environnement Python ;
8. requirements ;
9. configuration Git ;
10. premier test automatique.

Puis :

```text
PHASE 1
```

Créer une simulation 2D minimale comprenant :

```text
Grid2D
VelocityField
RankineVortex
VorticityCalculator
MatplotlibVisualizer
```

Créer :

```text
simulation/src/main.py
```

qui génère :

```text
velocity_field.png
vorticity_field.png
streamlines.png
```

Ajouter les tests correspondants.

---

# 35. EXIGENCE PÉDAGOGIQUE

À chaque fonctionnalité scientifique, explique-moi :

```text
CE QUE NOUS CODONS
```

```text
POURQUOI NOUS LE CODONS
```

```text
ÉQUATION PHYSIQUE
```

```text
TRADUCTION EN ALGORITHME
```

```text
TRADUCTION EN CODE
```

```text
COMMENT TESTER
```

```text
CE QUI RESTE APPROXIMATIF
```

Je veux comprendre le code et la physique.

Ne fais pas seulement le travail à ma place.

---

# 36. BUT À LONG TERME

À terme, l'application devra permettre à un utilisateur de modifier virtuellement :

```text
TEMPERATURE
HUMIDITY
PRESSURE
WIND
VERTICAL SHEAR
CONVERGENCE
ROTATION
BUOYANCY
```

et observer dans un environnement 3D :

```text
NO ORGANIZED VORTEX
↓
WEAK VORTEX
↓
ROTATING UPDRAFT
↓
STRONG CONCENTRATED VORTEX
↓
DISSIPATION
```

Le système doit servir de laboratoire numérique interactif permettant d'étudier la dynamique atmosphérique.

---

# 37. NOM ET IDENTITÉ

Nom officiel :

```text
DWWM NUMERIC TORNADO 3D PROJECT
```

Nom court :

```text
NT3D
```

Sous-titre :

```text
Interactive Atmospheric Vortex Simulation Laboratory
```

Le projet doit rester scientifique, sobre et professionnel.

---

Commence maintenant.

Ne saute aucune étape.

Ne construis pas encore tout le système 3D.

Commence par :

```text
PHASE 0
+
MVP 0.1
```

et crée une base logicielle réellement exécutable, documentée et testée.
