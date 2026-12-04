"""Helper for Figures 3.1 and 3.2: AE-8/AP-8 integral flux map at 513 km (IRBEM with the Table 9-1
field models of ECSS-E-ST-10-04, locations translated 0.3 deg/yr eastward since 1960 to 2026.64)."""
from datetime import datetime, timezone
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
from style_d3_ch01_04 import apply_style, save, C, ANALYSIS, coastlines
from ch01_04_common import aep8_fly


def draw(name, energy, model, part, label, vmin, vmax, track_overlay=True):
    apply_style()
    lats = np.arange(-89, 90, 1.5); lons = np.arange(-179, 180, 1.5)
    LO, LA = np.meshgrid(lons, lats)
    t = [datetime(2026, 8, 20, tzinfo=timezone.utc)] * LA.size
    shift = 0.3 * (2026.64 - 1960.0)
    lon_m = (LO.ravel() + shift + 180.0) % 360.0 - 180.0
    f = aep8_fly(t, LA.ravel(), lon_m, np.full(LA.size, 513.0), [energy], model, part)[:, 0]
    F = f.reshape(LA.shape)
    fig, ax = plt.subplots(figsize=(7.4, 3.9))
    Fm = np.ma.masked_less(F, vmin)
    cs = ax.pcolormesh(LO, LA, Fm, norm=LogNorm(vmin=vmin, vmax=vmax), cmap="magma_r", shading="auto")
    coastlines(ax, color="#555555", lw=0.5)
    ax.set_xlim(-180, 180); ax.set_ylim(-90, 90)
    ax.set_xticks(range(-180, 181, 60)); ax.set_yticks(range(-90, 91, 30))
    ax.set_xlabel("Longitude (°)"); ax.set_ylabel("Geodetic latitude (°)")
    cb = fig.colorbar(cs, ax=ax, pad=0.02); cb.set_label(label)
    save(fig, name)
    return F
