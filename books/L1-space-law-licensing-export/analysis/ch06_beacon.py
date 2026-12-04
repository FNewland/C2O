#!/usr/bin/env python3
"""L1 Chapter 6 — Amateur, experimental and developmental routes: computed numbers.

Run:  python3 books/L1-space-law-licensing-export/analysis/ch06_beacon.py
Writes ch06_beacon.json next to this file.

Sections
  C6.1  UHF beacon link budget at 437.5 MHz (configured) and at 401.5 MHz (space-operation
        option, 400.15-402 MHz) versus elevation; reproduces sim/docs/LINK_BUDGET_AND_RATES.md
        §9.3 (29.1 dB at 5 deg) as the independent check
  C6.2  Free-space loss difference between the two frequencies (Problem 6.3) and what it
        means for the ground antenna
  C6.3  Beacon duty cycle and orbit-average transmit energy (SID 11 every 30 s)
  C6.4  Launch-provider timing: separation timer in simulation.yaml vs CDS Rev 14.1 2.4.5
  C6.5  Weighted trade of the three beacon options (weights and scores stated as assumptions)

Standard library + PyYAML.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
RE = 6378.137
K_DB = -228.6                     # Boltzmann, dBW/(K Hz)
C = 299792.458                    # km/s


def load(rel):
    with open(CFG / rel, encoding="utf-8") as f:
        return yaml.safe_load(f)


ttc = load("subsystems/ttc.yaml")
sim = load("simulation.yaml")
orbit = load("orbit.yaml")
b = ttc["beacon"]
h = float(orbit["altitude_km"])
db = lambda x: 10 * math.log10(x)


def slant(el_deg):
    e = math.radians(el_deg)
    return -RE * math.sin(e) + math.sqrt((RE * math.sin(e)) ** 2 + h * (h + 2 * RE))


def fspl_db(d_km, f_mhz):
    lam_km = C / (f_mhz * 1e6)
    return 20 * math.log10(4 * math.pi * d_km / lam_km)


def beacon_margin(el, f_mhz):
    eirp = db(b["rf_power_w"]) + b["sc_gain_dbi"]
    d = slant(el)
    L = fspl_db(d, f_mhz)
    atm = b["atmospheric_loss_db"] * (0.5 / math.sin(math.radians(el)) if el < 30 else 1.0)
    losses = atm + b["polarization_loss_db"] + b["implementation_loss_db"]
    # G/T de-rate below 10 / 30 deg: the ttc.yaml top-level values, applied as in LINK_BUDGET §9.3
    gt = b["gs_g_t_db"] - (ttc["gt_derate_below_10deg_db"] if el < 10 else
                           (ttc["gt_derate_below_30deg_db"] if el < 30 else 0.0))
    cn0 = eirp - L - losses + gt - K_DB
    ebn0 = cn0 - db(b["bps"])
    req = b["required_eb_n0_db"] - b["coding_gain_db"]
    return {"el": el, "range_km": round(d, 1), "fspl_dB": round(L, 2), "atm_dB": round(atm, 2),
            "gt": gt, "cn0_dBHz": round(cn0, 2), "ebn0_dB": round(ebn0, 2), "req_dB": round(req, 2),
            "margin_dB": round(ebn0 - req, 2)}


out = {}
els = (5.0, 10.0, 30.0, 90.0)
out["C6.1"] = {"437.5": [beacon_margin(e, b["dl_freq_mhz"]) for e in els],
               "401.5": [beacon_margin(e, 401.5) for e in els],
               "check_LINK_BUDGET_9.3_5deg_margin_dB": 29.09}
assert abs(out["C6.1"]["437.5"][0]["margin_dB"] - 29.09) < 0.02, out["C6.1"]["437.5"][0]

# C6.2 frequency difference: free-space loss scales with 20 log f at fixed range
dL = 20 * math.log10(b["dl_freq_mhz"] / 401.5)
# Ground antenna: for a fixed aperture area, gain scales with f^2, so a dish/Yagi of the
# same physical size has dL less gain at 401.5 MHz -> the two cancel for a fixed-area
# ground antenna; for a fixed-GAIN antenna (Yagi of the same element count) the link gains dL.
out["C6.2"] = {"delta_fspl_dB_437.5_vs_401.5": round(dL, 2),
               "check_from_budget_5deg": round(out["C6.1"]["437.5"][0]["fspl_dB"] - out["C6.1"]["401.5"][0]["fspl_dB"], 2),
               "wavelength_437.5_m": round(C / (b["dl_freq_mhz"] * 1e6) * 1e3, 4),
               "wavelength_401.5_m": round(C / (401.5e6) * 1e3, 4),
               "yagi_boom_scale_factor": round(b["dl_freq_mhz"] / 401.5, 3)}

# C6.3 duty cycle: SID 11 = 28 bytes per ttc.yaml comment, every 30 s at 1000 bit/s
sid11_bytes = 28
period_s = 30.0
t_tx = sid11_bytes * 8 / b["bps"]
duty = t_tx / period_s
out["C6.3"] = {"sid11_bytes": sid11_bytes, "t_tx_s": round(t_tx, 3), "duty_pct": round(100 * duty, 2),
               "orbit_avg_dc_W": round(duty * b["dc_power_w"], 3),
               "check_ttc_comment": "0.224 s every 30 s = 0.75 %, 0.013 W",
               "emissions_per_day": int(86400 / period_s),
               "rf_energy_per_day_J": round(b["rf_power_w"] * t_tx * 86400 / period_s, 1)}

# C6.4 timing
sep = float(sim["simulation"]["separation_timer_s"]) if "simulation" in sim and "separation_timer_s" in sim["simulation"] else None
if sep is None:
    def find(d):
        if isinstance(d, dict):
            for k, v in d.items():
                if k == "separation_timer_s":
                    return v
                r = find(v)
                if r is not None:
                    return r
        return None
    sep = float(find(sim))
cds_tx_min = 45.0
cds_deploy_min = 30.0
out["C6.4"] = {"separation_timer_s": sep, "separation_timer_min": sep / 60,
               "CDS_2.4.5_first_tx_min": cds_tx_min, "CDS_2.4.4_deploy_min": cds_deploy_min,
               "shortfall_if_beacon_keys_at_timer_expiry_min": cds_tx_min - sep / 60,
               "timer_needed_s": cds_tx_min * 60}

# C6.5 trade (assumed weights and 1-5 scores, recorded in NUMBERS_ch06.md)
criteria = {"licensing risk": 0.35, "schedule": 0.20, "link margin": 0.10,
            "ground network": 0.20, "design change": 0.15}
scores = {  # 5 = best
    "A 437.5 MHz, administration-directed": {"licensing risk": 2, "schedule": 2, "link margin": 4,
                                            "ground network": 5, "design change": 5},
    "B 401.5 MHz space operation": {"licensing risk": 4, "schedule": 4, "link margin": 4,
                                   "ground network": 2, "design change": 3},
    "C genuine amateur payload": {"licensing risk": 3, "schedule": 2, "link margin": 4,
                                  "ground network": 5, "design change": 2},
}
assert abs(sum(criteria.values()) - 1) < 1e-9
tot = {k: round(sum(criteria[c] * s[c] for c in criteria), 2) for k, s in scores.items()}
# sensitivity: weight on licensing risk swept 0.15..0.55, others rescaled
sens = {}
for wl in (0.15, 0.25, 0.35, 0.45, 0.55):
    rest = 1 - wl
    base_rest = 1 - criteria["licensing risk"]
    w = {c: (wl if c == "licensing risk" else criteria[c] * rest / base_rest) for c in criteria}
    sens[wl] = {k: round(sum(w[c] * s[c] for c in criteria), 2) for k, s in scores.items()}
# crossover licensing-risk weight at which options A and B score equally (bisection)
def total(wl, opt):
    rest = 1 - wl; base_rest = 1 - criteria["licensing risk"]
    w = {c: (wl if c == "licensing risk" else criteria[c] * rest / base_rest) for c in criteria}
    return sum(w[c] * scores[opt][c] for c in criteria)
lo, hi = 0.0, 1.0
A, B_ = list(scores)[0], list(scores)[1]
for _ in range(60):
    mid = (lo + hi) / 2
    if total(mid, A) > total(mid, B_):
        lo = mid
    else:
        hi = mid
cross = round(lo, 3)
out["C6.5"] = {"crossover_licensing_weight_A_eq_B": cross,"weights": criteria, "scores": scores, "totals": tot, "sensitivity_licensing_weight": sens}

(HERE / "ch06_beacon.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
print(json.dumps(out, indent=1))
