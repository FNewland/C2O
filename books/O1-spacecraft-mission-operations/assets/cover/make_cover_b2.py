#!/usr/bin/env python3
"""Front cover for *Spacecraft Mission Operations* (Book 2), EN and FR.

    python3 make_cover_b2.py            # both languages
    python3 make_cover_b2.py fr         # one language

Series layout, shared with Book 1 (books/kit/cover/make_cover.py):
cream stock, tag line, title block top-left, accent rule, subtitle, author
bottom-right, generated scientific motif. Book 2's motif is the operations
wall display for one real day of EOSAT-1: a sky plot of the day's passes over
Svalbard (the station with the most passes), above a contact timeline of the
five ground stations with the eclipses. One pass is highlighted in the accent
colour in both panels, as Book 1 highlights one revolution.

Data: day_passes.json, computed with the simulator's own SGP4 propagator on
the orbit.yaml TLE (baseline in ../../NUMBER_LOG.md).  Regenerate it with
export_day_passes.py when the baseline changes.

Output: cover_<lang>_bleed.png (1917 x 2838 px, 0.125 in bleed, 300 dpi) and
cover_<lang>.png (trimmed, 1842 x 2763 px); build_ops.py picks them up.
"""
from __future__ import annotations

import json
import math
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
SERIES = HERE.parents[3] / "kit" / "cover"             # books/kit/cover (Book 1 layout code)
sys.path.insert(0, str(SERIES))
import make_cover as mc                                 # noqa: E402

TEXT = {
    "en": dict(title=["SPACECRAFT", "MISSION", "OPERATIONS"],
               subtitle=["An Open Textbook on Flying", "a Small Satellite"],
               authors=["Franz Newland"],
               tag="OPEN TEXTBOOK  ·  CC BY 4.0"),
    "fr": dict(title=["EXPLOITATION", "DES MISSIONS", "SPATIALES"],
               subtitle=["Un manuel ouvert sur la conduite", "d’un petit satellite"],
               authors=["Franz Newland"],
               tag="MANUEL LIBRE  ·  CC BY 4.0"),
}
mc.TEXT.update(TEXT)                                     # set_type() reads mc.TEXT

PAPER, INK, GRID, LAND = "#fffce9", "#1a1a1a", "#d8cfa8", "#e7dfbf"
NAVY = "#1f4e79"
ACCENT = "#1b7f6b"          # Book 2 accent (Book 1: orange #c55a11)
ECL = "#3d4a5c"
W, H, DPI = mc.W, mc.H, mc.DPI


