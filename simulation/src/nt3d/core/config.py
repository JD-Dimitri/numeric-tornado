"""Configuration de simulation (MVP 0.1).

Un seul objet regroupe tous les paramètres d'entrée. Avantages :
- une simulation est entièrement décrite par sa configuration (reproductibilité) ;
- la validation est faite une seule fois, ici, et non dans chaque module ;
- plus tard, cette configuration sera sérialisée en JSON (système d'expériences)
  et validée côté API (FastAPI / Pydantic).

Unités SI partout : mètres, secondes, m/s.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

#: En dessous de ce nombre de cellules, un gradient numérique n'a plus de sens.
MIN_CELLS = 8
#: Garde-fou mémoire : au-delà, on refuse (un 4096 x 4096 en float64 ≈ 134 Mo par champ).
MAX_CELLS = 4096


@dataclass(frozen=True)
class SimulationConfig:
    """Paramètres d'une simulation 2D.

    Attributes:
        nx, ny: nombre de cellules selon x et y.
        lx, ly: taille du domaine en mètres.
    """

    nx: int = 128
    ny: int = 128
    lx: float = 2000.0
    ly: float = 2000.0

    def __post_init__(self) -> None:
        for name in ("nx", "ny"):
            value = getattr(self, name)
            if not isinstance(value, int) or isinstance(value, bool):
                raise TypeError(f"{name} doit être un entier, reçu {value!r}")
            if not MIN_CELLS <= value <= MAX_CELLS:
                raise ValueError(
                    f"{name}={value} hors limites [{MIN_CELLS}, {MAX_CELLS}]"
                )
        for name in ("lx", "ly"):
            value = getattr(self, name)
            if not value > 0:
                raise ValueError(f"{name} doit être strictement positif, reçu {value}")

    def to_dict(self) -> dict:
        """Représentation JSON-compatible (future sauvegarde d'expérience)."""
        return asdict(self)
