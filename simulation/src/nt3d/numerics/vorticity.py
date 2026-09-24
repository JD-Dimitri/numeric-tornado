"""Calcul numérique de la vorticité (et de la divergence).

Vorticité verticale 2D :   ω_z = ∂v/∂x - ∂u/∂y     (s⁻¹)
Divergence horizontale :   D   = ∂u/∂x + ∂v/∂y     (s⁻¹)

Discrétisation : différences finies via ``numpy.gradient`` :

- intérieur du domaine : différence **centrée** d'ordre 2
      ∂f/∂x (i) ≈ (f[i+1] - f[i-1]) / (2·dx)
- bords : différence **décentrée** d'ordre 1
      ∂f/∂x (0) ≈ (f[1] - f[0]) / dx

Rappel de la convention de forme (ny, nx) : l'axe 0 est y, l'axe 1 est x.
"""

from __future__ import annotations

import numpy as np

from ..core.velocity_field import VelocityField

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
