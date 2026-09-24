# Leçon MVP 0.1 — Un vortex sur une grille

Chaque fonctionnalité suit le même plan :
**Ce que nous codons · Pourquoi · Équation · Algorithme · Code · Comment tester · Ce qui reste approximatif.**

Lis la leçon avec le code ouvert à côté. Les exercices en fin de document sont à faire **toi-même**.

---

## 1. La grille — `Grid2D`

**CE QUE NOUS CODONS** — Un découpage du carré [−1 km, +1 km]² en nx × ny cellules.

**POURQUOI** — Un ordinateur ne manipule pas un espace continu : il stocke des valeurs en un
nombre fini de points. La grille est le « papier millimétré » de toute la simulation.

**ÉQUATION**

```text
dx = Lx / nx          x_i = −Lx/2 + (i + ½)·dx      i = 0 … nx−1
```

**ALGORITHME**
1. Calculer dx, dy.
2. Construire les vecteurs 1D `x`, `y` (centres de cellules).
3. Construire les tableaux 2D `X`, `Y` avec `meshgrid` : `X[j, i] = x[i]`, `Y[j, i] = y[j]`.

**CODE** — `simulation/src/nt3d/core/grid.py`

```python
self.x = -self.lx / 2 + (np.arange(self.nx) + 0.5) * self.dx
self.X, self.Y = np.meshgrid(self.x, self.y, indexing="xy")   # forme (ny, nx)
```

Point clé : **ligne = y, colonne = x**. Se tromper ici inverse silencieusement les dérivées.

**COMMENT TESTER** — `tests/test_grid.py` : forme `(ny, nx)`, x croissant le long des
colonnes, symétrie autour de 0, aucun point exactement en (0, 0), mémoire = nx·ny·8 octets.

**CE QUI RESTE APPROXIMATIF** — Une cellule représente une moyenne : tout ce qui est plus
petit que dx est invisible.

---

## 2. Le champ de vitesse — `VelocityField`

**CE QUE NOUS CODONS** — Deux tableaux `u`, `v` validés, avec la norme et l'addition.

**POURQUOI** — Le vent est *la* variable centrale : il transporte chaleur, humidité et
rotation. La superposition (`champ1 + champ2`) permettra d'ajouter la convergence au MVP 0.2.

**ÉQUATION** — v = (u, v), |v| = √(u² + v²).

**ALGORITHME** — Vérifier forme et finitude à la construction (*fail fast*), puis calculer
`np.hypot(u, v)` élément par élément.

**CODE** — `simulation/src/nt3d/core/velocity_field.py`

```python
if not np.all(np.isfinite(arr)):
    raise ValueError(f"{name} contient des NaN ou des infinis")
```

**COMMENT TESTER** — (3, 4) ⇒ norme 5 partout ; NaN refusé ; mauvaise forme refusée ;
addition de deux champs ; interdiction d'additionner des champs de grilles différentes.

**CE QUI RESTE APPROXIMATIF** — Rien de numérique ici ; mais un champ 2D ignore la vitesse verticale w.

---

## 3. Les vortex — `SolidBodyRotation`, `RankineVortex`, `GaussianVortex`

**CE QUE NOUS CODONS** — Trois profils de vitesse tangentielle v_θ(r), convertis en (u, v).

**POURQUOI** — Ce sont des **solutions connues** : on sait exactement quelle vorticité on
doit trouver. On valide ainsi les outils numériques avant de s'en servir sur des champs inconnus.

**ÉQUATION** — Rankine :

```text
v_θ(r) = V·r/R   si r ≤ R        (cœur en rotation solide)
v_θ(r) = V·R/r   si r > R        (extérieur « potentiel », irrotationnel)

u = −v_θ · (y − y_c)/r           v = +v_θ · (x − x_c)/r
```

Pourquoi ces deux dernières formules ? Le vecteur (−y, x)/r est le vecteur unitaire
**tangent** au cercle (perpendiculaire au rayon (x, y)/r, sens antihoraire).

**ALGORITHME**
1. r = distance de chaque point au centre (tableau).
2. v_θ = profil(r) (tableau), signé par `rotation` (+1 / −1).
3. v_θ / r avec protection r = 0.
4. u = −(v_θ/r)·dy, v = (v_θ/r)·dx.

**CODE** — `simulation/src/nt3d/vortex/models.py`

```python
vt_over_r = np.divide(vt, r, out=np.zeros_like(r), where=r > 0)
u = -vt_over_r * dy
v = vt_over_r * dx
```

