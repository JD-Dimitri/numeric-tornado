# Glossaire

Chaque terme est expliqué à trois niveaux :

- 🎓 **Lycée** — l'intuition ;
- 💻 **DWWM** — comment ça se représente dans le code ;
- 🔬 **Scientifique** — la définition mathématique.

Marqueur ✅ : utilisé dans le code actuel (MVP 0.1).

---

### Pressure — pression
- 🎓 Force avec laquelle l'air pousse sur une surface. L'air va des hautes vers les basses pressions.
- 💻 Tableau `p[j, i]` en pascals (Pa). Au sol, environ 101 325 Pa.
- 🔬 p = F/A. Force par unité de masse : −(1/ρ)∇p. Dans un vortex intense : (1/ρ)∂p/∂r = v_θ²/r (équilibre cyclostrophique).

### Temperature — température
- 🎓 Mesure de l'agitation des molécules d'air ; l'air chaud est moins dense.
- 💻 Tableau `T[j, i]` en kelvins (K) : 20 °C = 293,15 K. Toujours en K dans les calculs.
- 🔬 Variable thermodynamique ; liée à p et ρ par l'équation d'état p = ρ R_d T.

### Density — densité (masse volumique)
- 🎓 Masse d'air dans un volume donné. Air chaud ⇒ moins dense ⇒ monte.
- 💻 Tableau `rho[j, i]` en kg/m³ (~1,2 kg/m³ au sol).
- 🔬 ρ = p / (R_d T). Conservée par ∂ρ/∂t + ∇·(ρv) = 0.

