#!/usr/bin/env python3
"""NT3D — DWWM NUMERIC TORNADO 3D PROJECT — version standalone (MVP 0.1)

Interactive Atmospheric Vortex Simulation Laboratory.
Simulation numérique pédagogique uniquement.

Un seul fichier, aucune installation de projet : il suffit de Python >= 3.10,
NumPy et Matplotlib.

    pip install numpy matplotlib

    python nt3d_standalone.py                       # vortex de Rankine, 128 x 128
    python nt3d_standalone.py --model gaussian      # vortex gaussien (Lamb-Oseen)
    python nt3d_standalone.py --model solid_body    # rotation solide
    python nt3d_standalone.py --nx 256 --vmax 60 --radius 100 --rotation -1
    python nt3d_standalone.py --output-dir resultats
    python nt3d_standalone.py --self-test           # vérifications intégrées (sans pytest)
    python nt3d_standalone.py --help

Sorties : velocity_field.png, vorticity_field.png, streamlines.png,
radial_profiles.png, summary.json (dans ./outputs par défaut).

Ce fichier regroupe, dans l'ordre, les modules du package `nt3d` :
core/config -> core/grid -> core/velocity_field -> vortex/models
-> numerics/vorticity -> analysis/diagnostics -> visualization -> main.
Il est généré à partir du dépôt : en cas de modification, c'est le dépôt qui fait foi.
"""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
import time
import warnings
from abc import ABC, abstractmethod
from dataclasses import asdict, dataclass
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # rendu sans fenêtre : fonctionne partout (serveur, CI, Windows, macOS).
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

__version__ = "0.1.0"


# ============================================================================
# core/config.py
# ============================================================================

# Configuration de simulation (MVP 0.1).
#
# Un seul objet regroupe tous les paramètres d'entrée. Avantages :
# - une simulation est entièrement décrite par sa configuration (reproductibilité) ;
# - la validation est faite une seule fois, ici, et non dans chaque module ;
# - plus tard, cette configuration sera sérialisée en JSON (système d'expériences)
#   et validée côté API (FastAPI / Pydantic).
#
# Unités SI partout : mètres, secondes, m/s.
#: En dessous de ce nombre de cellules, un gradient numérique n'a plus de sens.
MIN_CELLS = 8
#: Garde-fou mémoire : au-delà, on refuse (un 4096 x 4096 en float64 ≈ 134 Mo par champ).
MAX_CELLS = 4096


@dataclass(frozen=True)
class SimulationConfig:
    """Paramètres d'une simulation 2D.

    Attributes:
        nx, ny: nombre de cellules selon x et y.
        lx, ly: taille du domaine en mètres.
    """

    nx: int = 128
    ny: int = 128
    lx: float = 2000.0
    ly: float = 2000.0

    def __post_init__(self) -> None:
        for name in ("nx", "ny"):
            value = getattr(self, name)
            if not isinstance(value, int) or isinstance(value, bool):
                raise TypeError(f"{name} doit être un entier, reçu {value!r}")
            if not MIN_CELLS <= value <= MAX_CELLS:
                raise ValueError(
                    f"{name}={value} hors limites [{MIN_CELLS}, {MAX_CELLS}]"
                )
        for name in ("lx", "ly"):
            value = getattr(self, name)
            if not value > 0:
                raise ValueError(f"{name} doit être strictement positif, reçu {value}")

    def to_dict(self) -> dict:
        """Représentation JSON-compatible (future sauvegarde d'expérience)."""
        return asdict(self)


# ============================================================================
# core/grid.py
# ============================================================================

