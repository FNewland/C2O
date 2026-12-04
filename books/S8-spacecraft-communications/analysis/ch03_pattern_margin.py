#!/usr/bin/env python3
"""S8 Chapter 3: attitude-dependent downlink margin with the E2 patch pattern.

Model [EXTENSION E2/E3]: each patch radiates G(theta) = D0 cos^q(theta) in its
forward hemisphere (D0 = 6.5 dBi, q = D0/2 - 1 = 1.23) with a -10 dBi floor; the
two patches (+Z zenith, -Z nadir) are selected by an RF switch (E3), so the
spacecraft gain toward a direction is max(G_zen, G_nad).

1. Nadir-pointed pass: the station is seen at nadir angle eta(e) from -Z;
   margin vs elevation with the pattern gain replaces the scalar 3.0 dBi.
2. Gain and margin over all body directions (theta from +Z), for the map figure.
3. Fraction of the sphere where the two-patch gain falls below 3.0 dBi and
   below each rung's closing threshold at Troll, 5 deg.
4. Splitter alternative: both patches fed at -3.01 dB, coherent sum where both
   radiate; ripple statistics around the equatorial belt.

Run: python3 analysis/ch03_pattern_margin.py [--json f]
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve()
spec = importlib.util.spec_from_file_location("dl", HERE.parent / "ch03_downlink_budget.py")
dl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dl)

D0_DBI, FLOOR_DBI = 6.5, -10.0


def g_patch_db(theta_rad):
    d0 = 10 ** (D0_DBI / 10)
    q = d0 / 2 - 1
    c = np.cos(theta_rad)
    with np.errstate(divide="ignore"):
        g = np.where(c > 0, D0_DBI + 10 * q * np.log10(np.clip(c, 1e-12, None)), -np.inf)
    return np.maximum(g, FLOOR_DBI)


def g_pair_switch_db(theta_from_zplus):
    return np.maximum(g_patch_db(theta_from_zplus), g_patch_db(np.pi - theta_from_zplus))


def main():
    ttc, orbit, gs = dl.cfg()
    h, re = float(orbit["altitude_km"]), float(orbit["earth_radius_km"])
    tiers = {t["name"]: t for t in ttc["tm_rate_tiers"]}
    st = {s["name"]: s["g_t_db"] for s in gs}
    out = {"q": 10 ** (D0_DBI / 10) / 2 - 1}

    # 1 nadir pass
    rows = []
    for e in (5, 10, 20, 30, 45, 60, 90):
        eta = dl.nadir_angle_deg(e, h, re)
        g = float(g_patch_db(np.radians(eta)))
        m_scalar = dl.downlink(ttc, h, re, st["Troll"], tiers["HIGH"], float(e))["margin_db"]
        m_pat = dl.downlink(ttc, h, re, st["Troll"], tiers["HIGH"], float(e), sc_gain=g)["margin_db"]
        rows.append({"elev_deg": e, "nadir_angle_deg": eta, "gain_dbi": g,
                     "margin_scalar_db": m_scalar, "margin_pattern_db": m_pat})
    out["nadir_pass_high_troll"] = rows
    grid = np.arange(5.0, 90.01, 0.05)
    mp = np.array([dl.downlink(ttc, h, re, st["Troll"], tiers["HIGH"], float(e),
                               sc_gain=float(g_patch_db(np.radians(dl.nadir_angle_deg(e, h, re)))))["margin_db"]
                   for e in grid])
    k = int(np.argmin(mp))
    out["nadir_pass_min"] = {"elev_deg": float(grid[k]), "margin_db": float(mp[k])}
    # spread of margin over pass: pattern vs scalar
    ms = np.array([dl.downlink(ttc, h, re, st["Troll"], tiers["HIGH"], float(e))["margin_db"] for e in grid])
    out["spread_scalar_db"] = float(ms.max() - ms.min())
    out["spread_pattern_db"] = float(mp.max() - mp.min())

    # 2-3 sphere statistics (area-weighted)
    th = np.linspace(0, np.pi, 3601)
    w = np.sin(th)
    w = w / w.sum()
    g2 = g_pair_switch_db(th)
    m_high = dl.downlink(ttc, h, re, st["Troll"], tiers["HIGH"], 5.0)["margin_db"]
    out["sphere"] = {
        "min_gain_dbi": float(g2.min()), "theta_at_min_deg": float(np.degrees(th[np.argmin(g2)])),
        "frac_below_3dbi": float(w[g2 < 3.0].sum()),
        "frac_below_0dbi": float(w[g2 < 0.0].sum()),
        "theta_where_single_patch_3dbi_deg": float(np.degrees(np.arccos((10 ** (0.3 - 0.65)) ** (1 / out["q"])))),
        "worst_margin_high_troll_5_db": float(m_high + g2.min() - 3.0),
        "worst_margin_low_troll_5_db": float(dl.downlink(ttc, h, re, st["Troll"], tiers["LOW"], 5.0)["margin_db"] + g2.min() - 3.0),
        "worst_margin_safe_troll_5_db": float(dl.downlink(ttc, h, re, st["Troll"], tiers["SAFE"], 5.0)["margin_db"] + g2.min() - 3.0),
        "gain_needed_high_troll_5_dbi": float(3.0 - m_high),
    }
    # 4 splitter: each patch -3.01 dB; field sum with random relative phase -> envelope
    # ripple between |a-b|^2 and (a+b)^2; report at theta = 90 deg (equal amplitudes)
    a = 10 ** (g_patch_db(th) / 20) / math.sqrt(2)
    b = 10 ** (g_patch_db(np.pi - th) / 20) / math.sqrt(2)
    gmax = 20 * np.log10(a + b)
    gmin = 20 * np.log10(np.maximum(np.abs(a - b), 1e-6))
    i90 = len(th) // 2
    out["splitter"] = {
        "loss_per_patch_db": 10 * math.log10(2),
        "boresight_gain_dbi": float(20 * np.log10(a[0] + b[0])),
        "theta90_max_dbi": float(gmax[i90]), "theta90_min_dbi": float(gmin[i90]),
        "theta80_max_dbi": float(gmax[np.argmin(abs(th - np.radians(80)))]),
        "theta80_min_dbi": float(gmin[np.argmin(abs(th - np.radians(80)))]),
    }
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--json")
    x = ap.parse_args()
    r = main()
    print(json.dumps(r, indent=2))
    if x.json:
        Path(x.json).write_text(json.dumps(r, indent=2), encoding="utf-8")