### Velocity field — champ de vitesse ✅
- 🎓 Une flèche en chaque point indiquant où va l'air et à quelle vitesse.
- 💻 Classe `VelocityField` : deux tableaux `u` (vers l'Est) et `v` (vers le Nord), en m/s, forme `(ny, nx)`.
- 🔬 v(x, y, z, t) = (u, v, w), champ vectoriel. Norme |v| = √(u² + v² + w²).

### Divergence ✅
- 🎓 L'air s'écarte d'un point (divergence) ou s'y rassemble (convergence).
- 💻 `VorticityCalculator.divergence(field)` → tableau en s⁻¹.
- 🔬 ∇·v = ∂u/∂x + ∂v/∂y (+ ∂w/∂z). Nulle pour un fluide incompressible en 3D.

### Curl — rotationnel ✅
- 🎓 Mesure la tendance d'un champ à « tourner » autour d'un point.
- 💻 En 2D, un seul nombre par cellule : `dv/dx - du/dy`.
- 🔬 ∇×v = (∂w/∂y − ∂v/∂z, ∂u/∂z − ∂w/∂x, ∂v/∂x − ∂u/∂y).

### Vorticity — vorticité ✅
- 🎓 Mesure locale de la rotation du fluide : une petite roue à aubes posée dans l'air tournerait-elle ?
- 💻 `VorticityCalculator.vorticity(field)` ; positif = antihoraire (rouge sur les cartes), négatif = horaire (bleu).
- 🔬 ω = ∇ × v ; en 2D ω_z = ∂v/∂x − ∂u/∂y. Vaut 2 × la vitesse angulaire locale. Unité : s⁻¹.

### Circulation ✅
- 🎓 Quantité totale de rotation contenue dans une zone.
- 💻 `VorticityCalculator.circulation(w, field, mask)` : somme de ω × surface des cellules.
- 🔬 Γ = ∮ v·dl = ∬ ω_z dA (théorème de Stokes). Unité : m²/s. Rankine : Γ = 2πRV.

### Convergence
- 🎓 L'air arrive de partout vers un même endroit (et doit alors monter).
- 💻 Divergence négative ; au MVP 0.2 : champ radial `u = -k·x, v = -k·y`.
- 🔬 −∇·v > 0. Par conservation du moment cinétique, la convergence **resserre et accélère** un vortex (patineur qui ramène les bras).

### Shear — cisaillement
- 🎓 Le vent change de vitesse ou de direction avec l'altitude.
- 💻 Profil `u(z)`, `v(z)` (MVP 0.5) ; en 2D, `u = a·y` est un cisaillement pur (testé : ω_z = −a).
- 🔬 ∂v_h/∂z. Crée de la vorticité **horizontale** (ω_y = ∂u/∂z), qui peut être inclinée vers la verticale par un courant ascendant.

### Buoyancy — flottabilité
- 🎓 Poussée d'Archimède : une bulle d'air plus chaude que son environnement monte.
- 💻 `B = g * (T - T_env) / T_env` puis `w += B * dt` (MVP 0.4).
- 🔬 Accélération verticale B ≈ g (θ' / θ₀) dans l'approximation de Boussinesq. Unité : m/s².

### Advection
- 🎓 Le vent transporte tout avec lui : chaleur, humidité, rotation.
- 💻 Déplacer les valeurs d'une grille selon (u, v, w) ; méthode semi-lagrangienne prévue (MVP 0.4).
- 🔬 Terme (v·∇)f dans Df/Dt = ∂f/∂t + (v·∇)f.

### Diffusion
- 🎓 Les différences s'estompent avec le temps (comme une goutte d'encre dans l'eau).
- 💻 Chaque cellule se rapproche de la moyenne de ses voisines.
- 🔬 ∂f/∂t = ν∇²f. ν : viscosité cinématique (m²/s). Le vortex gaussien est la solution exacte d'un vortex qui diffuse.

### Turbulence
- 🎓 Mouvements désordonnés, tourbillons de toutes tailles.
- 💻 Impossible à résoudre entièrement : on la **modélise** par une diffusion augmentée (viscosité turbulente).
- 🔬 Cascade d'énergie de Kolmogorov ; les échelles plus petites que dx sont « sous-maille » et paramétrées (LES, modèles de fermeture).

### Humidity — humidité
- 🎓 Quantité de vapeur d'eau dans l'air.
- 💻 `q_v[j, i]` en kg d'eau / kg d'air (MVP 0.6).
- 🔬 Humidité spécifique q_v ; humidité relative HR = q_v / q_sat(T, p).

### Condensation
- 🎓 Quand l'air se refroidit trop, la vapeur devient gouttelettes : un nuage apparaît et libère de la chaleur.
- 💻 `if q_v > q_sat: excès -> eau nuageuse ; T += L_v/c_p * excès` (MVP 0.6).
- 🔬 Ajustement à saturation ; chaleur latente L_v ≈ 2,5 × 10⁶ J/kg.

### CAPE
- 🎓 « Carburant » d'un orage : énergie disponible pour une bulle d'air qui monte.
- 💻 Intégrale numérique de la flottabilité positive sur la verticale (futur diagnostic).
- 🔬 CAPE = ∫_{LFC}^{EL} g (T_v,parcelle − T_v,env)/T_v,env dz. Unité : J/kg.

### CIN
- 🎓 « Couvercle » qui empêche la bulle d'air de démarrer son ascension.
- 💻 Même intégrale que la CAPE, sur la zone où la flottabilité est négative.
- 🔬 CIN = −∫_{sol}^{LFC} g (T_v,parcelle − T_v,env)/T_v,env dz. Unité : J/kg.

### Mesocyclone — mésocyclone
- 🎓 Grande colonne d'air en rotation (quelques km) au cœur de certains orages.
- 💻 Futur : zone de ω_z élevée coïncidant avec un courant ascendant fort (détection automatique).
- 🔬 Courant ascendant en rotation, diamètre 2–10 km, ω_z ~ 10⁻² s⁻¹, souvent issu de l'inclinaison de la vorticité horizontale du cisaillement.

### Tornado vortex — vortex tornadique
- 🎓 Colonne d'air qui tourne très vite, étroite, en contact avec le sol.
- 💻 Dans NT3D : un vortex **numérique** intense et concentré (rayon ~100 m, ω_z ~ 10⁻¹ à 1 s⁻¹). Notre vortex de Rankine par défaut en est un modèle d'école.
- 🔬 Vortex quasi cyclostrophique à forte vorticité verticale, souvent modélisé par Rankine ou Burgers-Rott. Sa formation (tornadogenèse) reste un sujet de recherche ouvert.

### Termes numériques

| Terme | Définition courte |
|---|---|
| Grille / maille | découpage de l'espace en cellules ; dx = taille d'une cellule ✅ |
| Différence finie | dérivée approchée par (f[i+1] − f[i−1]) / (2 dx) ✅ |
| Ordre d'un schéma | vitesse à laquelle l'erreur diminue : ordre 2 ⇒ dx / 2 donne erreur / 4 ✅ |
| Résolution | nombre de cellules par structure étudiée (≥ 4 par rayon de cœur conseillé) ✅ |
| CFL | \|v\| dt / dx : fraction de cellule parcourue en un pas de temps ; doit rester < 1 |
| Cinématique / dynamique | champ imposé par une formule / champ calculé par les équations du mouvement |