# Grille cartésienne 2D à cellules centrées.
#
# Convention (importante, à retenir pour tout le projet) :
#
# - Les tableaux ont la forme ``(ny, nx)`` : **ligne = y, colonne = x**.
#   C'est la convention de NumPy (``meshgrid(indexing="xy")``) et de Matplotlib
#   (``imshow``, ``quiver``, ``streamplot``). Donc ``field[j, i]`` = valeur au point (x_i, y_j).
# - Le domaine est centré sur (0, 0) : x ∈ [-lx/2, +lx/2], y ∈ [-ly/2, +ly/2].
# - Les points sont au **centre** des cellules : x_i = -lx/2 + (i + 1/2)·dx.
#   Avec nx pair, aucun point ne tombe exactement sur l'origine, ce qui évite
#   une division par zéro au centre d'un vortex.
class Grid2D:
    """Domaine discret Nx x Ny.

    La grille ne contient **aucune** donnée physique : elle ne connaît que la
    géométrie (Separation of Concerns). Les champs (vitesse, pression…)
    sont stockés ailleurs et *utilisent* la grille.
    """

    def __init__(self, config: SimulationConfig) -> None:
        self.config = config
        self.nx = config.nx
        self.ny = config.ny
        self.lx = config.lx
        self.ly = config.ly

        self.dx = self.lx / self.nx
        self.dy = self.ly / self.ny

        # Coordonnées 1D des centres de cellules.
        self.x = -self.lx / 2 + (np.arange(self.nx) + 0.5) * self.dx
        self.y = -self.ly / 2 + (np.arange(self.ny) + 0.5) * self.dy

        # Coordonnées 2D, forme (ny, nx).
        self.X, self.Y = np.meshgrid(self.x, self.y, indexing="xy")

    @property
    def shape(self) -> tuple[int, int]:
        """Forme des tableaux de champs : (ny, nx)."""
        return (self.ny, self.nx)

    @property
    def extent(self) -> tuple[float, float, float, float]:
        """Bornes (xmin, xmax, ymin, ymax) pour Matplotlib ``imshow``."""
        return (-self.lx / 2, self.lx / 2, -self.ly / 2, self.ly / 2)

    def zeros(self) -> np.ndarray:
        """Champ scalaire nul de la bonne forme."""
        return np.zeros(self.shape, dtype=np.float64)

    def radius_from(self, xc: float = 0.0, yc: float = 0.0) -> np.ndarray:
        """Distance r de chaque point au centre (xc, yc), en mètres."""
        return np.hypot(self.X - xc, self.Y - yc)

    def memory_bytes_per_field(self) -> int:
        """Mémoire d'un champ scalaire float64 (8 octets par cellule)."""
        return self.nx * self.ny * 8

    def __repr__(self) -> str:
        return (
            f"Grid2D(nx={self.nx}, ny={self.ny}, lx={self.lx} m, ly={self.ly} m, "
            f"dx={self.dx:.2f} m, dy={self.dy:.2f} m)"
        )


# ============================================================================
# core/velocity_field.py
# ============================================================================

# Champ de vitesse horizontal 2D : v(x, y) = (u, v).
class VelocityField:
    """Deux tableaux (u, v) posés sur une grille.

    - ``u`` : composante selon x (vers l'Est), en m/s ;
    - ``v`` : composante selon y (vers le Nord), en m/s.

    Les champs de vitesse s'additionnent (superposition) : c'est ce qui
    permettra au MVP 0.2 d'écrire ``vortex + convergence``.
    """

    def __init__(self, grid: Grid2D, u: np.ndarray, v: np.ndarray) -> None:
        u = np.asarray(u, dtype=np.float64)
        v = np.asarray(v, dtype=np.float64)
        for name, arr in (("u", u), ("v", v)):
            if arr.shape != grid.shape:
                raise ValueError(
                    f"{name} a la forme {arr.shape}, attendu {grid.shape} (ny, nx)"
                )
            if not np.all(np.isfinite(arr)):
                raise ValueError(f"{name} contient des NaN ou des infinis")
        self.grid = grid
        self.u = u
        self.v = v

    @classmethod
    def zeros(cls, grid: Grid2D) -> "VelocityField":
        """Air au repos."""
        return cls(grid, grid.zeros(), grid.zeros())

    def speed(self) -> np.ndarray:
        """Norme |v| = sqrt(u² + v²) en chaque point, en m/s."""
        return np.hypot(self.u, self.v)

    def max_speed(self) -> float:
        return float(self.speed().max())

    def __add__(self, other: "VelocityField") -> "VelocityField":
        if other.grid is not self.grid:
            raise ValueError("Impossible d'additionner deux champs sur des grilles différentes")
        return VelocityField(self.grid, self.u + other.u, self.v + other.v)

    def __repr__(self) -> str:
        return f"VelocityField(shape={self.grid.shape}, max_speed={self.max_speed():.2f} m/s)"


# ============================================================================
# vortex/models.py
# ============================================================================

