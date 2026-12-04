#!/usr/bin/env python3
"""S8 Chapter 8: impedance bandwidth of the E1 patch and the 2025/2200 MHz span.

Model: transmission-line model of a rectangular patch (two radiating slots of width
W joined by a microstrip line of length L). Slot admittance
  G = W/(120 lambda0) [1 - (k0 h)^2 / 24],  B = W/(120 lambda0) [1 - 0.636 ln(k0 h)];
line: Hammerstad Z0 and eps_eff for a wide strip (W/h = 29.7, eps_eff = 3.35 as N6).
Edge input admittance Y_in = Y_s + Y0 (Y_s + j Y0 tan(beta L)) / (Y0 + j Y_s tan(beta L)).
The feed is assumed matched at resonance (inset or probe position chosen so the
resonant resistance equals 50 ohm), so the impedance is normalised to its value at
resonance and VSWR is computed against that.

Outputs: resonant frequency (route 1 from the TL model; route 2 the N6 design
frequency 2200 MHz, i.e. the closed-form sizing should land on it within ~1 %),
VSWR <= 2 bandwidth, fractional bandwidth; VSWR and mismatch loss at 2025.0 MHz;
the fractional span the two S-band channels need; bandwidth scaling with h (h and
2h and 3.175 mm: the check that bandwidth grows about linearly with thickness).
Run: python3 analysis/ch08_patch_bandwidth.py  (writes ch08_patch_bandwidth.json)
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve()
REPO = HERE.parents[3]
CFG = REPO / "sim" / "configs" / "eosat1"
OUT = HERE.with_suffix(".json")
C = 299_792_458.0
ER, W, L, H = 3.55, 45.2e-3, 35.8e-3, 1.524e-3   # E1


def eps_eff(w, h, er):
    return (er + 1) / 2 + (er - 1) / 2 / math.sqrt(1 + 12 * h / w)


def z0_wide(w, h, er):
    ee = eps_eff(w, h, er)
    u = w / h
    return 120 * math.pi / (math.sqrt(ee) * (u + 1.393 + 0.667 * math.log(u + 1.444)))


def zin(f, w=W, l=L, h=H, er=ER):
    f = np.asarray(f, dtype=float)
    lam0 = C / f
    k0 = 2 * math.pi / lam0
    G = w / (120 * lam0) * (1 - (k0 * h) ** 2 / 24)
    B = w / (120 * lam0) * (1 - 0.636 * np.log(k0 * h))
    ys = G + 1j * B
    ee = eps_eff(w, h, er)
    y0 = 1 / z0_wide(w, h, er)
    t = np.tan(k0 * math.sqrt(ee) * l)
    yin = ys + y0 * (ys + 1j * y0 * t) / (y0 + 1j * ys * t)
    return 1 / yin


def analyse(w=W, l=L, h=H, er=ER, span=(1.6e9, 2.8e9), n=240001):
    f = np.linspace(*span, n)
    z = zin(f, w, l, h, er)
    # resonance: maximum of Re(Z) (parallel resonance at the edge)
    i0 = int(np.argmax(z.real))
    f0, r0 = f[i0], z[i0].real
    gam = np.abs((z - r0) / (z + r0))
    vswr = (1 + gam) / (1 - gam)
    ok = vswr <= 2.0
    # contiguous band around resonance
    lo = i0
    while lo > 0 and ok[lo - 1]:
        lo -= 1
    hi = i0
    while hi < len(f) - 1 and ok[hi + 1]:
        hi += 1
    return f, z, f0, r0, f[lo], f[hi]


def main():
    ttc = yaml.safe_load(open(CFG / "subsystems" / "ttc.yaml", encoding="utf-8"))
    ful, fdl = ttc["ul_freq_mhz"] * 1e6, ttc["dl_freq_mhz"] * 1e6
    f, z, f0, r0, flo, fhi = analyse()
    bw = fhi - flo
    r = {"eps_eff": eps_eff(W, H, ER), "z0_line": z0_wide(W, H, ER), "f0_mhz": f0 / 1e6,
         "R_edge_ohm": r0, "f0_offset_from_2200_pct": 100 * (f0 - fdl) / fdl,
         "bw_vswr2_mhz": bw / 1e6, "bw_frac_pct": 100 * bw / f0}
    for name, fx in (("ul", ful), ("dl", fdl)):
        zx = complex(zin(fx))
        g = abs((zx - r0) / (zx + r0))
        r[f"vswr_{name}"] = (1 + g) / (1 - g)
        r[f"ml_{name}_db"] = -10 * math.log10(1 - g ** 2)
    r["span_needed_pct"] = 100 * (fdl - ful) / ((fdl + ful) / 2)
    r["uplink_margin_after_ml_db"] = 39.7 - r["ml_ul_db"]   # NUMBERS.md N3
    scal = []
    for h in (H, 2 * H, 3.175e-3, 6.35e-3):
        # resize L to keep resonance near 2200 MHz for each thickness (simple search)
        best = None
        for l in np.linspace(30e-3, 40e-3, 201):
            ff, zz, f0h, r0h, lo, hi = analyse(W, l, h, ER, span=(1.9e9, 2.5e9), n=60001)
            if best is None or abs(f0h - fdl) < abs(best[0] - fdl):
                best = (f0h, l, lo, hi)
        scal.append({"h_mm": h * 1e3, "L_mm": best[1] * 1e3, "f0_mhz": best[0] / 1e6,
                     "bw_frac_pct": 100 * (best[3] - best[2]) / best[0]})
    r["thickness_scaling"] = scal
    sel = (f > 1.95e9) & (f < 2.45e9)
    r["curve_f_mhz"] = (f[sel][::200] / 1e6).tolist()
    zn = z[sel][::200] / r0
    r["curve_zn_re"] = zn.real.tolist()
    r["curve_zn_im"] = zn.imag.tolist()
    json.dump(r, open(OUT, "w"), indent=1)
    for k, v in r.items():
        if isinstance(v, float):
            print(f"{k:28s} {v:9.3f}")
    for s in scal:
        print("  ", {k: round(v, 3) for k, v in s.items()})


if __name__ == "__main__":
    main()
