"""sfo_series_style.py — the open space book series figure style (C2O assets/figures/oer_style.py), sized for
Signals from Orbit's 4.43 in text width.

    import sys; sys.path.insert(0, "tools")          # from the book root
    from sfo_series_style import apply_style, COLORS, SERIES, TEAL, ORANGE, MAG, GREY, INK
    apply_style()
    fig, ax = plt.subplots(figsize=(4.43, 2.7))      # draw at print size: 1 pt in the script = 1 pt on paper

Differences from oer_style.py (which draws at about 7 in and is scaled down by the page): sizes are the printed
sizes (8 pt text, 7.5 pt ticks and legend, 1.3 pt lines), savefig dpi 300. Series rule: no figure text below 6.5 pt;
this book keeps every label at 7 pt or more.
Legacy names used by the rev 3/rev 4 scripts are mapped onto the series palette:
  TEAL (accent) -> series accent (deep blue)     MAG (signal) -> accent_2 (burnt orange)
  ORANGE        -> accent_5 (dark goldenrod)     GREY -> grey      INK -> ink
"""
from pathlib import Path
import matplotlib as mpl
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
FONT_DIR = HERE.parent / "fonts"

COLORS = {
    "ink": "#1f1f1f", "accent": "#1f4e79", "accent_2": "#c55a11", "accent_3": "#2e7d32",
    "accent_4": "#6a1b9a", "accent_5": "#b8860b", "accent_6": "#00838f",
    "grey": "#6e6e6e", "grey_light": "#bdbdbd", "band": "#e8eef5", "band_2": "#fdf0e6", "white": "#ffffff",
}
SERIES = [COLORS[k] for k in ("accent", "accent_2", "accent_3", "accent_4", "accent_5", "accent_6", "grey")]
TEAL, MAG, ORANGE, GREY, INK = COLORS["accent"], COLORS["accent_2"], COLORS["accent_5"], COLORS["grey"], COLORS["ink"]
LIGHT = COLORS["grey_light"]


def _register_fonts():
    from matplotlib import font_manager as fm
    for f in sorted(FONT_DIR.glob("Montserrat-*.ttf")):
        fm.fontManager.addfont(str(f))


def apply_style():
    _register_fonts()
    mpl.rcParams.update({
        "font.family": ["Montserrat", "DejaVu Sans"],   # DejaVu supplies Greek and symbols Montserrat lacks
        "mathtext.fontset": "dejavusans",
        "font.size": 8, "axes.titlesize": 8.5, "axes.titleweight": "semibold", "axes.labelsize": 8,
        "xtick.labelsize": 7.5, "ytick.labelsize": 7.5, "legend.fontsize": 7.5,
        "axes.edgecolor": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK, "text.color": INK,
        "axes.prop_cycle": mpl.cycler(color=SERIES),
        "axes.grid": True, "grid.color": LIGHT, "grid.linewidth": 0.4, "grid.alpha": 0.6,
        "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.7,
        "xtick.major.width": 0.6, "ytick.major.width": 0.6,
        "legend.frameon": False,
        "figure.facecolor": "white", "savefig.facecolor": "white", "savefig.dpi": 300,
        "lines.linewidth": 1.3, "patch.linewidth": 0.6,
    })


# compatibility: some rev 4 scripts call setup()
setup = apply_style