`np.where(r <= R, inside, outside)` remplace un `if` : NumPy traite tout le tableau d'un coup
(**vectorisation** — des dizaines de fois plus rapide qu'une boucle Python).

Architecture : une classe abstraite `VortexModel` porte la conversion polaire → cartésien ;
chaque sous-classe ne donne que son profil. Ajouter un 4ᵉ vortex = une nouvelle classe, rien
d'autre à modifier (principe **Open/Closed**).

**COMMENT TESTER** — `tests/test_vortex.py` : v_θ(0) = 0 ; maximum en R ; continuité en R ;
décroissance en 1/r ; vitesse **perpendiculaire** au rayon (u·x + v·y = 0) ; sens de rotation ;
symétrie horaire/antihoraire ; vortex décentré.

**CE QUI RESTE APPROXIMATIF** — Les vortex réels ne sont ni parfaitement circulaires, ni
stationnaires, ni isolés. Le profil de Rankine a une cassure de pente en r = R, non physique.

---

## 4. La vorticité — `VorticityCalculator`

**CE QUE NOUS CODONS** — Le calcul de ω_z, de la divergence et de la circulation sur la grille.

**POURQUOI** — La vorticité est l'outil de détection des vortex : elle mesure la rotation
**locale**, là où le vent seul ne suffit pas. Attention : du vent fort n'implique pas de la
vorticité (vent uniforme : ω = 0), et de la vorticité n'implique pas un tourbillon
(cisaillement pur u = a·y : ω = −a, sans aucune trajectoire circulaire !).

**ÉQUATION**

```text
ω_z = ∂v/∂x − ∂u/∂y
```

**ALGORITHME** — Dérivée par différence centrée :

```text
∂v/∂x (j, i) ≈ ( v[j, i+1] − v[j, i−1] ) / (2·dx)
```

Aux bords, pas de voisin d'un côté : différence décentrée (v[j, 1] − v[j, 0]) / dx.

**CODE** — `simulation/src/nt3d/numerics/vorticity.py`

```python
def vorticity(field):
    g = field.grid
    return np.gradient(field.v, g.dx, axis=1) - np.gradient(field.u, g.dy, axis=0)
```

`axis=1` = colonnes = x ; `axis=0` = lignes = y (convention de la grille).

**COMMENT TESTER** — `tests/test_vorticity.py` :

| Cas | Réponse exacte | Pourquoi c'est un bon test |
|---|---|---|
| vent uniforme | ω = 0 | aucune rotation |
| rotation solide Ω | ω = 2Ω partout | champ linéaire : différences finies **exactes** |
| cisaillement u = a·y | ω = −a | vorticité sans tourbillon |
| convergence pure | ω = 0, D = −2k | prépare le MVP 0.2 |
| Rankine | 2V/R dans le cœur, ≈ 0 dehors | cas « réel » avec discontinuité |
| gaussien à 32, 64, 128 | erreur ÷ ~4 quand dx ÷ 2 | **preuve de l'ordre 2** |
| circulation Rankine | 2πRV | théorème de Stokes |

**CE QUI RESTE APPROXIMATIF**
- Erreur de troncature O(dx²) à l'intérieur, O(dx) aux bords.
- La cassure de Rankine produit une valeur intermédiaire (≈ 0,30 s⁻¹) sur l'anneau r ≈ R et une petite
  vorticité négative parasite (≈ −0,003 s⁻¹) juste à l'extérieur. Visible sur `radial_profiles.png`.

---

## 5. Diagnostics et garde-fou

`compute_diagnostics` compare le pic numérique au pic exact, mesure la divergence parasite
et la circulation. `check_resolution` lève une `ResolutionWarning` si le rayon du cœur
couvre moins de 4 cellules : essaie `python src/main.py --nx 16` pour la voir.

Leçon : **une simulation doit toujours dire à quel point elle se fait confiance.**

---

## 6. Visualisation — `MatplotlibVisualizer`

| Figure | Palette | Justification |
|---|---|---|
| vitesse, lignes de courant | séquentielle (Blues) | grandeur ≥ 0 : clair = faible, foncé = fort |
| vorticité | divergente (bleu–blanc–rouge), bornes ±max | grandeur signée : blanc = 0, deux sens comparables |

`matplotlib.use("Agg")` : rendu sans fenêtre, indispensable pour les tests et la CI.

---

## Exercices (à faire toi-même)

1. **Lecture** — Dans `radial_profiles.png` (Rankine), explique pourquoi un seul point de
   vorticité tombe « entre » 0,53 et 0.
2. **Expérience** — Lance `--nx 32`, `64`, `128`, `256` avec `--model gaussian`. Note
   `peak_vorticity_error_pct` dans chaque `summary.json`. Retrouves-tu l'ordre 2 ?
3. **Code** — Ajoute un 4ᵉ modèle : le vortex potentiel pur v_θ = Γ/(2πr) (attention au
   centre !). Écris d'abord ses tests (TDD), puis la classe.
4. **Physique** — Calcule à la main ω_z pour u = −k·y, v = +k·x. Quel modèle retrouves-tu ?
5. **Préparation 0.2** — Crée un `VelocityField` de convergence `u = −k·x, v = −k·y`,
   ajoute-le au Rankine avec `+`, et trace les lignes de courant. Que deviennent-elles ?