# Modèles analytiques de vortex axisymétriques.
#
# Un vortex axisymétrique est entièrement décrit par son profil de vitesse
# tangentielle v_θ(r) : la vitesse ne dépend que de la distance r au centre,
# et elle est perpendiculaire au rayon.
#
# Passage polaire -> cartésien (point (x, y), centre (xc, yc), r = distance) :
#
#     u = -v_θ(r) · (y - yc) / r
#     v = +v_θ(r) · (x - xc) / r
#
# Convention de signe : ``rotation=+1`` = sens antihoraire, vorticité positive
# (sens *cyclonique* dans l'hémisphère Nord). ``rotation=-1`` = sens horaire.
#
# Chaque modèle fournit aussi sa vorticité **exacte** ω_z(r) = (1/r)·d(r·v_θ)/dr.
# Elle sert de référence pour vérifier le calcul numérique (tests).
class VortexModel(ABC):
    """Interface commune à tous les vortex (principe Open/Closed de SOLID :
    ajouter un modèle = ajouter une classe, sans modifier le reste du code)."""

    name: str = "vortex"

    def __init__(self, xc: float = 0.0, yc: float = 0.0, rotation: int = 1) -> None:
        if rotation not in (1, -1):
            raise ValueError("rotation doit valoir +1 (antihoraire) ou -1 (horaire)")
        self.xc = xc
        self.yc = yc
        self.rotation = rotation

    @abstractmethod
    def _profile(self, r: np.ndarray) -> np.ndarray:
        """|v_θ|(r) en m/s, sans le signe de rotation."""

    @abstractmethod
    def _vorticity_profile(self, r: np.ndarray) -> np.ndarray:
        """|ω_z|(r) exacte en s⁻¹, sans le signe de rotation."""

    @property
    @abstractmethod
    def core_radius(self) -> float:
        """Rayon caractéristique du cœur (m), utile pour les garde-fous et l'affichage."""

    def tangential_velocity(self, r: np.ndarray | float) -> np.ndarray:
        r = np.asarray(r, dtype=np.float64)
        if np.any(r < 0):
            raise ValueError("r doit être positif ou nul")
        return self.rotation * self._profile(r)

    def analytical_vorticity(self, r: np.ndarray | float) -> np.ndarray:
        r = np.asarray(r, dtype=np.float64)
        return self.rotation * self._vorticity_profile(r)

    def velocity_field(self, grid: Grid2D) -> VelocityField:
        """Évalue le vortex sur chaque point de la grille."""
        dx = grid.X - self.xc
        dy = grid.Y - self.yc
        r = np.hypot(dx, dy)
        vt = self.tangential_velocity(r)
        # v_θ / r, avec 0 au centre exact (r = 0) : la vitesse y est nulle.
        vt_over_r = np.divide(vt, r, out=np.zeros_like(r), where=r > 0)
        u = -vt_over_r * dy
        v = vt_over_r * dx
        return VelocityField(grid, u, v)


class SolidBodyRotation(VortexModel):
    """Rotation solide : tout le fluide tourne comme un disque rigide.

        v_θ(r) = Ω · r          ω_z = 2Ω (uniforme)

    Non physique à grande distance (la vitesse croît sans limite), mais c'est
    le cas le plus simple et un excellent test : la vorticité doit valoir 2Ω partout.
    """

    name = "solid_body"

    def __init__(self, angular_velocity: float, **kwargs) -> None:
        super().__init__(**kwargs)
        if angular_velocity < 0:
            raise ValueError("angular_velocity doit être >= 0 (le sens est donné par rotation)")
        self.omega = float(angular_velocity)

    @property
    def core_radius(self) -> float:
        return float("inf")

    def _profile(self, r):
        return self.omega * r

    def _vorticity_profile(self, r):
        return np.full_like(r, 2.0 * self.omega, dtype=np.float64)


class RankineVortex(VortexModel):
    """Vortex de Rankine : cœur en rotation solide + extérieur irrotationnel.

        r <= R : v_θ = V_max · r / R        ω_z = 2·V_max / R
        r >  R : v_θ = V_max · R / r        ω_z = 0

    Modèle classique d'introduction aux tourbillons atmosphériques : vitesse
    maximale au rayon R, vorticité concentrée dans le cœur.
    """

    name = "rankine"

    def __init__(self, max_velocity: float, radius: float, **kwargs) -> None:
        super().__init__(**kwargs)
        if max_velocity < 0:
            raise ValueError("max_velocity doit être >= 0")
        if radius <= 0:
            raise ValueError("radius doit être > 0")
        self.v_max = float(max_velocity)
        self.radius = float(radius)

    @property
    def core_radius(self) -> float:
        return self.radius

    def _profile(self, r):
        R = self.radius
        inside = self.v_max * r / R
        outside = self.v_max * R / np.maximum(r, R)  # max() évite r=0 dans la branche inutilisée
        return np.where(r <= R, inside, outside)

    def _vorticity_profile(self, r):
        return np.where(r <= self.radius, 2.0 * self.v_max / self.radius, 0.0)


class GaussianVortex(VortexModel):
    """Vortex gaussien (Lamb-Oseen) : la vorticité suit une gaussienne.

        ω_z(r) = Γ / (π r_c²) · exp(-r² / r_c²)
        v_θ(r) = Γ / (2π r) · (1 - exp(-r² / r_c²))

    Γ est la circulation totale (m²/s), r_c le rayon de cœur (m).
    Contrairement à Rankine, le profil est lisse (pas de cassure en r = R) :
    c'est la solution exacte d'un vortex qui diffuse par viscosité.
    Vitesse maximale ≈ 0.638 · Γ / (2π r_c), atteinte en r ≈ 1.121 · r_c.
    """

    name = "gaussian"

    def __init__(self, circulation: float, core_radius: float, **kwargs) -> None:
        super().__init__(**kwargs)
        if circulation < 0:
            raise ValueError("circulation doit être >= 0")
        if core_radius <= 0:
            raise ValueError("core_radius doit être > 0")
        self.circulation = float(circulation)
        self._rc = float(core_radius)

    @property
    def core_radius(self) -> float:
        return self._rc

    def _profile(self, r):
        rc = self._rc
        # Près de r = 0 : (1 - exp(-r²/rc²)) / r ≈ r / rc² -> on évite 0/0.
        safe_r = np.where(r > 0, r, 1.0)
        vt = self.circulation / (2 * np.pi * safe_r) * (-np.expm1(-(r**2) / rc**2))
        return np.where(r > 0, vt, 0.0)

    def _vorticity_profile(self, r):
        rc = self._rc
        return self.circulation / (np.pi * rc**2) * np.exp(-(r**2) / rc**2)


