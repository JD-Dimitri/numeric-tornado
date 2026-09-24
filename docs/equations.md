# Équations — Phase 0

Ce document pose les équations que le projet implémentera **progressivement**.
Statut : ✅ implémenté · 🟡 prévu · ⚪ hors périmètre pour l'instant.

## 1. Opérateurs de base

| Opérateur | Définition | Signification | Statut |
|---|---|---|---|
| Gradient | ∇f = (∂f/∂x, ∂f/∂y, ∂f/∂z) | direction de plus forte augmentation de f | ✅ (via `np.gradient`) |
| Divergence | ∇·v = ∂u/∂x + ∂v/∂y + ∂w/∂z | l'air s'écarte (>0) ou converge (<0) | ✅ 2D |
| Rotationnel | ∇×v | rotation locale du fluide = vorticité | ✅ composante z |
| Laplacien | ∇²f = ∂²f/∂x² + ∂²f/∂y² + ∂²f/∂z² | écart d'une valeur à la moyenne de ses voisins | 🟡 (diffusion) |

## 2. Cinématique (MVP 0.1)

**Vitesse d'un vortex axisymétrique** (centre (x_c, y_c), r = distance au centre) :

```text
u = −v_θ(r) · (y − y_c) / r
v = +v_θ(r) · (x − x_c) / r
```

**Vorticité verticale** ✅

```text
ω_z = ∂v/∂x − ∂u/∂y
```

En coordonnées polaires, pour un écoulement purement tangentiel :

```text
ω_z(r) = (1/r) · d(r·v_θ)/dr
```

**Circulation** (théorème de Stokes) ✅

```text
Γ = ∮_C v·dl = ∬_S ω_z dA
```

Pour Rankine, tout cercle de rayon ≥ R donne Γ = 2π R V.

## 3. Dynamique (MVP 0.2 → 0.6)

**Équation d'état (gaz parfait)** 🟡 0.2

```text
p = ρ · R_d · T          R_d = 287,05 J·kg⁻¹·K⁻¹
```

**Équilibre cyclostrophique** 🟡 0.2 — pression d'un vortex stationnaire intense
(la force de pression compense la force centrifuge ; Coriolis négligé à petite échelle) :

```text
(1/ρ) · ∂p/∂r = v_θ² / r
```

**Conservation de la masse** 🟡 (approximation incompressible / anélastique)

```text
∂ρ/∂t + ∇·(ρv) = 0      →      ∇·v ≈ 0   (incompressible)
```

**Quantité de mouvement — Navier-Stokes simplifié** 🟡 0.4

```text
∂v/∂t + (v·∇)v = −(1/ρ₀)∇p' + B·k̂ + ν∇²v
  advection        pression   flottabilité  diffusion
```

**Flottabilité** 🟡 0.4

```text
B ≈ g · (T − T_env) / T_env        dw/dt += B
```

**Équation de la vorticité** 🟡 0.5 (3D, fluide incompressible) :

```text
Dω/Dt = (ω·∇)v + ν∇²ω  (+ terme barocline ∇B × k̂)
         étirement / inclinaison
```

C'est **la** équation-clé du projet : elle explique comment un courant ascendant peut
*incliner* la vorticité horizontale issue du cisaillement vers la verticale, et comment la
convergence *étire* et renforce un vortex vertical.

**Humidité et condensation** 🟡 0.6

```text
q_sat(T, p) ≈ (0,622 · e_s(T)) / p          e_s : formule de Tetens / Magnus
si q_v > q_sat :  Δq = q_v − q_sat ;  q_v −= Δq ;  q_c += Δq ;  T += (L_v / c_p) · Δq
```

## 4. Discrétisation (MVP 0.1)

Différence **centrée** d'ordre 2 à l'intérieur, **décentrée** d'ordre 1 aux bords :

```text
∂f/∂x |_i ≈ (f_{i+1} − f_{i−1}) / (2 dx)      erreur O(dx²)
∂f/∂x |_0 ≈ (f_1 − f_0) / dx                   erreur O(dx)
```

**Condition CFL** 🟡 0.4 (dès qu'il y a une boucle temporelle) :

```text
CFL = |v|_max · dt / dx ≤ C_max   (C_max ≈ 0,5 à 1 selon le schéma)
```

Interprétation : pendant un pas de temps, l'information ne doit pas traverser plus d'une
cellule. Sinon le schéma « rate » des cellules et l'erreur explose.
