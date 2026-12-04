#!/usr/bin/env python3
"""Figure 2.3: offsets of TAI, GPS time and TT from UTC, 1972-2026.

Data: the leap-second table of IERS Bulletin C (file Leap_Second.dat, updated through
Bulletin C 72, July 2026, https://hpiers.obspm.fr/iers/bul/bulc/Leap_Second.dat),
typed below; TT - TAI = 32.184 s and GPS - TAI = -19 s by definition.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))  # noqa: E401
from s5_fig_ch01_04_common import apply_style, COLORS, plt, save
from datetime import date
import numpy as np

LEAP = [(1972, 1, 10), (1972, 7, 11), (1973, 1, 12), (1974, 1, 13), (1975, 1, 14), (1976, 1, 15),
        (1977, 1, 16), (1978, 1, 17), (1979, 1, 18), (1980, 1, 19), (1981, 7, 20), (1982, 7, 21),
        (1983, 7, 22), (1985, 7, 23), (1988, 1, 24), (1990, 1, 25), (1991, 1, 26), (1992, 7, 27),
        (1993, 7, 28), (1994, 7, 29), (1996, 1, 30), (1997, 7, 31), (1999, 1, 32), (2006, 1, 33),
        (2009, 1, 34), (2012, 7, 35), (2015, 7, 36), (2017, 1, 37)]


def yr(y, m):
    return y + (date(y, m, 1) - date(y, 1, 1)).days / 365.25


def main():
    apply_style()
    xs, ys = [], []
    for k, (y, m, v) in enumerate(LEAP):
        x = yr(y, m)
        if k:
            xs.append(x); ys.append(ys[-1])
        xs.append(x); ys.append(v)
    xs.append(2026.9); ys.append(37)
    xs, ys = np.array(xs), np.array(ys, float)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(xs, ys + 32.184, color=COLORS["accent_4"], label="TT − UTC")
    ax.plot(xs, ys, color=COLORS["accent"], label="TAI − UTC (leap seconds)")
    g = xs >= 1980.0
    ax.plot(xs[g], ys[g] - 19, color=COLORS["accent_2"], label="GPS time − UTC (from 6 Jan 1980)")
    ax.axhline(0, color=COLORS["grey"], lw=0.8)
    ax.set_xlabel("Year"); ax.set_ylabel("Offset from UTC (s)")
    ax.set_xlim(1971, 2027); ax.legend(loc="upper left", fontsize=8)
    ax.annotate("37 s since 1 Jan 2017", (2017.0, 37), xytext=(2005, 52), fontsize=8,
                arrowprops=dict(arrowstyle="->", color=COLORS["grey"]))
    save(fig, "fig_s5_02_3_timescales")


if __name__ == "__main__":
    main()