def build_vortex(model: str, max_velocity: float, radius: float, **kwargs) -> VortexModel:
    """Fabrique (Factory) : crée un vortex à partir de paramètres *comparables*.

    Les trois modèles sont réglés pour avoir la même vitesse ``max_velocity``
    au rayon ``radius`` (pour la rotation solide : v_θ(radius) = max_velocity).
    Cela permet de comparer les profils à paramètres égaux.
    """
    if model == SolidBodyRotation.name:
        return SolidBodyRotation(angular_velocity=max_velocity / radius, **kwargs)
    if model == RankineVortex.name:
        return RankineVortex(max_velocity=max_velocity, radius=radius, **kwargs)
    if model == GaussianVortex.name:
        # v_max = 0.6382 · Γ/(2π rc) en r = 1.1209 rc  =>  on inverse ces deux relations.
        rc = radius / 1.1209
        circulation = max_velocity * 2 * np.pi * rc / 0.6382
        return GaussianVortex(circulation=circulation, core_radius=rc, **kwargs)
    raise ValueError(
        f"Modèle inconnu {model!r}. Choix : solid_body, rankine, gaussian"
    )


# ============================================================================
# numerics/vorticity.py
# ============================================================================

# Calcul numérique de la vorticité (et de la divergence).
#
# Vorticité verticale 2D :   ω_z = ∂v/∂x - ∂u/∂y     (s⁻¹)
# Divergence horizontale :   D   = ∂u/∂x + ∂v/∂y     (s⁻¹)
#
# Discrétisation : différences finies via ``numpy.gradient`` :
#
# - intérieur du domaine : différence **centrée** d'ordre 2
#       ∂f/∂x (i) ≈ (f[i+1] - f[i-1]) / (2·dx)
# - bords : différence **décentrée** d'ordre 1
#       ∂f/∂x (0) ≈ (f[1] - f[0]) / dx
#
# Rappel de la convention de forme (ny, nx) : l'axe 0 est y, l'axe 1 est x.
AXIS_Y = 0
AXIS_X = 1


def _ddx(field: np.ndarray, dx: float) -> np.ndarray:
    return np.gradient(field, dx, axis=AXIS_X)


def _ddy(field: np.ndarray, dy: float) -> np.ndarray:
    return np.gradient(field, dy, axis=AXIS_Y)


class VorticityCalculator:
    """Opérateurs différentiels sur un champ de vitesse.

    Classe sans état : elle ne stocke rien, elle calcule. Plus tard, on pourra
    la remplacer par une version Numba ou GPU sans toucher au reste.
    """

    @staticmethod
    def vorticity(field: VelocityField) -> np.ndarray:
        """ω_z = ∂v/∂x - ∂u/∂y. Positif = rotation antihoraire."""
        g = field.grid
        return _ddx(field.v, g.dx) - _ddy(field.u, g.dy)

    @staticmethod
    def divergence(field: VelocityField) -> np.ndarray:
        """D = ∂u/∂x + ∂v/∂y. Négatif = convergence (l'air s'accumule)."""
        g = field.grid
        return _ddx(field.u, g.dx) + _ddy(field.v, g.dy)

    @staticmethod
    def circulation(vorticity: np.ndarray, field: VelocityField, mask: np.ndarray | None = None) -> float:
        """Circulation Γ = ∬ ω_z dA (théorème de Stokes), en m²/s.

        ``mask`` restreint l'intégrale à une zone (ex. le cœur du vortex).
        """
        g = field.grid
        w = vorticity if mask is None else np.where(mask, vorticity, 0.0)
        return float(w.sum() * g.dx * g.dy)


# ============================================================================
# analysis/diagnostics.py
# ============================================================================

# Diagnostics : chiffres-clés d'un champ + garde-fous de résolution.
#
# Ce module est l'embryon de « l'analyse automatique » (spécification §20).
# Il ne fait qu'**observer** ; il ne modifie jamais les champs.
#: Nombre minimal de cellules sur un rayon de cœur pour que la vorticité
#: calculée ait un sens. En dessous, le vortex est « sous-résolu ».
MIN_CELLS_PER_CORE_RADIUS = 4


class ResolutionWarning(UserWarning):
    """Le vortex est trop petit par rapport à la maille : résultats peu fiables."""


