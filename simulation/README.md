# NT3D — Moteur de simulation (`nt3d`)

Package Python indépendant de l'API et du frontend.

```bash
pip install -r requirements-dev.txt
python run_simulation.py          # ou : python src/main.py --help
pytest
ruff check src tests
```

## Organisation

```text
src/
├── main.py                 point d'entrée CLI (MVP 0.1)
└── nt3d/
    ├── core/               SimulationConfig, Grid2D, VelocityField
    ├── vortex/             VortexModel, SolidBodyRotation, RankineVortex, GaussianVortex
    ├── numerics/           VorticityCalculator
    ├── analysis/           diagnostics, garde-fou de résolution
    ├── visualization/      MatplotlibVisualizer
    ├── physics/            (réservé MVP 0.2+)
    ├── atmosphere/         (réservé MVP 0.2+)
    └── experiments/        (réservé MVP 0.4+)
tests/                      pytest (60 tests)
```

## Utilisation comme bibliothèque

```python
from nt3d.core import Grid2D, SimulationConfig
from nt3d.vortex import RankineVortex
from nt3d.numerics import VorticityCalculator

grid = Grid2D(SimulationConfig(nx=128, ny=128, lx=2000, ly=2000))
field = RankineVortex(max_velocity=40, radius=150).velocity_field(grid)
omega = VorticityCalculator.vorticity(field)
print(omega.max())   # ≈ 0.533 s⁻¹ = 2V/R
```

Voir [`../docs/lessons/mvp-0.1.md`](../docs/lessons/mvp-0.1.md) pour l'explication complète.