def motif() -> Image.Image:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager as fm
    for f in mc.FONTS.glob("Montserrat-*.ttf"):
        fm.fontManager.addfont(str(f))
    plt.rcParams["font.family"] = "Montserrat"

    d = json.loads((HERE / "day_passes.json").read_text())
    t0 = datetime.fromisoformat(d["t0"].replace("Z", "+00:00"))
    sky = d["sky_svalbard"]
    hi = max(range(len(sky)), key=lambda i: sky[i]["max"])        # the highest pass of the day
    hi_aos = datetime.fromisoformat(sky[hi]["aos"])

    fig = plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI, facecolor=PAPER)

    # ---- sky plot (polar, north up, azimuth clockwise), right-weighted like Book 1's map band
    R = 0.28                                                      # radius as a fraction of page width
    cx, cy = 0.50, 0.405                                          # centre in figure fractions (x of W, y of H)
    ax = fig.add_axes([cx - R, cy - R * W / H, 2 * R, 2 * R * W / H], projection="polar")
    ax.set_facecolor("none")
    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1)
    ax.set_ylim(0, 90)
    ax.grid(False)
    ax.spines["polar"].set_color(INK)
    ax.spines["polar"].set_linewidth(1.1)
    th = np.linspace(0, 2 * math.pi, 361)
    for el in (30, 60):
        ax.plot(th, np.full_like(th, 90 - el), color=GRID, lw=0.8, zorder=1)
    ax.plot(th, np.full_like(th, 90 - 5), color=INK, lw=0.7, ls=(0, (3, 2)), zorder=1)   # 5 deg mask
    for az in range(0, 360, 30):
        ax.plot([math.radians(az)] * 2, [0, 90], color=GRID, lw=0.6, zorder=1)
    ax.set_xticks([math.radians(a) for a in (0, 90, 180, 270)])
    ax.set_xticklabels(["N", "E", "S", "W"], fontsize=11, color="#6b6b6b", fontweight="semibold")
    ax.tick_params(axis="x", pad=6)
    ax.set_yticks([])
    for i, p in enumerate(sky):
        az = np.radians([q[0] for q in p["pts"]])
        r = 90 - np.array([q[1] for q in p["pts"]])
        if i == hi:
            continue
        ax.plot(az, r, color=NAVY, lw=1.6, alpha=0.62, zorder=3, solid_capstyle="round")
    p = sky[hi]
    az = np.radians([q[0] for q in p["pts"]])
    r = 90 - np.array([q[1] for q in p["pts"]])
    ax.plot(az, r, color=ACCENT, lw=3.6, zorder=5, solid_capstyle="round")
    k = int(np.argmin(r))
    ax.plot([az[0]], [r[0]], "o", ms=7, color=ACCENT, zorder=6)                      # AOS
    ax.plot([az[k]], [r[k]], "o", ms=9, mfc=PAPER, mec=ACCENT, mew=2.4, zorder=6)  # culmination
    ax.plot([0], [0], "+", ms=10, mew=1.2, color=INK, zorder=6)

    # ---- contact timeline: five stations x 24 h, full bleed, with the eclipses
    order = ["Svalbard", "Inuvik", "Iqaluit", "Troll", "O'Higgins"]
    tl = fig.add_axes([0, 0.097, 1, 0.077])
    tl.set_facecolor("none")
    tl.set_xlim(-0.4, 24.4)
    tl.set_ylim(-1.1, len(order) - 0.2)
    tl.axis("off")
    for h in range(0, 25, 3):
        tl.plot([h, h], [-1.0, len(order) - 0.4], color=GRID, lw=0.6, zorder=0)
    for row, name in enumerate(order):
        y = len(order) - 1 - row
        tl.plot([0, 24], [y, y], color=GRID, lw=0.5, zorder=0)
        for w in d["windows"]:
            if w["gs_name"] != name:
                continue
            a = (datetime.fromisoformat(w["aos"]) - t0).total_seconds() / 3600
            b = (datetime.fromisoformat(w["los"]) - t0).total_seconds() / 3600
            is_hi = name == "Svalbard" and datetime.fromisoformat(w["aos"]) == hi_aos
            alpha = 0.35 + 0.65 * min(w["max_elevation_deg"], 60) / 60
            tl.add_patch(matplotlib.patches.Rectangle(
                (a, y - 0.30), max(b - a, 0.05), 0.60, color=ACCENT if is_hi else NAVY,
                alpha=1.0 if is_hi else alpha, lw=0, zorder=4 if is_hi else 3))
    # eclipse row
    t = np.array(d["t_min"]) / 60
    e = np.array(d["eclipse"], bool)
    edges = np.flatnonzero(np.diff(e.astype(int)))
    starts = list(t[edges[e[edges + 1]] + 1]) if len(edges) else []
    ends = list(t[edges[~e[edges + 1]] + 1]) if len(edges) else []
    if e[0]:
        starts = [0.0] + starts
    if e[-1]:
        ends = ends + [24.0]
    for a, b in zip(starts, ends):
        tl.add_patch(matplotlib.patches.Rectangle((a, -0.95), b - a, 0.45, color=ECL, lw=0, zorder=3))

    fig.savefig(HERE / "_b2.png", dpi=DPI, facecolor=PAPER)
    plt.close(fig)
    img = Image.open(HERE / "_b2.png").convert("RGB").resize((W, H), Image.LANCZOS)
    (HERE / "_b2.png").unlink()
    return img


def main(argv):
    langs = [a for a in argv if a in TEXT] or ["en", "fr"]
    art = motif()
    for lang in langs:
        img = mc.set_type(art.copy(), lang, ink=INK, sub="#555555", accent=ACCENT)
        img.save(HERE / f"cover_{lang}_bleed.png", dpi=(DPI, DPI))
        img.crop((mc.BLEED, mc.BLEED, mc.BLEED + mc.TRIM[0], mc.BLEED + mc.TRIM[1])).save(
            HERE / f"cover_{lang}.png", dpi=(DPI, DPI))
        print("OK", lang)


if __name__ == "__main__":
    main(sys.argv[1:])