def check_resolution(grid: Grid2D, vortex: VortexModel) -> float:
    """Retourne le nombre de cellules par rayon de cœur et avertit s'il est trop faible."""
    cells = vortex.core_radius / max(grid.dx, grid.dy)
    if cells < MIN_CELLS_PER_CORE_RADIUS:
        warnings.warn(
            f"Vortex sous-résolu : {cells:.1f} cellule(s) par rayon de cœur "
            f"(minimum conseillé : {MIN_CELLS_PER_CORE_RADIUS}). "
            "Augmentez nx/ny ou le rayon du vortex.",
            ResolutionWarning,
            stacklevel=2,
        )
    return float(cells)


@dataclass(frozen=True)
class FieldDiagnostics:
    max_speed_ms: float
    max_vorticity_s: float
    min_vorticity_s: float
    exact_peak_vorticity_s: float
    peak_vorticity_error_pct: float
    max_abs_divergence_s: float
    circulation_m2s: float
    cells_per_core_radius: float

    def to_dict(self) -> dict:
        return asdict(self)


def compute_diagnostics(field: VelocityField, vorticity: np.ndarray,
                        vortex: VortexModel) -> FieldDiagnostics:
    grid = field.grid
    r = grid.radius_from(vortex.xc, vortex.yc)
    exact = vortex.analytical_vorticity(r)
    exact_peak = float(np.abs(exact).max())
    num_peak = float(np.abs(vorticity).max())
    error = 100.0 * abs(num_peak - exact_peak) / exact_peak if exact_peak > 0 else 0.0
    div = VorticityCalculator.divergence(field)
    # La circulation d'un vortex fini est mesurée sur un disque loin des bords.
    disk = r <= 0.4 * min(grid.lx, grid.ly)
    return FieldDiagnostics(
        max_speed_ms=field.max_speed(),
        max_vorticity_s=float(vorticity.max()),
        min_vorticity_s=float(vorticity.min()),
        exact_peak_vorticity_s=exact_peak,
        peak_vorticity_error_pct=error,
        max_abs_divergence_s=float(np.abs(div).max()),
        circulation_m2s=VorticityCalculator.circulation(vorticity, field, disk),
        cells_per_core_radius=check_resolution(grid, vortex) if np.isfinite(vortex.core_radius) else float("inf"),
    )


# ============================================================================
# visualization/matplotlib_visualizer.py
# ============================================================================

# Visualisation scientifique statique (PNG) avec Matplotlib.
#
# Choix de couleurs (règles de visualisation scientifique) :
#
# - vitesse (grandeur positive, « combien ») -> palette **séquentielle** à une teinte ;
# - vorticité (grandeur signée, « dans quel sens ») -> palette **divergente**
#   bleu / rouge avec un **blanc au zéro** et des bornes symétriques ±max,
#   pour que « pas de rotation » soit toujours blanc et que les deux sens
#   de rotation soient comparables.
SPEED_CMAP = "Blues"
VORTICITY_CMAP = "RdBu_r"
INK = "#1f2937"
MUTED = "#6b7280"


