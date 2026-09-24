"""Visualisation scientifique statique (PNG) avec Matplotlib.

Choix de couleurs (règles de visualisation scientifique) :

- vitesse (grandeur positive, « combien ») -> palette **séquentielle** à une teinte ;
- vorticité (grandeur signée, « dans quel sens ») -> palette **divergente**
  bleu / rouge avec un **blanc au zéro** et des bornes symétriques ±max,
  pour que « pas de rotation » soit toujours blanc et que les deux sens
  de rotation soient comparables.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # rendu sans fenêtre : fonctionne sur serveur, en CI, en test.
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from ..core.velocity_field import VelocityField  # noqa: E402

SPEED_CMAP = "Blues"
VORTICITY_CMAP = "RdBu_r"
INK = "#1f2937"
MUTED = "#6b7280"


class MatplotlibVisualizer:
    """Produit les figures du MVP 0.1 dans un dossier de sortie."""

    def __init__(self, output_dir: str | Path, dpi: int = 130) -> None:
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.dpi = dpi

    # ------------------------------------------------------------------ utils
    @staticmethod
    def _km(values):
        return np.asarray(values) / 1000.0

    def _new_axes(self, field: VelocityField, title: str):
        fig, ax = plt.subplots(figsize=(7, 6))
        g = field.grid
        ax.set_xlim(self._km(-g.lx / 2), self._km(g.lx / 2))
        ax.set_ylim(self._km(-g.ly / 2), self._km(g.ly / 2))
        ax.set_aspect("equal")
        ax.set_xlabel("x (km)  →  Est", color=INK)
        ax.set_ylabel("y (km)  →  Nord", color=INK)
        ax.set_title(title, color=INK, fontsize=12, loc="left")
        ax.tick_params(colors=MUTED)
        for spine in ax.spines.values():
            spine.set_color("#d1d5db")
        return fig, ax

    def _save(self, fig, filename: str) -> Path:
        path = self.output_dir / filename
        fig.tight_layout()
        fig.savefig(path, dpi=self.dpi)
        plt.close(fig)
        return path

    def _speed_background(self, ax, field: VelocityField, label: bool = True):
        g = field.grid
        extent = tuple(self._km(g.extent))
        im = ax.imshow(field.speed(), origin="lower", extent=extent,
                       cmap=SPEED_CMAP, vmin=0.0, interpolation="bilinear")
        if label:
            cb = plt.colorbar(im, ax=ax, shrink=0.85)
            cb.set_label("|v| (m/s)", color=INK)
        return im

    # ---------------------------------------------------------------- figures
    def plot_velocity_field(self, field: VelocityField, title: str,
                            filename: str = "velocity_field.png",
                            arrows_per_side: int = 24) -> Path:
        """Vecteurs vitesse (sous-échantillonnés) sur fond de norme |v|."""
        g = field.grid
        fig, ax = self._new_axes(field, title)
        self._speed_background(ax, field)
        step_x = max(1, g.nx // arrows_per_side)
        step_y = max(1, g.ny // arrows_per_side)
        sl = (slice(step_y // 2, None, step_y), slice(step_x // 2, None, step_x))
        ax.quiver(self._km(g.X[sl]), self._km(g.Y[sl]), field.u[sl], field.v[sl],
                  color=INK, pivot="mid", width=0.0028, scale_units="xy",
                  angles="xy", scale=field.max_speed() / (self._km(g.dx) * step_x * 0.9) if field.max_speed() > 0 else None)
        return self._save(fig, filename)

    def plot_vorticity(self, field: VelocityField, vorticity: np.ndarray, title: str,
                       filename: str = "vorticity_field.png",
                       core_radius: float | None = None, center=(0.0, 0.0)) -> Path:
        """Carte de vorticité ω_z, palette divergente symétrique centrée sur 0."""
        g = field.grid
        fig, ax = self._new_axes(field, title)
        vmax = float(np.abs(vorticity).max()) or 1.0
        im = ax.imshow(vorticity, origin="lower", extent=tuple(self._km(g.extent)),
                       cmap=VORTICITY_CMAP, vmin=-vmax, vmax=vmax, interpolation="nearest")
        cb = plt.colorbar(im, ax=ax, shrink=0.85)
        cb.set_label("ω_z (s⁻¹)   rouge : antihoraire  ·  bleu : horaire", color=INK)
        if core_radius is not None and np.isfinite(core_radius):
            circle = plt.Circle(tuple(self._km(center)), self._km(core_radius), fill=False,
                                color=INK, linestyle="--", linewidth=1.0)
            ax.add_patch(circle)
            ax.annotate("rayon de vitesse max", xy=(self._km(center[0] + core_radius * 0.72),
                        self._km(center[1] + core_radius * 0.72)),
                        xytext=(self._km(center[0] + core_radius * 2.2), self._km(center[1] + core_radius * 2.6)),
                        color=INK, fontsize=9, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
        return self._save(fig, filename)

    def plot_streamlines(self, field: VelocityField, title: str,
                         filename: str = "streamlines.png") -> Path:
        """Lignes de courant (épaisseur ∝ vitesse) sur fond de |v|."""
        g = field.grid
        fig, ax = self._new_axes(field, title)
        self._speed_background(ax, field)
        speed = field.speed()
        lw = 0.4 + 1.8 * speed / speed.max() if speed.max() > 0 else 0.8
        ax.streamplot(self._km(g.x), self._km(g.y), field.u, field.v, color=INK,
                      linewidth=lw, density=1.6, arrowsize=0.9)
        return self._save(fig, filename)

    def plot_radial_profiles(self, radii: np.ndarray, vt_numeric: np.ndarray,
                             vt_exact: np.ndarray, w_numeric: np.ndarray, w_exact: np.ndarray,
                             title: str, filename: str = "radial_profiles.png") -> Path:
        """Coupe le long de l'axe x : profil numérique vs solution exacte."""
        fig, (a1, a2) = plt.subplots(2, 1, figsize=(7, 6), sharex=True)
        r_km = self._km(radii)
        for ax, num, exact, ylabel in ((a1, vt_numeric, vt_exact, "v_θ (m/s)"),
                                       (a2, w_numeric, w_exact, "ω_z (s⁻¹)")):
            ax.plot(r_km, exact, color=MUTED, linewidth=2, label="solution exacte")
            ax.plot(r_km, num, color="#2563eb", linewidth=0, marker="o", markersize=3.5,
                    label="grille (numérique)")
            ax.set_ylabel(ylabel, color=INK)
            ax.grid(color="#e5e7eb", linewidth=0.8)
            ax.tick_params(colors=MUTED)
            for s in ("top", "right"):
                ax.spines[s].set_visible(False)
        a1.legend(frameon=False)
        a1.set_title(title, color=INK, fontsize=12, loc="left")
        a2.set_xlabel("distance au centre r (km)", color=INK)
        return self._save(fig, filename)
