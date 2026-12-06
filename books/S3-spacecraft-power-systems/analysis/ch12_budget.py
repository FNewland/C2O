#!/usr/bin/env python3
"""S3 chapter 12, WE12.1, WE12.4, WE12.5 -- mode power budgets, margins and
the ECSS failure case.

Bottom-up mode table (spreadsheet route) from unit powers and duty cycles,
compared with the simulator closure run (ch12_sim_export.py output).

Unit powers: eps.yaml (OBC 6, RX 1.5, payload 5.5 / 2.4, cooler 15, TX LOW
5 / HIGH 11), aocs.yaml modes (NOMINAL 9, FINE 15, SLEW 12, COARSE_SUN 4),
prop.yaml (catbed 12, valves 2), simulation.yaml (heaters 8 / 4).
Duty cycles: the power_budget.py timelines (period 5669.3 s): three 120 s
capture windows per orbit in FINE; cooler on from 300 s to 1600 s of the
orbit; manoeuvre: 1200 s catbed preheat with valve electronics, then a 32 s
burn in SLEW. TX average and heater average are taken from the contact and
thermal analysis (power_budget nominal: TX 3.60 W, heater 0.37 W), as
NUMBERS H4.3 does; manoeuvre TX 3.94 W (35 % commanding duty).

Margins:
  GSFC-STD-1000I Table 1.06-1: margin = (available - estimated)/available,
  thresholds > 25 / 20 / 15 / 10 / 5 % (pre-Phase A ... Phase D).
  Ratio form used by power_budget's CI gate: available / estimated >= 1.10.
  ECSS-E-ST-20C Rev.2 5.2: >= 5 % system margin at AR, budget computed with
  one solar string lost and one battery cell failed.
One string = 18 cells x 30.18 cm2 = 0.0543 m2 (EXT-S3-02/03), taken on a
wing (the largest contribution: cos(beta) all sunlit arc).
"""
from __future__ import annotations

import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)

T = 94.488 * 60
F_WORST, B_WORST = 0.35756, math.radians(-30.66)
GEN_EOL_WORST = 45.67
GEN_EOL_MAXECL = 47.71
GEN_BOL_WORST = 49.78
K_EOL = 267.1846

CAP_W = 120.0          # capture window (power_budget: |t - c| < 60 s)
N_CAP = 3
COOLER_S = 1300.0
PREHEAT_S, BURN_S = 1200.0, 32.0

UNITS = {
    "OBC + PDU housekeeping": 6.0,
    "S-band RX + UHF beacon Rx": 1.5,
    "AOCS suite, NOMINAL": 9.0,
    "Payload standby": 2.4,
    "S-band TX (contact analysis)": 3.60,
    "Battery heater (thermal analysis)": 0.37,
}


