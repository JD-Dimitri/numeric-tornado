"""Tests : modèles de vortex analytiques."""

import numpy as np
import pytest

from nt3d.vortex import GaussianVortex, RankineVortex, SolidBodyRotation, build_vortex


class TestRankineProfile:
    v = RankineVortex(max_velocity=40.0, radius=150.0)

    def test_zero_at_center(self):
        assert self.v.tangential_velocity(0.0) == 0.0

    def test_maximum_at_radius(self):
        assert self.v.tangential_velocity(150.0) == pytest.approx(40.0)
        r = np.linspace(0, 2000, 4001)
        assert r[np.argmax(self.v.tangential_velocity(r))] == pytest.approx(150.0)

    def test_linear_inside_core(self):
        assert self.v.tangential_velocity(75.0) == pytest.approx(20.0)

    def test_decays_as_one_over_r_outside(self):
        assert self.v.tangential_velocity(300.0) == pytest.approx(20.0)
        assert self.v.tangential_velocity(600.0) == pytest.approx(10.0)

    def test_continuous_at_radius(self):
        eps = 1e-6
        left = self.v.tangential_velocity(150.0 - eps)
        right = self.v.tangential_velocity(150.0 + eps)
        assert left == pytest.approx(right, rel=1e-6)

    def test_exact_vorticity(self):
        assert self.v.analytical_vorticity(10.0) == pytest.approx(2 * 40 / 150)
        assert self.v.analytical_vorticity(500.0) == 0.0


class TestOtherProfiles:
    def test_solid_body_is_linear(self):
        v = SolidBodyRotation(angular_velocity=0.1)
        assert v.tangential_velocity(200.0) == pytest.approx(20.0)
        assert v.analytical_vorticity(123.0) == pytest.approx(0.2)

    def test_gaussian_is_finite_and_zero_at_center(self):
        v = GaussianVortex(circulation=50000.0, core_radius=100.0)
        r = np.array([0.0, 1e-9, 50.0, 100.0, 1e4])
        vt = v.tangential_velocity(r)
        assert np.all(np.isfinite(vt))
        assert vt[0] == 0.0

    def test_gaussian_far_field_is_potential_vortex(self):
        # Loin du cœur : v_θ -> Γ / (2π r)
        v = GaussianVortex(circulation=50000.0, core_radius=100.0)
        r = 2000.0
        assert v.tangential_velocity(r) == pytest.approx(50000.0 / (2 * np.pi * r), rel=1e-9)


@pytest.mark.parametrize("model", ["solid_body", "rankine", "gaussian"])
def test_factory_gives_comparable_models(model):
    """Tous les modèles de la fabrique donnent ~V_max au rayon R."""
    v = build_vortex(model, max_velocity=40.0, radius=150.0)
    assert v.tangential_velocity(150.0) == pytest.approx(40.0, rel=1e-3)


def test_factory_rejects_unknown_model():
    with pytest.raises(ValueError, match="inconnu"):
        build_vortex("tornado", 40.0, 150.0)


@pytest.mark.parametrize("kwargs", [
    dict(max_velocity=-1.0, radius=100.0),
    dict(max_velocity=10.0, radius=0.0),
    dict(max_velocity=10.0, radius=100.0, rotation=2),
])
def test_rankine_rejects_invalid_parameters(kwargs):
    with pytest.raises(ValueError):
        RankineVortex(**kwargs)


class TestVortexOnGrid:
    def test_velocity_is_tangential(self, grid):
        """v · r = 0 : la vitesse est perpendiculaire au rayon (pas de composante radiale)."""
        f = RankineVortex(40.0, 150.0).velocity_field(grid)
        radial = f.u * grid.X + f.v * grid.Y
        assert np.allclose(radial, 0.0, atol=1e-9)

    def test_speed_matches_profile(self, grid):
        vortex = RankineVortex(40.0, 150.0)
        f = vortex.velocity_field(grid)
        expected = np.abs(vortex.tangential_velocity(grid.radius_from()))
        assert np.allclose(f.speed(), expected)

    def test_counterclockwise_direction(self, grid):
        """rotation=+1 : à l'Est du centre, le vent souffle vers le Nord (v > 0)."""
        f = RankineVortex(40.0, 150.0, rotation=1).velocity_field(grid)
        j = grid.ny // 2
        i_east = np.argmin(np.abs(grid.x - 150.0))
        assert f.v[j, i_east] > 0

    def test_clockwise_is_mirror(self, grid):
        ccw = RankineVortex(40.0, 150.0, rotation=1).velocity_field(grid)
        cw = RankineVortex(40.0, 150.0, rotation=-1).velocity_field(grid)
        assert np.allclose(cw.u, -ccw.u) and np.allclose(cw.v, -ccw.v)

    def test_off_center_vortex(self, grid):
        f = RankineVortex(40.0, 150.0, xc=300.0, yc=-200.0).velocity_field(grid)
        j, i = np.unravel_index(np.argmin(f.speed()), grid.shape)
        assert abs(grid.x[i] - 300.0) <= grid.dx
        assert abs(grid.y[j] + 200.0) <= grid.dy
