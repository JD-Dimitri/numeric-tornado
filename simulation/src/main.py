"""NT3D — MVP 0.1 : un vortex 2D, sa vorticité, ses visualisations.

Usage (depuis le dossier ``simulation/``) :

    python src/main.py
    python src/main.py --model gaussian --nx 256
    python src/main.py --model rankine --rotation -1 --output-dir outputs/clockwise

Génère dans le dossier de sortie :
    velocity_field.png, vorticity_field.png, streamlines.png, radial_profiles.png, summary.json
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

from nt3d import __version__
from nt3d.analysis import compute_diagnostics
from nt3d.core import Grid2D, SimulationConfig
from nt3d.numerics import VorticityCalculator
from nt3d.visualization import MatplotlibVisualizer
from nt3d.vortex import build_vortex

MODEL_LABELS = {
    "solid_body": "Rotation solide",
    "rankine": "Vortex de Rankine",
    "gaussian": "Vortex gaussien (Lamb-Oseen)",
}


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="NT3D MVP 0.1 — vortex 2D analytique")
    p.add_argument("--model", choices=list(MODEL_LABELS), default="rankine")
    p.add_argument("--nx", type=int, default=128, help="cellules selon x (et y)")
    p.add_argument("--size", type=float, default=2000.0, help="côté du domaine (m)")
    p.add_argument("--vmax", type=float, default=40.0, help="vitesse tangentielle max (m/s)")
    p.add_argument("--radius", type=float, default=150.0, help="rayon de vitesse max (m)")
    p.add_argument("--rotation", type=int, choices=(1, -1), default=1,
                   help="+1 antihoraire, -1 horaire")
    p.add_argument("--output-dir", type=Path, default=Path("outputs"))
    return p.parse_args(argv)


def run(args: argparse.Namespace) -> dict:
    t0 = time.perf_counter()

    # 1. Domaine
    config = SimulationConfig(nx=args.nx, ny=args.nx, lx=args.size, ly=args.size)
    grid = Grid2D(config)

    # 2. Vortex -> champ de vitesse
    vortex = build_vortex(args.model, args.vmax, args.radius, rotation=args.rotation)
    field = vortex.velocity_field(grid)

    # 3. Vorticité numérique + diagnostics (compare à la solution exacte)
    vorticity = VorticityCalculator.vorticity(field)
    diag = compute_diagnostics(field, vorticity, vortex)
    t_compute = time.perf_counter() - t0

    # 4. Figures
    label = MODEL_LABELS[args.model]
    subtitle = f"{label} · V={args.vmax:g} m/s · R={args.radius:g} m · grille {grid.nx}×{grid.ny}"
    viz = MatplotlibVisualizer(args.output_dir)
    files = [
        viz.plot_velocity_field(field, f"Champ de vitesse\n{subtitle}"),
        viz.plot_vorticity(field, vorticity, f"Vorticité ω_z = ∂v/∂x − ∂u/∂y\n{subtitle}",
                           core_radius=args.radius, center=(vortex.xc, vortex.yc)),
        viz.plot_streamlines(field, f"Lignes de courant\n{subtitle}"),
    ]
    # Coupe radiale le long de l'axe x (ligne centrale, côté x > 0).
    j = grid.ny // 2
    right = grid.x > 0
    xs, ys = grid.x[right] - vortex.xc, grid.y[j] - vortex.yc
    radii = np.hypot(xs, ys)
    # Projection sur la direction tangentielle : v_θ = (x·v − y·u) / r
    vt_numeric = (xs * field.v[j, right] - ys * field.u[j, right]) / radii
    files.append(viz.plot_radial_profiles(
        radii,
        vt_numeric=vt_numeric,
        vt_exact=vortex.tangential_velocity(radii),
        w_numeric=vorticity[j, right],
        w_exact=vortex.analytical_vorticity(radii),
        title=f"Profils radiaux : numérique vs exact\n{subtitle}",
    ))

    summary = {
        "nt3d_version": __version__,
        "model": args.model,
        "parameters": {"max_velocity_ms": args.vmax, "radius_m": args.radius,
                       "rotation": args.rotation},
        "grid": config.to_dict() | {"dx_m": grid.dx, "dy_m": grid.dy},
        "diagnostics": diag.to_dict(),
        "compute_time_s": t_compute,
        "outputs": [p.name for p in files],
    }
    summary_path = args.output_dir / "summary.json"
    summary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    return summary


def print_report(s: dict, output_dir: Path) -> None:
    d = s["diagnostics"]
    g = s["grid"]
    print("NT3D — Interactive Atmospheric Vortex Simulation Laboratory  (MVP 0.1)")
    print("-" * 70)
    print(f"Modèle               : {MODEL_LABELS[s['model']]}")
    print(f"Grille               : {g['nx']} x {g['ny']}  (dx = {g['dx_m']:.2f} m)")
    print(f"Cellules / rayon     : {d['cells_per_core_radius']:.1f}")
    print(f"Vitesse max          : {d['max_speed_ms']:.2f} m/s")
    print(f"Vorticité max/min    : {d['max_vorticity_s']:+.4f} / {d['min_vorticity_s']:+.4f} s⁻¹")
    print(f"Pic exact |ω_z|      : {d['exact_peak_vorticity_s']:.4f} s⁻¹  "
          f"(écart numérique {d['peak_vorticity_error_pct']:.2f} %)")
    print(f"Divergence max |D|   : {d['max_abs_divergence_s']:.2e} s⁻¹  (≈ 0 attendu)")
    print(f"Circulation (disque) : {d['circulation_m2s']:.0f} m²/s")
    print(f"Temps de calcul      : {s['compute_time_s'] * 1000:.1f} ms")
    print(f"Fichiers écrits dans : {output_dir.resolve()}")
    for name in s["outputs"] + ["summary.json"]:
        print(f"  - {name}")


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        summary = run(args)
    except (ValueError, TypeError) as exc:
        print(f"Erreur de configuration : {exc}", file=sys.stderr)
        return 2
    print_report(summary, args.output_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