def main():
    res = {}
    nominal = sum(UNITS.values())
    f_cap = N_CAP * CAP_W / T
    imaging_adds = {
        "AOCS FINE during captures (+6 W)": 6.0 * f_cap,
        "Payload imaging during captures (+3.1 W)": (5.5 - 2.4) * f_cap,
        "FPA cooler 1300 s per orbit (15 W)": 15.0 * COOLER_S / T,
        "Battery heater off (cooler heat)": -0.37,
    }
    imaging = nominal + sum(imaging_adds.values())
    # Iodine baseline (2026-12-04): one 20-min arc per orbit costs 27.1 Wh on the prop line
    # (warm-up, ignition, 60 W firing, PPU standby; S5 Chapter 10, ch10_power.py).
    ARC_WH = 27.1
    man_adds = {
        "Iodine arc, 27.1 Wh per orbit (S5 Ch 10)": ARC_WH * 3600.0 / T,
        "TX at 35 % commanding duty (+0.34 W)": 3.94 - 3.60,
        "Battery heater off": -0.37,
    }
    former_man_adds = {   # former LMP-103S module, kept for comparison
        "Catbed heater 1200 s (12 W)": 12.0 * PREHEAT_S / T,
        "Valve electronics 1232 s (2 W)": 2.0 * (PREHEAT_S + BURN_S) / T,
        "AOCS SLEW during burn (+3 W)": 3.0 * BURN_S / T,
        "TX at 35 % commanding duty (+0.34 W)": 3.94 - 3.60,
        "Battery heater off": -0.37,
    }
    res["former_manoeuvre_W"] = nominal + sum(former_man_adds.values())
    manoeuvre = nominal + sum(man_adds.values())
    res["nominal_W"] = nominal
    res["imaging_adds"] = imaging_adds
    res["nominal_imaging_W"] = imaging
    res["manoeuvre_adds"] = man_adds
    res["manoeuvre_W"] = manoeuvre
    res["capture_fraction"] = f_cap
    sim = json.loads((OUT / "ch12_power_budget_eol.json").read_text())
    simw = {r["profile"]: r for r in sim["results"][next(iter(sim["results"]))]}
    res["sim_worst_beta"] = {k: {"gen": v["gen_avg_w"], "load": v["load_avg_w"]} for k, v in simw.items()}
    margins = {}
    for name, load in (("nominal", nominal), ("nominal_imaging", imaging), ("manoeuvre", manoeuvre)):
        margins[name] = {"load_W": load, "gsfc_margin": (GEN_EOL_WORST - load) / GEN_EOL_WORST,
                         "ratio": GEN_EOL_WORST / load,
                         "Wh_per_orbit": (GEN_EOL_WORST - load) * T / 3600,
                         "sim_load_W": simw[name]["load_avg_w"]}
    res["margins_EOL_worst_beta"] = margins
    res["gsfc_thresholds"] = {"pre-A": 0.25, "A": 0.20, "B": 0.15, "C": 0.10, "D": 0.05}
    res["max_load_for_gsfc"] = {k: GEN_EOL_WORST * (1 - v) for k, v in res["gsfc_thresholds"].items()}
    # ECSS failure case
    a_string = 18 * 30.18e-4
    loss = K_EOL * a_string * math.cos(B_WORST) * (1 - F_WORST)
    gen_fail = GEN_EOL_WORST - loss
    res["string_area_m2"] = a_string
    res["string_loss_W"] = loss
    res["gen_one_string_lost_W"] = gen_fail
    res["ecss_margin_one_string_lost"] = (gen_fail - nominal) / nominal
    res["gsfc_margin_one_string_lost"] = (gen_fail - nominal) / gen_fail
    res["capacity_one_cell_shorted_Wh"] = 100.0 * 7 / 8
    e_ecl = 22.9 * 34.9423 / 60          # H5.1, longest eclipse
    res["eclipse_energy_Wh"] = e_ecl
    res["dod_one_cell_shorted"] = e_ecl / (100.0 * 7 / 8)
    res["ecss_margin_failcase_imaging"] = (gen_fail - imaging) / imaging
    (OUT / "ch12_budget.json").write_text(json.dumps(res, indent=1))
    print(f"nominal bottom-up {nominal:.2f} W (sim {simw['nominal']['load_avg_w']:.2f})")
    for k, v in imaging_adds.items():
        print(f"   + {k}: {v:.3f}")
    print(f"nominal+imaging {imaging:.2f} W (sim {simw['nominal_imaging']['load_avg_w']:.2f})")
    for k, v in man_adds.items():
        print(f"   + {k}: {v:.3f}")
    print(f"manoeuvre {manoeuvre:.2f} W (sim {simw['manoeuvre']['load_avg_w']:.2f})")
    for k, v in margins.items():
        print(f"{k}: load {v['load_W']:.2f} GSFC margin {v['gsfc_margin']*100:.1f} % ratio {v['ratio']:.3f} "
              f"{v['Wh_per_orbit']:.2f} Wh/orbit")
    print("max load for GSFC thresholds:", {k: round(v, 2) for k, v in res["max_load_for_gsfc"].items()})
    print(f"one string {a_string:.4f} m2 -> loss {loss:.2f} W; gen {gen_fail:.2f} W; ECSS margin (on load) "
          f"{res['ecss_margin_one_string_lost']*100:.1f} %, GSFC form {res['gsfc_margin_one_string_lost']*100:.1f} %; "
          f"imaging {res['ecss_margin_failcase_imaging']*100:.1f} %")
    print(f"one cell shorted: capacity {res['capacity_one_cell_shorted_Wh']:.1f} Wh, DoD {res['dod_one_cell_shorted']*100:.1f} %")


if __name__ == "__main__":
    main()


def maturity_and_year():
    """Unit maturity margins (D1 Table 8.4 classes) and the surplus over a year."""
    from ch12_duty_cycle import gen
    # [ASSUMPTION] maturity class per unit: 5 % flown COTS unmodified, 10 % minor
    # modification or mode-dependent estimate, 20 % new or analysis-derived.
    classes = {"OBC + PDU housekeeping": (6.00, 0.05), "S-band RX + UHF beacon Rx": (1.50, 0.05),
               "AOCS suite, NOMINAL": (9.00, 0.10), "Payload standby": (2.40, 0.10),
               "S-band TX (contact analysis)": (3.60, 0.10), "Battery heater (thermal analysis)": (0.37, 0.20)}
    mev = sum(p * (1 + m) for p, m in classes.values())
    cbe = sum(p for p, _ in classes.values())
    out = {"cbe_W": cbe, "mev_W": mev, "maturity_pct": (mev / cbe - 1) * 100,
           "gsfc_margin_mev": (GEN_EOL_WORST - mev) / GEN_EOL_WORST,
           "mev_plus_phaseA_20pct_W": mev * 1.2,
           "gsfc_margin_mev_phaseA": (GEN_EOL_WORST - mev * 1.2) / GEN_EOL_WORST}
    sim = json.loads((OUT / "ch12_power_budget_eol.json").read_text())
    days, surplus = [], []
    for row in sim["beta_sweep"]:
        g, _ = gen(row["beta_deg"], 3.0)
        days.append(row["day"])
        surplus.append((g - 22.87) * T / 3600)
    out["year_surplus_min_Wh"] = min(surplus)
    out["year_surplus_max_Wh"] = max(surplus)
    out["year_surplus_min_day"] = days[surplus.index(min(surplus))]
    out["year_surplus_max_day"] = days[surplus.index(max(surplus))]
    out["year_beta_min"] = min(r["beta_deg"] for r in sim["beta_sweep"])
    out["year_beta_max"] = max(r["beta_deg"] for r in sim["beta_sweep"])
    return out


if __name__ == "__main__":
    m = maturity_and_year()
    print(json.dumps(m, indent=1))
    d = json.loads((OUT / "ch12_budget.json").read_text())
    d["maturity_and_year"] = m
    (OUT / "ch12_budget.json").write_text(json.dumps(d, indent=1))
