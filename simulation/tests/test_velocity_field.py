"""Tests : champ de vitesse."""

import numpy as np
import pytest

from nt3d.core import Grid2D, SimulationConfig, VelocityField


def test_zeros_field_has_no_speed(grid):
    f = VelocityField.zeros(grid)
    assert f.max_speed() == 0.0


def test_speed_is_euclidean_norm(grid):
    f = VelocityField(grid, np.full(grid.shape, 3.0), np.full(grid.shape, 4.0))
    assert np.allclose(f.speed(), 5.0)


def test_rejects_wrong_shape(grid):
    with pytest.raises(ValueError, match="forme"):
        VelocityField(grid, np.zeros((3, 3)), grid.zeros())


def test_rejects_nan(grid):
    u = grid.zeros()
    u[0, 0] = np.nan
    with pytest.raises(ValueError, match="NaN"):
        VelocityField(grid, u, grid.zeros())


def test_superposition(grid):
    a = VelocityField(grid, np.ones(grid.shape), grid.zeros())
    b = VelocityField(grid, grid.zeros(), np.ones(grid.shape))
    c = a + b
    assert np.allclose(c.u, 1.0) and np.allclose(c.v, 1.0)


def test_cannot_add_fields_on_different_grids(grid):
    other = Grid2D(SimulationConfig(nx=128, ny=128))
    with pytest.raises(ValueError):
        VelocityField.zeros(grid) + VelocityField.zeros(other)