class MatplotlibVisualizer:
    """Produit les figures du MVP 0.1 dans un dossier de sortie."""

    def __init__(self, output_dir: str | Path, dpi: int = 130) -> None:
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.dpi = dpi

    # ------------------------------------------------------------------ utils
    @staticmethod
    def _km(values):
        return np.asarray(values) / 1000.0

    def _new_axes(self, field: VelocityField, title: str):
        fig, ax = plt.subplots(figsize=(7, 6))
        g = field.grid
        ax.set_xlim(self._km(-g.lx / 2), self._km(g.lx / 2))
        ax.set_ylim(self._km(-g.ly / 2), self._km(g.ly / 2))
        ax.set_aspect("equal")
        ax.set_xlabel("x (km)  →  Est", color=INK)
        ax.set_ylabel("y (km)  →  Nord", color=INK)
        ax.set_title(title, color=INK, fontsize=12, loc="left")
        ax.tick_params(colors=MUTED)
        for spine in ax.spines.values():
            spine.set_color("#d1d5db")
        return fig, ax

    def _save(self, fig, filename: str) -> Path:
        path = self.output_dir / filename
        fig.tight_layout()
        fig.savefig(path, dpi=self.dpi)
        plt.close(fig)
        return path

    def _speed_background(self, ax, field: VelocityField, label: bool = True):
        g = field.grid
        extent = tuple(self._km(g.extent))
        im = ax.imshow(field.speed(), origin="lower", extent=extent,
                       cmap=SPEED_CMAP, vmin=0.0, interpolation="bilinear")
        if label:
            cb = plt.colorbar(im, ax=ax, shrink=0.85)
            cb.set_label("|v| (m/s)", color=INK)
        return im

    # ---------------------------------------------------------------- figures
    def plot_velocity_field(self, field: VelocityField, title: str,
                            filename: str = "velocity_field.png",
                            arrows_per_side: int = 24) -> Path:
        """Vecteurs vitesse (sous-échantillonnés) sur fond de norme |v|."""
        g = field.grid
        fig, ax = self._new_axes(field, title)
        self._speed_background(ax, field)
        step_x = max(1, g.nx // arrows_per_side)
        step_y = max(1, g.ny // arrows_per_side)
        sl = (slice(step_y // 2, None, step_y), slice(step_x // 2, None, step_x))
        ax.quiver(self._km(g.X[sl]), self._km(g.Y[sl]), field.u[sl], field.v[sl],
                  color=INK, pivot="mid", width=0.0028, scale_units="xy",
                  angles="xy", scale=field.max_speed() / (self._km(g.dx) * step_x * 0.9) if field.max_speed() > 0 else None)
        return self._save(fig, filename)

    def plot_vorticity(self, field: VelocityField, vorticity: np.ndarray, title: str,
                       filename: str = "vorticity_field.png",
                       core_radius: float | None = None, center=(0.0, 0.0)) -> Path:
        """Carte de vorticité ω_z, palette divergente symétrique centrée sur 0."""
        g = field.grid
        fig, ax = self._new_axes(field, title)
        vmax = float(np.abs(vorticity).max()) or 1.0
        im = ax.imshow(vorticity, origin="lower", extent=tuple(self._km(g.extent)),
                       cmap=VORTICITY_CMAP, vmin=-vmax, vmax=vmax, interpolation="nearest")
        cb = plt.colorbar(im, ax=ax, shrink=0.85)
        cb.set_label("ω_z (s⁻¹)   rouge : antihoraire  ·  bleu : horaire", color=INK)
        if core_radius is not None and np.isfinite(core_radius):
            circle = plt.Circle(tuple(self._km(center)), self._km(core_radius), fill=False,
                                color=INK, linestyle="--", linewidth=1.0)
            ax.add_patch(circle)
            ax.annotate("rayon de vitesse max", xy=(self._km(center[0] + core_radius * 0.72),
                        self._km(center[1] + core_radius * 0.72)),
                        xytext=(self._km(center[0] + core_radius * 2.2), self._km(center[1] + core_radius * 2.6)),
                        color=INK, fontsize=9, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
        return self._save(fig, filename)

    def plot_streamlines(self, field: VelocityField, title: str,
                         filename: str = "streamlines.png") -> Path:
        """Lignes de courant (épaisseur ∝ vitesse) sur fond de |v|."""
        g = field.grid
        fig, ax = self._new_axes(field, title)
        self._speed_background(ax, field)
        speed = field.speed()
        lw = 0.4 + 1.8 * speed / speed.max() if speed.max() > 0 else 0.8
        ax.streamplot(self._km(g.x), self._km(g.y), field.u, field.v, color=INK,
                      linewidth=lw, density=1.6, arrowsize=0.9)
        return self._save(fig, filename)

    def plot_radial_profiles(self, radii: np.ndarray, vt_numeric: np.ndarray,
                             vt_exact: np.ndarray, w_numeric: np.ndarray, w_exact: np.ndarray,
                             title: str, filename: str = "radial_profiles.png") -> Path:
        """Coupe le long de l'axe x : profil numérique vs solution exacte."""
        fig, (a1, a2) = plt.subplots(2, 1, figsize=(7, 6), sharex=True)
        r_km = self._km(radii)
        for ax, num, exact, ylabel in ((a1, vt_numeric, vt_exact, "v_θ (m/s)"),
                                       (a2, w_numeric, w_exact, "ω_z (s⁻¹)")):
            ax.plot(r_km, exact, color=MUTED, linewidth=2, label="solution exacte")
            ax.plot(r_km, num, color="#2563eb", linewidth=0, marker="o", markersize=3.5,
                    label="grille (numérique)")
            ax.set_ylabel(ylabel, color=INK)
            ax.grid(color="#e5e7eb", linewidth=0.8)
            ax.tick_params(colors=MUTED)
            for s in ("top", "right"):
                ax.spines[s].set_visible(False)
        a1.legend(frameon=False)
        a1.set_title(title, color=INK, fontsize=12, loc="left")
        a2.set_xlabel("distance au centre r (km)", color=INK)
        return self._save(fig, filename)


# ============================================================================
# main.py
# ============================================================================

# NT3D — MVP 0.1 : un vortex 2D, sa vorticité, ses visualisations.
#
# Usage :
#
#     python nt3d_standalone.py
#     python nt3d_standalone.py --model gaussian --nx 256
#     python nt3d_standalone.py --model rankine --rotation -1 --output-dir outputs/clockwise
#
# Génère dans le dossier de sortie :
#     velocity_field.png, vorticity_field.png, streamlines.png, radial_profiles.png, summary.json
MODEL_LABELS = {
    "solid_body": "Rotation solide",
    "rankine": "Vortex de Rankine",
    "gaussian": "Vortex gaussien (Lamb-Oseen)",
}


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="NT3D MVP 0.1 — vortex 2D analytique")
    p.add_argument("--model", choices=list(MODEL_LABELS), default="rankine")
    p.add_argument("--nx", type=int, default=128, help="cellules selon x (et y)")
    p.add_argument("--size", type=float, default=2000.0, help="côté du domaine (m)")
    p.add_argument("--vmax", type=float, default=40.0, help="vitesse tangentielle max (m/s)")
    p.add_argument("--radius", type=float, default=150.0, help="rayon de vitesse max (m)")
    p.add_argument("--rotation", type=int, choices=(1, -1), default=1,
                   help="+1 antihoraire, -1 horaire")
    p.add_argument("--output-dir", type=Path, default=Path("outputs"))
    p.add_argument("--self-test", action="store_true",
                   help="lance les vérifications intégrées puis quitte")
    return p.parse_args(argv)


def run(args: argparse.Namespace) -> dict:
    t0 = time.perf_counter()

    # 1. Domaine
    config = SimulationConfig(nx=args.nx, ny=args.nx, lx=args.size, ly=args.size)
    grid = Grid2D(config)

    # 2. Vortex -> champ de vitesse
    vortex = build_vortex(args.model, args.vmax, args.radius, rotation=args.rotation)
    field = vortex.velocity_field(grid)

    # 3. Vorticité numérique + diagnostics (compare à la solution exacte)
    vorticity = VorticityCalculator.vorticity(field)
    diag = compute_diagnostics(field, vorticity, vortex)
    t_compute = time.perf_counter() - t0

    # 4. Figures
    label = MODEL_LABELS[args.model]
    subtitle = f"{label} · V={args.vmax:g} m/s · R={args.radius:g} m · grille {grid.nx}×{grid.ny}"
    viz = MatplotlibVisualizer(args.output_dir)
    files = [
        viz.plot_velocity_field(field, f"Champ de vitesse\n{subtitle}"),
        viz.plot_vorticity(field, vorticity, f"Vorticité ω_z = ∂v/∂x − ∂u/∂y\n{subtitle}",
                           core_radius=args.radius, center=(vortex.xc, vortex.yc)),
        viz.plot_streamlines(field, f"Lignes de courant\n{subtitle}"),
    ]
    # Coupe radiale le long de l'axe x (ligne centrale, côté x > 0).
    j = grid.ny // 2
    right = grid.x > 0
    xs, ys = grid.x[right] - vortex.xc, grid.y[j] - vortex.yc
    radii = np.hypot(xs, ys)
    # Projection sur la direction tangentielle : v_θ = (x·v − y·u) / r
    vt_numeric = (xs * field.v[j, right] - ys * field.u[j, right]) / radii
    files.append(viz.plot_radial_profiles(
        radii,
        vt_numeric=vt_numeric,
        vt_exact=vortex.tangential_velocity(radii),
        w_numeric=vorticity[j, right],
        w_exact=vortex.analytical_vorticity(radii),
        title=f"Profils radiaux : numérique vs exact\n{subtitle}",
    ))

    summary = {
        "nt3d_version": __version__,
        "model": args.model,
        "parameters": {"max_velocity_ms": args.vmax, "radius_m": args.radius,
                       "rotation": args.rotation},
        "grid": config.to_dict() | {"dx_m": grid.dx, "dy_m": grid.dy},
        "diagnostics": diag.to_dict(),
        "compute_time_s": t_compute,
        "outputs": [p.name for p in files],
    }
    summary_path = args.output_dir / "summary.json"
    summary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    return summary


def print_report(s: dict, output_dir: Path) -> None:
    d = s["diagnostics"]
    g = s["grid"]
    print("NT3D — Interactive Atmospheric Vortex Simulation Laboratory  (MVP 0.1)")
    print("-" * 70)
    print(f"Modèle               : {MODEL_LABELS[s['model']]}")
    print(f"Grille               : {g['nx']} x {g['ny']}  (dx = {g['dx_m']:.2f} m)")
    print(f"Cellules / rayon     : {d['cells_per_core_radius']:.1f}")
    print(f"Vitesse max          : {d['max_speed_ms']:.2f} m/s")
    print(f"Vorticité max/min    : {d['max_vorticity_s']:+.4f} / {d['min_vorticity_s']:+.4f} s⁻¹")
    print(f"Pic exact |ω_z|      : {d['exact_peak_vorticity_s']:.4f} s⁻¹  "
          f"(écart numérique {d['peak_vorticity_error_pct']:.2f} %)")
    print(f"Divergence max |D|   : {d['max_abs_divergence_s']:.2e} s⁻¹  (≈ 0 attendu)")
    print(f"Circulation (disque) : {d['circulation_m2s']:.0f} m²/s")
    print(f"Temps de calcul      : {s['compute_time_s'] * 1000:.1f} ms")
    print(f"Fichiers écrits dans : {output_dir.resolve()}")
    for name in s["outputs"] + ["summary.json"]:
        print(f"  - {name}")


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        summary = run(args)
    except (ValueError, TypeError) as exc:
        print(f"Erreur de configuration : {exc}", file=sys.stderr)
        return 2
    print_report(summary, args.output_dir)
    return 0


# ============================================================================
# self-test — vérifications intégrées (reprend les tests clés du dépôt)
# ============================================================================


def self_test() -> int:
    """Vérifie le moteur sur des cas à solution exacte. Retourne 0 si tout passe."""
    grid = Grid2D(SimulationConfig(nx=128, ny=128, lx=2000.0, ly=2000.0))
    calc = VorticityCalculator
    checks: list[tuple[str, bool]] = []

    def check(name: str, condition) -> None:
        checks.append((name, bool(condition)))

    # Grille
    check("grille : forme (ny, nx)", Grid2D(SimulationConfig(nx=32, ny=16)).shape == (16, 32))
    check("grille : centrée sur 0", abs(grid.x.mean()) < 1e-9)
    check("grille : aucun point à r = 0", grid.radius_from().min() > 0)
    try:
        SimulationConfig(nx=4)
        check("config : nx = 4 refusé", False)
    except ValueError:
        check("config : nx = 4 refusé", True)

    # Vortex
    rk = RankineVortex(40.0, 150.0)
    check("Rankine : v(0) = 0", rk.tangential_velocity(0.0) == 0.0)
    check("Rankine : v(R) = V", np.isclose(rk.tangential_velocity(150.0), 40.0))
    check("Rankine : v(2R) = V/2", np.isclose(rk.tangential_velocity(300.0), 20.0))
    f = rk.velocity_field(grid)
    check("vitesse perpendiculaire au rayon", np.allclose(f.u * grid.X + f.v * grid.Y, 0.0, atol=1e-9))
    for model in ("solid_body", "rankine", "gaussian"):
        v = build_vortex(model, 40.0, 150.0)
        check(f"fabrique {model} : v(R) ≈ V", np.isclose(v.tangential_velocity(150.0), 40.0, rtol=1e-3))

    # Vorticité
    sb = SolidBodyRotation(angular_velocity=0.05).velocity_field(grid)
    check("rotation solide : ω = 2Ω partout", np.allclose(calc.vorticity(sb), 0.1))
    shear = VelocityField(grid, 0.01 * grid.Y, grid.zeros())
    check("cisaillement u = a·y : ω = -a", np.allclose(calc.vorticity(shear), -0.01))
    conv = VelocityField(grid, -0.002 * grid.X, -0.002 * grid.Y)
    check("convergence : D = -2k, ω = 0",
          np.allclose(calc.divergence(conv), -0.004) and np.allclose(calc.vorticity(conv), 0.0))
    w = calc.vorticity(f)
    r = grid.radius_from()
    check("Rankine : ω = 2V/R dans le cœur", np.allclose(w[r < 150 - 2 * grid.dx], 80 / 150))
    gamma = calc.circulation(w, f, r < 600.0)
    check("circulation = 2πRV (Stokes)", np.isclose(gamma, 2 * np.pi * 150 * 40, rtol=0.02))
    cw = RankineVortex(40.0, 150.0, rotation=-1).velocity_field(grid)
    check("sens horaire : ω < 0 au centre", calc.vorticity(cw)[64, 64] < 0)

    # Ordre 2 : dx / 2 => erreur / ~4
    gv = GaussianVortex(circulation=50000.0, core_radius=150.0)
    errors = []
    for n in (32, 64, 128):
        g = Grid2D(SimulationConfig(nx=n, ny=n))
        err = np.abs(calc.vorticity(gv.velocity_field(g)) - gv.analytical_vorticity(g.radius_from()))
        errors.append(err[2:-2, 2:-2].max())
    check(f"convergence d'ordre 2 (ratio {errors[1] / errors[2]:.2f})", errors[1] / errors[2] > 3.0)

    # Garde-fou de résolution
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        check_resolution(Grid2D(SimulationConfig(nx=16, ny=16)), rk)
    check("garde-fou : vortex sous-résolu signalé",
          any(issubclass(c.category, ResolutionWarning) for c in caught))

    # Bout en bout
    with tempfile.TemporaryDirectory() as tmp:
        summary = run(parse_args(["--nx", "64", "--output-dir", tmp]))
        names = {p.name for p in Path(tmp).iterdir()}
        expected = {"velocity_field.png", "vorticity_field.png", "streamlines.png",
                    "radial_profiles.png", "summary.json"}
        check("bout en bout : 5 fichiers générés", expected <= names)
        check("bout en bout : summary.json cohérent", summary["grid"]["nx"] == 64)

    failed = 0
    for name, ok in checks:
        print(f"  [{'OK' if ok else 'ÉCHEC'}] {name}")
        failed += not ok
    print(f"\n{len(checks) - failed}/{len(checks)} vérifications réussies.")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    if "--self-test" in sys.argv[1:]:
        raise SystemExit(self_test())
    raise SystemExit(main())
