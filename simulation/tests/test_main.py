"""Tests : visualisation et point d'entrée (test de bout en bout)."""

import json

import pytest

import main
from nt3d.visualization import MatplotlibVisualizer
from nt3d.vortex import RankineVortex

EXPECTED = {"velocity_field.png", "vorticity_field.png", "streamlines.png", "radial_profiles.png"}
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def test_visualizer_writes_png(grid, tmp_path):
    field = RankineVortex(40.0, 150.0).velocity_field(grid)
    path = MatplotlibVisualizer(tmp_path).plot_streamlines(field, "test")
    assert path.exists()
    assert path.read_bytes()[:8] == PNG_MAGIC


@pytest.mark.parametrize("model", ["solid_body", "rankine", "gaussian"])
def test_main_generates_all_outputs(model, tmp_path, capsys):
    code = main.main(["--model", model, "--nx", "64", "--output-dir", str(tmp_path)])
    assert code == 0
    files = {p.name for p in tmp_path.iterdir()}
    assert EXPECTED | {"summary.json"} <= files
    for name in EXPECTED:
        assert (tmp_path / name).stat().st_size > 10_000

    summary = json.loads((tmp_path / "summary.json").read_text(encoding="utf-8"))
    assert summary["model"] == model
    assert summary["grid"]["nx"] == 64
    assert summary["diagnostics"]["max_vorticity_s"] > 0
    assert "Vitesse max" in capsys.readouterr().out


def test_main_reports_invalid_configuration(tmp_path, capsys):
    code = main.main(["--nx", "4", "--output-dir", str(tmp_path)])
    assert code == 2
    assert "Erreur de configuration" in capsys.readouterr().err
