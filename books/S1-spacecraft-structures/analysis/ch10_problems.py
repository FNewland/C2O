#!/usr/bin/env python3
"""S1 Ch. 10 -- numerical answers to the end-of-chapter problems (from cached FE results).
Writes analysis/out/ch10_problems.json."""
from __future__ import annotations

import json
import math

from ch09_psd import OUT, save


def main():
    b = json.load(open(OUT / "ch10_fe_benchmarks.json"))
    r = json.load(open(OUT / "ch10_eosat1_fe.json"))
    out = {}
    # P1 plate convergence table
    out["p1"] = {f"{x['element']}_{x['n_short']}": (x["n_elem"], x["f1_Hz"], x["err_pct"]) for x in b["plate"]}
    # P3 imager mode with a 300 Hz bracket: deck stiffness inferred from the FE result by Dunkerley
    f_fe = r["random_A"]["x"]["f_dominant"]
    f_br = 384.7
    f_deck = 1 / math.sqrt(1 / f_fe**2 - 1 / f_br**2)
    out["p3"] = {"f_fe_imager_x": f_fe, "f_deck_inferred": f_deck,
                 "f_combined_bracket300": 1 / math.sqrt(1 / 300.0**2 + 1 / f_deck**2)}
    # P4 what a 2 % reaction deficit means in mass
    out["p4"] = {"mass_2pct_kg": 0.02 * 12.40}
    # P5 FE vs lumped and bare box
    out["p5"] = {"fe_x1": r["compare"]["fe_x1_Hz"], "ch08_x1": 122.5, "diff_pct": r["compare"]["diff_x1_pct"],
                 "bare_box_ch08": 290.5}
    # P8 Richardson extrapolation of the first X mode (meshes nx = 5, 10, 15; h ratio 2 and 1.5)
    f5, f10, f15 = r["compare"]["conv_x1_5_10_15"]
    # observed order from three meshes with non-constant ratio: solve (f5-f10)/(f10-f15) = (2^p - 1)/(1 - 1.5^-p) * ... use h = 1/nx
    h = [1 / 5, 1 / 10, 1 / 15]
    import numpy as np
    from scipy.optimize import brentq
    g = lambda p: (f5 - f10) / (f10 - f15) - (h[0]**p - h[1]**p) / (h[1]**p - h[2]**p)
    p = brentq(g, 0.3, 8)
    c = (f10 - f15) / (h[1]**p - h[2]**p)
    finf = f15 - c * h[2]**p
    out["p8"] = {"f": [f5, f10, f15], "order": p, "f_extrap": finf, "err_nx10_pct": 100 * (f10 / finf - 1)}
    # P9 imager random response FE vs SDOF
    out["p9"] = {"fe_x": r["random_A"]["x"]["grms"], "fe_y": r["random_A"]["y"]["grms"], "fe_z": r["random_A"]["z"]["grms"],
                 "sdof": json.load(open(OUT / "ch09_random_response.json"))["we91"]["grms_miles"], "ratio_x": r["random_A"]["x"]["grms"] / json.load(open(OUT / "ch09_random_response.json"))["we91"]["grms_miles"]}  # review 2026-12-03: read WE 9.1
    save("ch10_problems", out)
    return out


if __name__ == "__main__":
    print(json.dumps(main(), indent=1))
