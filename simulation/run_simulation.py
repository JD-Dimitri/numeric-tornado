"""Raccourci : ``python run_simulation.py`` (depuis simulation/) = ``python src/main.py``."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from main import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
