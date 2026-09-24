"""Grille cartésienne 2D à cellules centrées.

Convention (importante, à retenir pour tout le projet) :

- Les tableaux ont la forme ``(ny, nx)`` : **ligne = y, colonne = x**.
  C'est la convention de NumPy (``meshgrid(indexing="xy")``) et de Matplotlib
  (``imshow``, ``quiver``, ``streamplot``). Donc ``field[j, i]`` = valeur au point (x_i, y_j).
- Le domaine est centré sur (0, 0) : x ∈ [-lx/2, +lx/2], y ∈ [-ly/2, +ly/2].
- Les points sont au **centre** des cellules : x_i = -lx/2 + (i + 1/2)·dx.
  Avec nx pair, aucun point ne tombe exactement sur l'origine, ce qui évite
  une division par zéro au centre d'un vortex.
"""

from __future__ import annotations

import numpy as np

from .config import SimulationConfig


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
