"""Figure style for D3 chapters 1-4: white background, Montserrat (DejaVu Sans
fallback), no chart junk, Okabe-Ito-based palette as the series style (oer_style.py)."""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
ANALYSIS = HERE.parents[1] / "analysis"
sys.path.insert(0, str(ANALYSIS))

C = {"ink": "#1f1f1f", "blue": "#1f4e79", "orange": "#c55a11", "green": "#2e7d32",
     "purple": "#6a1b9a", "gold": "#b8860b", "teal": "#00838f", "grey": "#6e6e6e",
     "grey_light": "#bdbdbd", "band": "#e8eef5", "band2": "#fdf0e6"}


def apply_style():
    # Montserrat is installed here only as a variable font, which matplotlib renders
    # at its thinnest weight; use a static Montserrat-Regular if present, else DejaVu Sans.
    fam = "DejaVu Sans"
    for f in font_manager.fontManager.ttflist:
        if f.name == "Montserrat" and "Regular" in Path(f.fname).name and "[" not in f.fname:
            fam = "Montserrat"
    plt.rcParams.update({
        "font.family": fam, "font.size": 9.5, "axes.titlesize": 10,
        "axes.labelsize": 9.5, "axes.edgecolor": C["ink"], "axes.labelcolor": C["ink"],
        "xtick.color": C["ink"], "ytick.color": C["ink"], "axes.spines.top": False,
        "axes.spines.right": False, "figure.facecolor": "white",
        "axes.facecolor": "white", "savefig.facecolor": "white", "legend.frameon": False,
        "axes.grid": False, "mathtext.fontset": "dejavusans", "lines.linewidth": 1.4})


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / f"{name}.png"
    fig.savefig(p, dpi=200, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)
    print("wrote", p)
    return p


def coastlines(ax, color="#9e9e9e", lw=0.5):
    """Draw coastlines from Natural Earth 110 m if available locally (cartopy or
    a cached shapefile); otherwise draw a 30-degree graticule only."""
    try:
        import cartopy.io.shapereader as shpreader  # noqa: F401
        import cartopy.feature as cf
        for geom in cf.COASTLINE.with_scale("110m").geometries():
            for line in getattr(geom, "geoms", [geom]):
                x, y = line.xy
                ax.plot(x, y, color=color, lw=lw, zorder=3)
        return True
    except Exception:
        for lon in range(-180, 181, 30):
            ax.axvline(lon, color="#e0e0e0", lw=0.4, zorder=1)
        for lat in range(-90, 91, 30):
            ax.axhline(lat, color="#e0e0e0", lw=0.4, zorder=1)
        return False
