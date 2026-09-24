"""Champ de vitesse horizontal 2D : v(x, y) = (u, v)."""

from __future__ import annotations

import numpy as np

from .grid import Grid2D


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
