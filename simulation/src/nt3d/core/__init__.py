"""Briques de base : configuration, grille, champs."""

from .config import SimulationConfig
from .grid import Grid2D
from .velocity_field import VelocityField

__all__ = ["SimulationConfig", "Grid2D", "VelocityField"]
