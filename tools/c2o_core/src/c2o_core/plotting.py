"""Book figure style for the open space book series.

A copy of the palette and rcParams of the MIT ``design/docs/assets/figures/
oer_style.py`` (no import of that module). White background, Okabe-Ito based
palette, Montserrat when the bundled fonts are found in
``design/docs/assets/fonts`` (or ``$C2O_FONT_DIR``), otherwise DejaVu Sans
(which matplotlib ships). File names follow ``fig_<vol>_<ch>_<n>_<slug>``;
French figures get a ``_fr`` suffix.
"""
from __future__ import annotations

import os
import re
from pathlib import Path

import matplotlib

matplotlib.use(os.environ.get("MPLBACKEND", "Agg"))
import matplotlib as mpl  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

from . import i18n  # noqa: E402

COLORS = {
    "ink": "#1f1f1f", "accent": "#1f4e79", "accent_2": "#c55a11", "accent_3": "#2e7d32",
    "accent_4": "#6a1b9a", "accent_5": "#b8860b", "accent_6": "#00838f",
    "grey": "#6e6e6e", "grey_light": "#bdbdbd", "band": "#e8eef5", "band_2": "#fdf0e6",
    "white": "#ffffff",
}
SERIES = [COLORS[k] for k in ("accent", "accent_2", "accent_3", "accent_4", "accent_5",
                              "accent_6", "grey")]
NAME_RE = re.compile(r"^fig_[A-Z][0-9]_\d{2}_\d+_[a-z0-9_]+$")


def font_dir() -> Path | None:
    env = os.environ.get("C2O_FONT_DIR")
    if env:
        return Path(env)
    from .eosat1 import find_repo_root
    repo = find_repo_root()
    if repo is None:
        return None
    d = repo / "design" / "docs" / "assets" / "fonts"
    return d if d.is_dir() else None


def _register_fonts() -> str:
    """Register bundled Montserrat; return the primary family actually used."""
    from matplotlib import font_manager as fm
    d = font_dir()
    files = sorted(d.glob("Montserrat-*.ttf")) if d else []
    for f in files:
        fm.fontManager.addfont(str(f))
    return "Montserrat" if files else "DejaVu Sans"


def apply_style() -> str:
    """Apply the series style; returns the primary font family in use."""
    family = _register_fonts()
    mpl.rcParams.update({
        "font.family": [family, "DejaVu Sans"] if family != "DejaVu Sans" else ["DejaVu Sans"],
        "mathtext.fontset": "dejavusans",
        "font.size": 10, "axes.titlesize": 12, "axes.titleweight": "semibold",
        "axes.labelsize": 10,
        "axes.edgecolor": COLORS["ink"], "axes.labelcolor": COLORS["ink"],
        "xtick.color": COLORS["ink"], "ytick.color": COLORS["ink"], "text.color": COLORS["ink"],
        "axes.prop_cycle": mpl.cycler(color=SERIES),
        "axes.grid": True, "grid.color": COLORS["grey_light"], "grid.linewidth": 0.5,
        "grid.alpha": 0.6, "axes.spines.top": False, "axes.spines.right": False,
        "legend.frameon": False, "legend.fontsize": 9,
        "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
        "savefig.dpi": 200, "lines.linewidth": 2.0,
    })
    return family


def label(key: str, lang: str | None = None, **kw) -> str:
    """Axis label from the i18n catalogue."""
    return i18n.t(key, lang, **kw)


def figure_name(vol: str, ch: int, n: int, slug: str) -> str:
    name = f"fig_{vol}_{ch:02d}_{n}_{slug}"
    if not NAME_RE.match(name):
        raise ValueError(f"figure name {name!r} does not follow fig_<vol>_<ch>_<n>_<slug>")
    return name


def save(fig, name: str, out_dir: str | Path = ".", lang: str | None = None,
         fmt: str = "png", pad: float = 0.15, strict: bool = True) -> Path:
    """Save ``fig`` as ``<out_dir>/<name>[_fr].<fmt>`` and close it."""
    if strict and not NAME_RE.match(name):
        raise ValueError(f"figure name {name!r} does not follow fig_<vol>_<ch>_<n>_<slug>")
    lang = i18n.current_lang(lang)
    out = Path(out_dir) / f"{name}{'_fr' if lang == 'fr' else ''}.{fmt}"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, bbox_inches="tight", pad_inches=pad)
    plt.close(fig)
    return out
