"""Analyse des résultats (diagnostics, garde-fous)."""

from .diagnostics import (
    FieldDiagnostics,
    ResolutionWarning,
    check_resolution,
    compute_diagnostics,
)

__all__ = ["FieldDiagnostics", "ResolutionWarning", "check_resolution", "compute_diagnostics"]
