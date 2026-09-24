"""Configuration pytest partagée.

Ajoute ``simulation/src`` au chemin d'import pour que ``import nt3d`` fonctionne
sans installation (redondant avec ``pythonpath`` de pyproject.toml, mais
garantit que les tests marchent aussi avec d'anciennes versions de pytest).
"""

import sys
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parents[1] / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from nt3d.core import Grid2D, SimulationConfig  # noqa: E402


@pytest.fixture
def grid() -> Grid2D:
    """Grille standard 128 x 128 sur 2 km : dx = 15.625 m."""
    return Grid2D(SimulationConfig(nx=128, ny=128, lx=2000.0, ly=2000.0))
