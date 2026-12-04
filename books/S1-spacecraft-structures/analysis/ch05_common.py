#!/usr/bin/env python3
"""Shared inputs for S1 Chapters 5-8 (beams, plates, joints, dynamics).

Holds, in one place, every input the Chapter 5-8 scripts share so that the four
chapters cannot drift apart:

  * EOSAT-1 masses read from sim/configs/eosat1/ (prop.yaml, tcs.yaml, geometry.yaml)
    and the unit layout of EOSAT1_EXTENSIONS.md E-10;
  * typical material properties [ASSUMPTION: typical handbook values, NOT design
    allowables; ECSS-E-ST-32-08 requires allowables from a controlled source];
  * the EOSAT-1 frame definition used in Chapter 5 (EXTENSIONS_ch05.md, S1-X5-01);
  * the protoflight random envelope of E-03 (same construction as 00_baseline_check.py);
  * the ECSS-E-ST-32-10C Rev.2 Corr.1 factor chain (NUMBERS H6).

Import from the other chNN scripts; running this file prints the shared values.
Standard library + numpy + PyYAML only.
"""
from __future__ import annotations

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


PROP = load("subsystems/prop.yaml")
TCS = load("subsystems/tcs.yaml")
GEOM = load("geometry.yaml")

M_DRY = float(PROP["sc_dry_mass_kg"])          # 12.0 kg
M_PROP = float(PROP["propellant_mass_kg"])     # 0.400 kg
M_WET = M_DRY + M_PROP                         # 12.40 kg
BUS = GEOM["bus"]["size_m"]                    # [0.100, 0.226, 0.366] m (X, Y, Z)
L_BUS = BUS[2]
_nodes = {n["name"]: n for n in TCS["network"]["nodes"]}


def node_mass(name: str) -> float:
    return float(_nodes[name]["mass_kg"])


M_WING = node_mass("wing_py")                  # 1.07 kg per wing
M_IMAGER = node_mass("payload")                # 1.10 kg
PANEL = GEOM["wings"][0]["panel_size_m"]       # [0.209, 0.342] m

# Unit layout, E-10 (masses kg, z position m).  "dist" = spread uniformly along Z.
LAYOUT = [
    # name, mass, z, kind
    ("structure", 3.20, 0.0, "dist"),
    ("unallocated", M_DRY - 11.23, 0.0, "dist"),
    ("panels_pmX", 0.42 + 0.42, 0.0, "dist"),
    ("panels_pmY", 0.19 + 0.19, 0.0, "dist"),
    ("panel_pZ", 0.12, +L_BUS / 2, "point"),
    ("panel_mZ", 0.15, -L_BUS / 2, "point"),
    ("wings", 2 * M_WING, 0.0, "dist"),
    ("imager", M_IMAGER, -0.095, "point"),
    ("prop_module_wet", 1.15 + M_PROP, +0.052, "point"),
    ("battery", 0.60, -0.090, "point"),
    ("obc", 0.35, -0.090, "point"),
    ("ttc", 0.30, +0.100, "point"),
    ("aocs", 0.90, +0.100, "point"),
]

# ---------------------------------------------------------------------------
# Materials [ASSUMPTION: typical room-temperature values for teaching; replace by
# allowables from a controlled source before any margin is reported for flight]
# E, G in Pa; stresses in Pa; rho kg/m^3; alpha 1/K
# ---------------------------------------------------------------------------
MAT = {
    "Al7075-T7351": dict(E=72.0e9, nu=0.33, rho=2810.0, sy=435e6, su=505e6, alpha=23.4e-6),
    "Al6061-T6": dict(E=68.9e9, nu=0.33, rho=2700.0, sy=276e6, su=310e6, alpha=23.6e-6),
    "A286-1100": dict(E=201e9, nu=0.30, rho=7940.0, sy=880e6, su=1100e6, alpha=16.5e-6),
    "FR-4": dict(E=20e9, nu=0.13, rho=1850.0, alpha=14e-6),  # E, nu from E-06
    # Al 5052 hexagonal honeycomb, 3.2 mm cell, about 50 kg/m^3 (weaker W direction)
    "HC-5052-3.2-50": dict(rho=50.0, Gc=0.15e9, tau_allow=0.90e6, Ec=0.60e9, cell=3.2e-3),
}
for _m in MAT.values():
    if "E" in _m and "nu" in _m:
        _m["G"] = _m["E"] / (2 * (1 + _m["nu"]))

# ---------------------------------------------------------------------------
# ECSS-E-ST-32-10C Rev.2 Corr.1 factor chain (NUMBERS H6)
# ---------------------------------------------------------------------------
KQ, KP, KM_B, KM_C = 1.25, 1.0, 1.2, 1.0
FOSY, FOSU = 1.1, 1.25
KLD = 1.2                      # clause 4.1.5.2 Note 2: typical for joints and inserts
DF_B = KQ * KP * KM_B          # 1.50
J_Y = DF_B * FOSY              # 1.65  yield multiplier on limit load, Phase B
J_U = DF_B * FOSU              # 1.875 ultimate multiplier on limit load, Phase B

# Quasi-static limit load factors, E-02
N_AX, N_LAT = 10.0, 17.0

# ---------------------------------------------------------------------------
# Random environment, E-03 (protoflight envelope 8.19 g rms)
# ---------------------------------------------------------------------------
SPX_F = [20, 50, 700, 800, 925, 2000]
SPX_P = [0.01, 0.015, 0.015, 0.03, 0.03, 0.00644]


def _slope_profile(f0, p0, segs):
    f, p = [f0], [p0]
    for f_end, db_oct, level in segs:
        if level is not None:
            f.append(f_end); p.append(level)
        else:
            n = db_oct / (10.0 * math.log10(2.0))
            f.append(f_end); p.append(p[-1] * (f_end / f[-2]) ** n)
    return f, p


