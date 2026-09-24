"""Modèles analytiques de vortex axisymétriques.

Un vortex axisymétrique est entièrement décrit par son profil de vitesse
tangentielle v_θ(r) : la vitesse ne dépend que de la distance r au centre,
et elle est perpendiculaire au rayon.

Passage polaire -> cartésien (point (x, y), centre (xc, yc), r = distance) :

    u = -v_θ(r) · (y - yc) / r
    v = +v_θ(r) · (x - xc) / r

Convention de signe : ``rotation=+1`` = sens antihoraire, vorticité positive
(sens *cyclonique* dans l'hémisphère Nord). ``rotation=-1`` = sens horaire.

Chaque modèle fournit aussi sa vorticité **exacte** ω_z(r) = (1/r)·d(r·v_θ)/dr.
Elle sert de référence pour vérifier le calcul numérique (tests).
"""

from __future__ import annotations

from abc import ABC, abstractmethod

import numpy as np

from ..core.grid import Grid2D
from ..core.velocity_field import VelocityField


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
