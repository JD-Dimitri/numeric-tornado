"""Tests : configuration et grille 2D."""

import numpy as np
import pytest

from nt3d.core import Grid2D, SimulationConfig


class TestSimulationConfig:
    def test_default_values_are_valid(self):
        cfg = SimulationConfig()
        assert cfg.nx == 128 and cfg.lx == 2000.0

    @pytest.mark.parametrize("nx", [0, 4, 7, 5000])
    def test_rejects_out_of_range_resolution(self, nx):
        with pytest.raises(ValueError):
            SimulationConfig(nx=nx)

    def test_rejects_non_integer_resolution(self):
        with pytest.raises(TypeError):
            SimulationConfig(nx=64.0)

    @pytest.mark.parametrize("lx", [0.0, -10.0])
    def test_rejects_non_positive_size(self, lx):
        with pytest.raises(ValueError):
            SimulationConfig(lx=lx)

    def test_is_immutable(self):
        cfg = SimulationConfig()
        with pytest.raises(AttributeError):
            cfg.nx = 12

    def test_to_dict_is_json_ready(self):
        assert SimulationConfig(nx=32, ny=16).to_dict() == {
            "nx": 32, "ny": 16, "lx": 2000.0, "ly": 2000.0
        }


class TestGrid2D:
    def test_spacing(self, grid):
        assert grid.dx == pytest.approx(2000.0 / 128)
        assert grid.dy == pytest.approx(2000.0 / 128)

    def test_shape_convention_is_ny_nx(self):
        g = Grid2D(SimulationConfig(nx=32, ny=16))
        assert g.shape == (16, 32)
        assert g.X.shape == (16, 32) and g.Y.shape == (16, 32)
        assert g.zeros().shape == (16, 32)

    def test_x_varies_along_columns_y_along_rows(self, grid):
        # field[j, i] -> x dépend de i (colonne), y dépend de j (ligne)
        assert np.all(np.diff(grid.X[0, :]) > 0)
        assert np.all(grid.X[:, 5] == grid.X[0, 5])
        assert np.all(np.diff(grid.Y[:, 0]) > 0)

    def test_cell_centers_are_symmetric_about_origin(self, grid):
        assert grid.x[0] == pytest.approx(-grid.x[-1])
        assert grid.x[0] == pytest.approx(-1000.0 + grid.dx / 2)
        assert grid.x.mean() == pytest.approx(0.0, abs=1e-9)

    def test_no_point_exactly_at_origin_for_even_n(self, grid):
        assert grid.radius_from(0.0, 0.0).min() > 0

    def test_radius_from_center(self, grid):
        r = grid.radius_from(100.0, -50.0)
        j, i = 10, 20
        assert r[j, i] == pytest.approx(np.hypot(grid.x[i] - 100.0, grid.y[j] + 50.0))

    def test_memory_estimate(self):
        g = Grid2D(SimulationConfig(nx=64, ny=64))
        assert g.memory_bytes_per_field() == 64 * 64 * 8 == g.zeros().nbytes