WM_F, WM_P = [20.0, 80.0, 500.0, 2000.0], [0.010047545726038321, 0.04, 0.04, 0.010047545726038321]  # GEVS Table 2.4-4 workmanship; plateau exactly 0.04 g2/Hz 80-500 Hz, +/-3 dB/oct from it, as tools/testlevels (review 2026-12-03; the slopes were previously built from 20 Hz, which tilted the plateau to 0.0398-0.0400)


def asd_at(fq, f, p):
    return np.exp(np.interp(np.log(fq), np.log(f), np.log(p)))


def envelope(fq):
    """EOSAT-1 protoflight random envelope, g^2/Hz, max(MPE + 3 dB, GEVS workmanship)."""
    fq = np.asarray(fq, dtype=float)
    return np.maximum(2.0 * asd_at(fq, SPX_F, SPX_P), asd_at(fq, WM_F, WM_P))


def miles(fn, Q, asd):
    return math.sqrt(math.pi / 2 * fn * Q * asd)


def sdof_exact_grms(fn, Q, f_lo=20.0, f_hi=2000.0, n=200001):
    fq = np.geomspace(f_lo, f_hi, n)
    zeta = 1 / (2 * Q)
    r = fq / fn
    T2 = (1 + (2 * zeta * r) ** 2) / ((1 - r ** 2) ** 2 + (2 * zeta * r) ** 2)
    return math.sqrt(np.trapezoid(T2 * envelope(fq), fq))


# ---------------------------------------------------------------------------
# EOSAT-1 frame definition (Chapter 5, EXTENSIONS_ch05.md S1-X5-01)
# ---------------------------------------------------------------------------
FRAME = dict(
    material="Al7075-T7351",
    rail_leg=8.5e-3,           # m, equal-angle corner rail, both legs
    rail_t=2.0e-3,             # m, rail wall
    wall_t=1.0e-3,             # m, machined side walls (skeletonised)
    wall_shear_eff=0.40,       # effective fraction of wall shear stiffness after lightening
    rib_pitch=L_BUS / 3,       # m, transverse ribs at the deck stations (1U pitch, 122 mm)
)


def angle_props(b: float, t: float) -> dict:
    """Equal angle, legs b, thickness t (exact rectangles, no fillet).

    Axes u (along one leg) and v (along the other) from the heel corner.
    """
    A1, A2 = b * t, (b - t) * t                # leg 1 full, leg 2 without the overlap
    c1 = (b / 2, t / 2)                        # (u, v) centroid of leg 1 (lies along u)
    c2 = (t / 2, t + (b - t) / 2)              # leg 2 (lies along v)
    A = A1 + A2
    uc = (A1 * c1[0] + A2 * c2[0]) / A
    vc = (A1 * c1[1] + A2 * c2[1]) / A
    Iu = (b * t ** 3 / 12 + A1 * (c1[1] - vc) ** 2) + (t * (b - t) ** 3 / 12 + A2 * (c2[1] - vc) ** 2)
    Iv = (t * b ** 3 / 12 + A1 * (c1[0] - uc) ** 2) + ((b - t) * t ** 3 / 12 + A2 * (c2[0] - uc) ** 2)
    Iuv = A1 * (c1[0] - uc) * (c1[1] - vc) + A2 * (c2[0] - uc) * (c2[1] - vc)
    Iavg, R = (Iu + Iv) / 2, math.hypot((Iu - Iv) / 2, Iuv)
    Imax, Imin = Iavg + R, Iavg - R
    J = (b * t ** 3 + (b - t) * t ** 3) / 3
    return dict(A=A, uc=uc, vc=vc, Iu=Iu, Iv=Iv, Iuv=Iuv, Imax=Imax, Imin=Imin,
                r_min=math.sqrt(Imin / A), J=J)


def box_props(axis: str = "x") -> dict:
    """Idealised box section of the 6U frame for bending under a load along `axis`.

    Flanges: the four corner rails.  Webs: the two walls parallel to the load.
    Bending stiffness uses the rails only (the skeletonised walls are left out:
    conservative); shear stiffness uses the two webs at FRAME['wall_shear_eff'].
    """
    mat = MAT[FRAME["material"]]
    ang = angle_props(FRAME["rail_leg"], FRAME["rail_t"])
    half = (BUS[0] if axis == "x" else BUS[1]) / 2
    d = half - ang["uc"]                       # centroid of rail from the neutral axis
    I_own = ang["Iu"]                          # rail's own I about its parallel axis (Iu = Iv)
    I = 4 * (I_own + ang["A"] * d ** 2)
    web_depth = 2 * d
    GA = mat["G"] * 2 * web_depth * FRAME["wall_t"] * FRAME["wall_shear_eff"]
    return dict(I=I, EI=mat["E"] * I, GA=GA, d=d, web_depth=web_depth, rail=ang, mat=mat)


if __name__ == "__main__":
    print(f"M_wet {M_WET:.2f} kg, layout sum {sum(r[1] for r in LAYOUT):.3f} kg")
    print(f"factor chain DF {DF_B:.3f} yield x{J_Y:.3f} ult x{J_U:.4f}")
    fq = np.geomspace(20, 2000, 20001)
    print(f"envelope grms {math.sqrt(np.trapezoid(envelope(fq), fq)):.3f} g")
    a = angle_props(FRAME["rail_leg"], FRAME["rail_t"])
    print("rail", {k: round(v, 12) for k, v in a.items()})
    for ax in "xy":
        print(ax, {k: v for k, v in box_props(ax).items() if k in ("I", "EI", "GA", "d")})
