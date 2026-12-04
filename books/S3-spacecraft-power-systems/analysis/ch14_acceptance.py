#!/usr/bin/env python3
"""S3 ch. 14 -- WE14.3: cell acceptance and matching criteria for the EOSAT-1 battery,
and an illustrative screening of open cell data (Fig. 14.3).

Criteria derived from the design (not copied from a standard):
  capacity   -- the governing sizing case of Chapter 7 (96.3 Wh nameplate with 20 % fade,
                N6.28 / N7.11) divided over 8 cells at the 3.6 V nominal cell voltage (GS-cell);
  matching   -- half of the 3.8 % sizing margin (100 / 96.3 Wh) allocated to the weakest
                cell of the set; cycle-life cost via the D1 fit N = 618 DoD^-1.88 (Preger2020);
  impedance  -- the 1 kHz datasheet bound (< 40 mOhm, GS-cell); spread effect on heat and
                voltage at the nominal eclipse current 0.795 A (N6.10);
  self-discharge -- OCV drop over a 14-day stand at 50 % SoC for a 50 uA internal leak, from
                the slope of the datasheet-anchored OCV curve (ch06_ocv_compare).
Illustration: NASA PCoE cells (PCoE-battery) tested at 22-24 degC with ~2 A constant-current
discharges (B0005, B0006, B0007, B0018, B0042, B0043, B0044): capacity to a common 2.7 V
cut-off recomputed from the first discharge record, and the first EIS Re + Rct.  Data read
from /tmp/pcoe/all (downloaded outside the repository, as for ch06); pass --pcoe DIR.
Outputs: out/ch14_acceptance.json, .log
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
ap = argparse.ArgumentParser()
ap.add_argument("--pcoe", default="/tmp/pcoe/all")
args = ap.parse_args()
out = {}
lines = []


def rec(k, v, unit="", note=""):
    out[k] = {"value": float(v), "unit": unit, "note": note}
    s = f"{k:<40s} {v:.6g} {unit} {note}"
    print(s)
    lines.append(s)


# ---------------------------------------------------------------- design-derived criteria
E_GOV = 96.3          # Wh, N7.11 governing case B'
N_CELL, V_NOM = 8, 3.6
C_DS_25, C_DS_295 = 3.500, 3.100   # Ah at 1.5 A to 2.5 V / 2.95 V (GS-cell)
e_cell = E_GOV / N_CELL
c_min = e_cell / V_NOM
rec("cell_energy_min_Wh", e_cell, "Wh")
rec("cell_capacity_min_2p5V_Ah", c_min, "Ah", "at 1.5 A, 20 degC, to 2.5 V")
rec("cell_capacity_min_fraction", c_min / C_DS_25, "", "of the 3.5 Ah datasheet value")
rec("cell_capacity_min_2p95V_Ah", c_min * C_DS_295 / C_DS_25, "Ah", "same fraction of 3.1 Ah")
margin = 100.0 / E_GOV - 1
rec("sizing_margin_pct", 100 * margin, "%")
band = margin / 2
rec("matching_band_pct", 100 * band, "%", "half the sizing margin")
band_r = 1.5e-2
rec("matching_band_rounded_pct", 100 * band_r, "%")
rec("weakest_dod_factor", 1 / (1 - band_r), "")
rec("weakest_cycle_life_change_pct", 100 * ((1 / (1 - band_r)) ** -1.88 - 1), "%", "D1 fit exponent -1.88")
I_ECL = 22.9 / 28.8
dR = 0.10 * 0.040
rec("eclipse_current_A", I_ECL, "A")
rec("impedance_spread_heat_mW", 1e3 * I_ECL ** 2 * dR, "mW", "+10 % of 40 mOhm")
rec("impedance_spread_voltage_mV", 1e3 * I_ECL * dR, "mV")
# self-discharge detection from the anchored OCV slope at 50 % SoC
oc = json.loads((OUT / "ch06_ocv_compare.json").read_text())["numbers"]
a, b, sg = oc["ocv_a"]["value"], oc["ocv_b"]["value"], oc["ocv_sigma"]["value"]
slope = a + b / sg * math.exp(-0.5 / sg)            # V per unit SoC, per cell
leak = 50e-6
d_soc = leak * 14 * 86400 / 3600 / C_DS_25
rec("ocv_slope_50pct_mV_per_pct", 1e3 * slope / 100, "mV/%")
rec("leak_14d_soc_pct", 100 * d_soc, "%", "50 uA for 14 days")
rec("leak_14d_dV_mV", 1e3 * slope * d_soc, "mV")
# temperature sensitivity of OCV is not modelled; the stand must be temperature-controlled

# ---------------------------------------------------------------- PCoE illustration
cells = ["B0005", "B0006", "B0007", "B0018", "B0042", "B0043", "B0044"]
rows = []
try:
    from scipy.io import loadmat
    for name in cells:
        m = loadmat(str(Path(args.pcoe) / f"{name}.mat"), simplify_cells=True)
        cyc = m[name]["cycle"]
        d0 = next(c for c in cyc if c["type"] == "discharge")["data"]
        z0 = next(c for c in cyc if c["type"] == "impedance")["data"]
        t = np.asarray(d0["Time"], float); v = np.asarray(d0["Voltage_measured"], float)
        i = np.asarray(d0["Current_measured"], float)
        k = np.argmax(v < 2.7) if np.any(v < 2.7) else len(v) - 1
        q = np.trapezoid(-i[:k + 1], t[:k + 1]) / 3600
        r = float(np.real(z0["Re"]) + np.real(z0["Rct"]))
        rows.append({"cell": name, "cap_2p7_Ah": q, "R_ohm": r, "I_mean_A": float(-np.mean(i[i < -0.5]))})
        print(name, round(q, 4), round(r, 4))
except FileNotFoundError:
    print("PCoE data not found; illustration skipped")
if rows:
    caps = np.array([r["cap_2p7_Ah"] for r in rows]); res = np.array([r["R_ohm"] for r in rows])
    rec("pcoe_n", len(rows)); rec("pcoe_cap_min", caps.min(), "Ah"); rec("pcoe_cap_max", caps.max(), "Ah")
    rec("pcoe_cap_spread_pct", 100 * (caps.max() - caps.min()) / caps.mean(), "%", "range / mean")
    rec("pcoe_R_min", res.min(), "ohm"); rec("pcoe_R_max", res.max(), "ohm")
    rated = 2.0
    frac_min = c_min / C_DS_25
    passing = [r for r in rows if r["cap_2p7_Ah"] >= frac_min * rated]
    rec("pcoe_pass_capacity", len(passing), "", f"capacity >= {frac_min:.3f} x 2.0 Ah")
    # largest subset within +/-1.5 % of its mean capacity and +/-10 % of its median R
    best = []
    for nsub in range(len(rows), 0, -1):
        for sub in itertools.combinations(rows, nsub):
            c = np.array([s["cap_2p7_Ah"] for s in sub]); rr = np.array([s["R_ohm"] for s in sub])
            if np.all(np.abs(c / c.mean() - 1) <= band_r) and np.all(np.abs(rr / np.median(rr) - 1) <= 0.10):
                best = [s["cell"] for s in sub]
                break
        if best:
            break
    rec("pcoe_largest_matched_set", len(best), "", ",".join(best))
    out["pcoe_rows"] = rows
    out["pcoe_matched"] = best

(OUT / "ch14_acceptance.json").write_text(json.dumps(out, indent=1))
(OUT / "ch14_acceptance.log").write_text("\n".join(lines) + "\n")
