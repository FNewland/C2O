#!/usr/bin/env python3
"""S3 chapter 9, WE9.2 -- perturb-and-observe tracking through one sunlit arc.

One wing-string channel of EOSAT-1 (an 18-cell string, half of a wing's
configured 0.120 m2, on its own buck MPPT; chapters 5 and 8, EXT-S3-10) at
3-year EOL and the worst-generation beta (-30.66 deg, eclipse fraction
0.35756, 00_baseline). With the SADA tracking, the string sees cos(beta)
through the whole sunlit arc.
The arc starts at eclipse exit with the array cold and warms to its 65 C
sunlit temperature.

Inputs:
  cell/string model ch09_cell_model (EXT-S3-01/02/03, EOL voltage factor 0.95)
  converter-input constant K_in,EOL = 291.2 x 0.9175 / 0.97 W/m2 at 65 C
  cell areas eps.yaml; period 94.488 min (00_baseline H1.1)
  eclipse-exit array temperature -60 C (EXT-S3-07 [ASSUMPTION])
  wing thermal time constant 400 s [ASSUMPTION, pending S2's wing model]
  penumbra crossing time from the Sun's angular diameter (0.533 deg) and the
  orbital rate, divided by cos(beta) [approximation]
  P&O update 10 Hz [ASSUMPTION]; step sizes 0.1, 0.3, 1.0 V (string voltage)
Comparison trackers: ideal MPP (upper bound, evaluated every 1 s); fixed
voltage at the hot-EOL Vmp (37.30 V); fractional-Voc tracker at
k = Vmp/Voc of the hot-EOL curve, Voc sampled every 5 s.

Also: one string with 4 of 18 cells shaded to 30 % (bypass diode per cell),
static P-V curve with two maxima and where P&O settles from the Voc side.

Outputs printed and written to out/ch09_mppt.json (and a trajectory file
out/ch09_po_traj.json for figure 9.2).
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

from ch09_cell_model import Cell, N_SERIES, shaded_string_current

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)

K_IN_EOL_65 = 291.2094 * 0.9175 / 0.97
A_UNIT = 0.060          # m2, one wing string's share of the configured wing area
BETA = math.radians(-30.66)
F_ECL = 0.35756
T_ORB = 94.488 * 60
T_COLD, T_HOT, TAU = -60.0, 65.0, 400.0
DT = 0.1
SUN_DIAM_DEG = 0.533

# cell fits on a 1 C grid, EOL
T_GRID = np.arange(-60, 66, 1.0)
CELLS = {float(T): Cell(float(T), eol=True) for T in T_GRID}
C65 = CELLS[65.0]
P_STRING_65 = C65.vmp * C65.imp * N_SERIES      # W per string at g = 1


def cell_at(T):
    return CELLS[float(np.clip(round(T), -60, 65))]


def i_string(v, T, g):
    c = cell_at(T)
    return float(np.maximum(c.current(np.array([v / N_SERIES]), g)[0], 0.0))


def mpp(T, g):
    c = cell_at(T)
    if g <= 1e-6:
        return 0.0, 0.0
    voc = c.voc * 1.05 * N_SERIES
    v = np.linspace(0.6 * voc, voc, 400)
    p = v * np.maximum(c.current(v / N_SERIES, g), 0)
    k = int(np.argmax(p))
    return float(v[k]), float(p[k])


def channel_area(t):
    """Projected cell area of a tracked wing string (constant through the arc)."""
    return A_UNIT * math.cos(BETA)


def scale():
    # current multiplier so that one model string at g=1, 65 C gives K_in x area
    return 1.0


def run(tracker: str, step_v: float = 0.3):
    t_sun = (1 - F_ECL) * T_ORB
    t_pen = (SUN_DIAM_DEG / (360.0 / T_ORB)) / math.cos(BETA)
    n = int(t_sun / DT)
    v = cell_at(T_COLD).voc * N_SERIES      # converter starts at open circuit
    p_prev = 0.0
    dv = -step_v
    e_trk = e_ideal = 0.0
    e10_trk = e10_ideal = 0.0
    traj = []
    k_frac = None
    c65 = C65
    k_frac = c65.vmp / c65.voc
    for i in range(n):
        t = i * DT
        T = T_HOT + (T_COLD - T_HOT) * math.exp(-t / TAU)
        g_pen = min(1.0, t / t_pen)
        a = channel_area(t)
        g = g_pen * a / A_UNIT             # relative irradiance on the string
        # irradiance -> per-unit current scale: unit string power at g=1, 65 C equals
        # K_in x A_UNIT; so multiply model power by (K_in A_UNIT / P_STRING_65)
        sc = K_IN_EOL_65 * A_UNIT / P_STRING_65
        if tracker == "po":
            p = v * i_string(v, T, g) * sc
            if p < p_prev:
                dv = -dv
            p_prev = p
            v = v + dv
            if i % 20 == 0 and t < 120:
                traj.append((t, v, p))
        elif tracker == "fixed":
            v = 37.30
            p = v * i_string(v, T, g) * sc
        elif tracker == "fracvoc":
            if i % 50 == 0:      # Voc sampled every 5 s by opening the converter
                voc_now = cell_at(T).voc_at(g) * N_SERIES if g > 1e-6 else 0.0
                v = k_frac * voc_now
            p = v * i_string(v, T, g) * sc if g > 1e-6 else 0.0
        if i % 10 == 0 or tracker != "po":
            pass
        # ideal (every 1 s to save time, held constant over the second)
        if i % 10 == 0:
            vi, pi = mpp(T, g)
            pi *= sc
        e_trk += p * DT
        e_ideal += pi * DT
        if t < 600:
            e10_trk += p * DT
            e10_ideal += pi * DT
    return {"tracker": tracker, "step_v": step_v, "E_track_Wh": e_trk / 3600,
            "E_ideal_Wh": e_ideal / 3600, "eff": e_trk / e_ideal,
            "loss_Wh": (e_ideal - e_trk) / 3600,
            "eff_first_10min": e10_trk / e10_ideal, "t_pen_s": t_pen,
            "traj": traj}


def shaded_case():
    c = Cell(65.0, eol=False)
    v = np.linspace(0, N_SERIES * c.voc * 1.0, 1200)
    i_sh = shaded_string_current(c, v, 1.0, 0.30, 4)
    p = v * i_sh
    # find local maxima
    km = [k for k in range(1, len(p) - 1) if p[k] >= p[k - 1] and p[k] >= p[k + 1] and p[k] > 1]
    # P&O from the Voc side, step 0.3 V
    vv = v[-1] * 0.98
    dv = -0.3
    pp = 0.0
    for _ in range(2000):
        pnow = float(np.interp(vv, v, p))
        if pnow < pp:
            dv = -dv
        pp = pnow
        vv += dv
    unshaded = v * np.maximum(c.current(v / N_SERIES), 0)
    return {"v": v.tolist(), "p": p.tolist(), "p_unshaded": unshaded.tolist(),
            "maxima": [(float(v[k]), float(p[k])) for k in km],
            "po_settle_v": vv, "po_settle_p": float(np.interp(vv, v, p)),
            "p_unshaded_max": float(unshaded.max())}


def main():
    res = {"K_in_EOL_65": K_IN_EOL_65, "P_string_65": P_STRING_65}
    runs = [run("po", s) for s in (0.1, 0.3, 1.0)] + [run("fixed"), run("fracvoc")]
    res["runs"] = [{k: v for k, v in r.items() if k != "traj"} for r in runs]
    (OUT / "ch09_po_traj.json").write_text(json.dumps(runs[1]["traj"]))
    sh = shaded_case()
    res["shaded"] = {k: sh[k] for k in ("maxima", "po_settle_v", "po_settle_p", "p_unshaded_max")}
    (OUT / "ch09_shaded_pv.json").write_text(json.dumps(sh))
    # P-V curves at -60, 0, 65 C for figure 9.2
    curves = {}
    sc = K_IN_EOL_65 * A_UNIT / P_STRING_65
    for T in (-60.0, -20.0, 20.0, 65.0):
        c = cell_at(T)
        v = np.linspace(0, c.voc * N_SERIES, 600)
        curves[str(T)] = {"v": v.tolist(), "p": (v * np.maximum(c.current(v / N_SERIES), 0) * sc).tolist()}
    (OUT / "ch09_pv_curves.json").write_text(json.dumps(curves))
    (OUT / "ch09_mppt.json").write_text(json.dumps(res, indent=1))
    print(f"penumbra ramp {runs[0]['t_pen_s']:.1f} s; unit string power 65C EOL {P_STRING_65:.2f} W")
    for r in res["runs"]:
        print(f"{r['tracker']:8s} step {r['step_v']:.1f} V: E {r['E_track_Wh']:.3f} Wh of ideal "
              f"{r['E_ideal_Wh']:.3f} Wh, eff {r['eff']*100:.2f} %, loss {r['loss_Wh']:.3f} Wh/orbit/channel, "
              f"first 10 min eff {r['eff_first_10min']*100:.2f} %")
    print("shaded string maxima (V, W):", [(round(a, 2), round(b, 2)) for a, b in sh["maxima"]])
    print(f"P&O from Voc settles at {sh['po_settle_v']:.2f} V, {sh['po_settle_p']:.2f} W; "
          f"unshaded max {sh['p_unshaded_max']:.2f} W")


if __name__ == "__main__":
    main()
