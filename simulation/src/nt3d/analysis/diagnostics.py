"""Diagnostics : chiffres-clés d'un champ + garde-fous de résolution.

Ce module est l'embryon de « l'analyse automatique » (spécification §20).
Il ne fait qu'**observer** ; il ne modifie jamais les champs.
"""

from __future__ import annotations

import warnings
from dataclasses import asdict, dataclass

import numpy as np

from ..core.grid import Grid2D
from ..core.velocity_field import VelocityField
from ..numerics.vorticity import VorticityCalculator
from ..vortex.models import VortexModel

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
