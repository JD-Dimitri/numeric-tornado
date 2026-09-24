"""Tests : calcul numérique de la vorticité et de la divergence.

Stratégie : comparer le résultat numérique à des cas dont on connaît la
réponse **exacte** (solutions analytiques).
"""

import warnings

import numpy as np
import pytest

from nt3d.analysis import ResolutionWarning, check_resolution, compute_diagnostics
from nt3d.core import Grid2D, SimulationConfig, VelocityField
from nt3d.numerics import VorticityCalculator
from nt3d.vortex import GaussianVortex, RankineVortex, SolidBodyRotation

calc = VorticityCalculator


def test_uniform_wind_has_no_vorticity(grid):
    f = VelocityField(grid, np.full(grid.shape, 10.0), np.full(grid.shape, -3.0))
    assert np.allclose(calc.vorticity(f), 0.0)
    assert np.allclose(calc.divergence(f), 0.0)


def test_solid_body_vorticity_is_exactly_two_omega(grid):
    """Champ linéaire : les différences finies sont exactes, même aux bords."""
    f = SolidBodyRotation(angular_velocity=0.05).velocity_field(grid)
    assert np.allclose(calc.vorticity(f), 0.1)


def test_linear_shear(grid):
    """u = a·y  =>  ω_z = -a   (cisaillement pur : de la vorticité sans tourbillon !)"""
    a = 0.01
    f = VelocityField(grid, a * grid.Y, grid.zeros())
    assert np.allclose(calc.vorticity(f), -a)


def test_pure_convergence_has_divergence_but_no_vorticity(grid):
    """u = -k·x, v = -k·y  =>  D = -2k, ω_z = 0  (préfigure le MVP 0.2)."""
    k = 0.002
    f = VelocityField(grid, -k * grid.X, -k * grid.Y)
    assert np.allclose(calc.divergence(f), -2 * k)
    assert np.allclose(calc.vorticity(f), 0.0)


def test_sign_follows_rotation(grid):
    ccw = RankineVortex(40.0, 150.0, rotation=1).velocity_field(grid)
    cw = RankineVortex(40.0, 150.0, rotation=-1).velocity_field(grid)
    j = i = grid.nx // 2
    assert calc.vorticity(ccw)[j, i] > 0
    assert calc.vorticity(cw)[j, i] < 0


def test_rankine_core_vorticity_matches_exact(grid):
    vortex = RankineVortex(40.0, 150.0)
    w = calc.vorticity(vortex.velocity_field(grid))
    r = grid.radius_from()
    deep_core = r < 150.0 - 2 * grid.dx
    far_field = (r > 150.0 + 2 * grid.dx) & (r < 800.0)
    peak = 2 * 40.0 / 150.0
    # Cœur : champ linéaire -> différences centrées exactes.
    assert np.allclose(w[deep_core], peak, rtol=1e-6)
    # Extérieur : v ∝ 1/r n'est pas linéaire -> erreur de troncature O(dx²),
    # quelques 1e-3 s⁻¹ près du cœur. On tolère 1 % du pic.
    assert np.allclose(w[far_field], 0.0, atol=0.01 * peak)


def test_gaussian_vorticity_converges_with_resolution():
    """Erreur d'ordre 2 : diviser dx par 2 divise l'erreur par ~4."""
    vortex = GaussianVortex(circulation=50000.0, core_radius=150.0)
    errors = []
    for n in (32, 64, 128):
        g = Grid2D(SimulationConfig(nx=n, ny=n))
        w = calc.vorticity(vortex.velocity_field(g))
        exact = vortex.analytical_vorticity(g.radius_from())
        interior = (slice(2, -2), slice(2, -2))
        errors.append(np.abs(w - exact)[interior].max())
    assert errors[0] > errors[1] > errors[2]
    assert errors[1] / errors[2] > 3.0


def test_circulation_equals_stokes_theorem(grid):
    """Γ = ∬ω dA = 2π·R·V pour un Rankine (tout l'intérieur du cercle de rayon > R)."""
    vortex = RankineVortex(40.0, 150.0)
    f = vortex.velocity_field(grid)
    w = calc.vorticity(f)
    gamma = calc.circulation(w, f, grid.radius_from() < 600.0)
    assert gamma == pytest.approx(2 * np.pi * 150.0 * 40.0, rel=0.02)


def test_resolution_guard_warns_on_undersampled_vortex():
    coarse = Grid2D(SimulationConfig(nx=16, ny=16))  # dx = 125 m
    with pytest.warns(ResolutionWarning):
        check_resolution(coarse, RankineVortex(40.0, 150.0))


def test_resolution_guard_is_silent_when_resolved(grid):
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        assert check_resolution(grid, RankineVortex(40.0, 150.0)) > 4


def test_diagnostics(grid):
    vortex = GaussianVortex(circulation=50000.0, core_radius=150.0)
    f = vortex.velocity_field(grid)
    d = compute_diagnostics(f, calc.vorticity(f), vortex)
    assert d.peak_vorticity_error_pct < 2.0
    assert d.max_abs_divergence_s < 1e-2 * d.exact_peak_vorticity_s
    assert set(d.to_dict()) >= {"max_speed_ms", "max_vorticity_s", "circulation_m2s"}
