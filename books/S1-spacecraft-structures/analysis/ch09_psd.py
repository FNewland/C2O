#!/usr/bin/env python3
"""S1 Ch. 9-11 -- shared random-vibration helpers.

Breakpoint PSDs (log-log straight segments), exact g_rms, the EOSAT-1 spectra used in
the volume (NUMBERS H3) and SDOF transfer functions. Imported by the ch09_*, ch10_* and
ch11_* scripts; running it prints the spectra's g_rms as a self-check against H3.
Standard library + numpy + PyYAML only.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
OUT = HERE / "out"
G0 = 9.80665  # m/s^2


def load(rel: str) -> dict:
    with open(CFG / rel, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def save(name: str, res: dict) -> None:
    OUT.mkdir(exist_ok=True)
    with open(OUT / f"{name}.json", "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=2, default=float)


def grms_breakpoints(f, asd) -> float:
    """Exact g_rms of a breakpoint PSD joined by straight lines in log-log."""
    total = 0.0
    for (f1, p1), (f2, p2) in zip(zip(f, asd), zip(f[1:], asd[1:])):
        n = math.log(p2 / p1) / math.log(f2 / f1)
        if abs(n + 1.0) < 1e-12:
            total += p1 * f1 * math.log(f2 / f1)
        else:
            total += p1 * f1 / (n + 1.0) * ((f2 / f1) ** (n + 1.0) - 1.0)
    return math.sqrt(total)


def slope_profile(f0, p0, segs):
    """Breakpoints from a start point and segments (f_end, dB/oct or None, level or None)."""
    f, p = [f0], [p0]
    for f_end, db_oct, level in segs:
        if level is not None:
            f.append(f_end)
            p.append(level)
        else:
            n = db_oct / (10.0 * math.log10(2.0))
            f.append(f_end)
            p.append(p[-1] * (f_end / f[-2]) ** n)
    return f, p


def asd_at(fq, f, p):
    """Log-log interpolation of a breakpoint PSD (zero outside its band)."""
    fq = np.asarray(fq, dtype=float)
    out = np.exp(np.interp(np.log(fq), np.log(f), np.log(p)))
    out[(fq < f[0]) | (fq > f[-1])] = 0.0
    return out


# SpaceX RPUG v11 Table 4-6 random MPE (NUMBERS H3.1)
SPX_F = [20, 50, 700, 800, 925, 2000]
SPX_P = [0.01, 0.015, 0.015, 0.03, 0.03, 0.00644]
# GEVS GSFC-STD-7000B Table 2.4-4 workmanship (NUMBERS H3.3)
WM_F, WM_P = [20.0, 80.0, 500.0, 2000.0], [0.010047545726038321, 0.04, 0.04, 0.010047545726038321]  # GEVS Table 2.4-4 workmanship; plateau exactly 0.04 g2/Hz 80-500 Hz, +/-3 dB/oct from it, as tools/testlevels (review 2026-12-03; the slopes were previously built from 20 Hz, which tilted the plateau to 0.0398-0.0400)


def grid(n: int = 20001) -> np.ndarray:
    return np.geomspace(20.0, 2000.0, n)


def mpe(fq):
    return asd_at(fq, SPX_F, SPX_P)


def envelope(fq):
    """EOSAT-1 protoflight envelope max(MPE + 3 dB, GEVS workmanship) [EXTENSION E-03]."""
    return np.maximum(2.0 * asd_at(fq, SPX_F, SPX_P), asd_at(fq, WM_F, WM_P))


def grms_num(fq, asd) -> float:
    return math.sqrt(np.trapezoid(asd, fq))


def T2_abs(fq, fn, Q):
    """|H|^2 of absolute acceleration of a base-excited SDOF (transmissibility squared)."""
    z = 1.0 / (2.0 * Q)
    r = np.asarray(fq) / fn
    return (1 + (2 * z * r) ** 2) / ((1 - r**2) ** 2 + (2 * z * r) ** 2)


def miles(fn, Q, asd_fn) -> float:
    return math.sqrt(math.pi / 2.0 * fn * Q * asd_fn)


if __name__ == "__main__":
    fq = grid()
    r = {"mpe": grms_breakpoints(SPX_F, SPX_P), "workmanship": grms_breakpoints(WM_F, WM_P),
         "envelope_numeric": grms_num(fq, envelope(fq))}
    print(json.dumps(r, indent=1))
