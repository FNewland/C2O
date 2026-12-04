#!/usr/bin/env python3
"""S2 Chapter 10, WE10.3 and 10.5: variable devices for the EOSAT-1 imager.

1. Imager survival in the cold-season load shed (heater lines off, tumbling,
   simulator electrical convention) against the TriScape100 -25 C survivable
   limit [X1], as the white (Z-93) part of the -Z radiator is given a lower IR
   emittance (a variable-emittance or louvred radiator in its closed state).
2. The same radiator states in the nominal case (imager uncooled, cooler sink)
   and the hot imaging case: what a closed state costs the FPA cooler.
3. A payload survival heater sized on the network for -20 C minimum (5 K margin).
4. The weighted trade of Fig 10.3 and the answers to problems 4 and 5.

Run: python3 ch10_vardevice.py   (writes ch10_vardevice.json)
"""
from __future__ import annotations

import json

import numpy as np

import ch09_harness as h
import ch10_cooler as cool

# area-weighted -Z emittance with the Z-93 fraction (0.85) at eps_w, black aperture (0.15) at 0.88
def eps_mz(eps_w: float) -> float:
    return 0.85 * eps_w + 0.15 * 0.88

out = {"eps_mz_baseline": eps_mz(0.92)}
rows = []
for eps_w in (0.92, 0.70, 0.50, 0.30, 0.15):
    e = eps_mz(eps_w)
    cold = h.run_case("cold", beta=-20.8, extraction="sim", eps_override={"panel_mz": e}, orbits=18)
    nom = h.run_case("nominal_nocooler", extraction="sim", eps_override={"panel_mz": e})
    hot = h.run_case("hot", extraction="physical", eps_override={"panel_mz": e})
    rows.append({"eps_white": eps_w, "eps_mz": e,
                 "cold_payload_min": cold["min"]["payload"], "cold_payload_mean": cold["mean"]["payload"],
                 "nominal_payload_mean": nom["mean"]["payload"],
                 "nominal_fpa_floor_imaging": nom["mean"]["payload"] - cool.lift_fraction_carnot(nom["mean"]["payload"], cool.Q_IMG),
                 "hot_payload_mean": hot["mean"]["payload"],
                 "hot_fpa_floor": hot["mean"]["payload"] - cool.lift_fraction_carnot(hot["mean"]["payload"], cool.Q_IMG)})
out["radiator_states"] = rows

# Survival heater on the payload node, cold-season load shed (sim convention, beta -20.8)
sh = []
for p in (0.0, 0.5, 1.0, 1.5, 2.0, 3.0):
    r = h.run_case("cold", beta=-20.8, extraction="sim", extra_loads={"payload": p}, orbits=18)
    sh.append({"P_W": p, "payload_min": r["min"]["payload"], "payload_mean": r["mean"]["payload"]})
out["survival_heater"] = sh
# interpolate the power for a -20 C minimum (5 K above the -25 C survivable limit)
pm = np.array([s["payload_min"] for s in sh]); pp = np.array([s["P_W"] for s in sh])
out["survival_heater_P_for_-20C_W"] = float(np.interp(-20.0, pm, pp))
out["survival_heater_P_for_-25C_W"] = float(np.interp(-25.0, pm, pp))
out["survival_heater_dTdP_K_per_W"] = float((pm[-1] - pm[0]) / (pp[-1] - pp[0]))
out["check_island_G_inverse_K_per_W"] = 1 / 0.18085617564244857   # from ch10_pcm (hot-case island)

# Trade (Fig 10.3): scores 1 (poor) .. 5 (good) [ASSUMPTION: author's engineering scoring,
# stated in the chapter with its reasoning]; weights sum to 1.
criteria = [("cold survival margin", 0.30), ("hot FPA margin", 0.20), ("mass", 0.10),
            ("orbit-average power", 0.15), ("TRL / heritage", 0.15), ("verification cost", 0.10)]
options = {
    "operational rule only":            [2, 3, 5, 5, 5, 5],
    "payload survival heater (1.5 W)":  [5, 3, 4, 3, 5, 4],
    "variable-emittance -Z radiator":   [4, 2, 4, 5, 2, 2],
    "PCM capacitor (30 g eicosane)":    [1, 3, 4, 5, 4, 3],
    "deployable radiator":              [1, 4, 2, 5, 3, 2],
}
w = np.array([c[1] for c in criteria])
out["trade"] = {"criteria": criteria, "options": options,
                "totals": {k: float(np.dot(w, v)) for k, v in options.items()},
                "weights_sum": float(w.sum())}
# sensitivity: swap the cold-survival weight with the power weight
w2 = w.copy(); w2[0], w2[3] = w[3], w[0]
out["trade"]["totals_power_heavy"] = {k: float(np.dot(w2, v)) for k, v in options.items()}

# Problem 4: louvre emittance ratio for a radiator rejecting 10 W at <= +30 C (hot)
# and 5 W at >= +10 C (cold), sink neglected
s = h.SIGMA
epsA_hot = 10 / (s * (30 + h.K0) ** 4)
epsA_cold = 5 / (s * (10 + h.K0) ** 4)
out["problem4"] = {"epsA_open_m2": epsA_hot, "epsA_closed_m2": epsA_cold, "ratio": epsA_hot / epsA_cold,
                   "area_at_eps0.8_m2": epsA_hot / 0.8, "eps_closed_on_that_area": epsA_cold / (epsA_hot / 0.8)}
# Problem 5: thermal switch for the battery: 1.0 W self-heating; hot sink +30 C, limit +40 C;
# cold sink -15 C, want >= +5 C with no heater
out["problem5"] = {"G_on_min_W_per_K": 1.0 / (40 - 30), "G_off_max_W_per_K": 1.0 / (5 - (-15)),
                   "ratio": (1.0 / 10) / (1.0 / 20)}
(h.HERE / "ch10_vardevice.json").write_text(json.dumps(out, indent=1, default=float))
print(json.dumps(out, indent=1, default=float))

# Text checks (appended): problem 6 tie, single-node emittance estimate, cycle count
w_tie = (4.60 - 3.50) / 5.0
chk = {"P6_w_tie": w_tie, "P6_total_at_tie": 3.50 + 2 * w_tie,
       "single_node_rise_halving_eps_243K": 243 * (2 ** 0.25 - 1),
       "network_rise_at_half_eps": float(np.interp(0.914 / 2, [r["eps_mz"] for r in rows][::-1],
                                                   [r["cold_payload_min"] for r in rows][::-1]) - rows[0]["cold_payload_min"]),
       "G_rad_ratio_243_311": (243.0 / 311.0) ** 3,
       "cycles_3yr": 86400.0 / h.PERIOD_S * 365.25 * 3}
out["text_checks"] = chk
(h.HERE / "ch10_vardevice.json").write_text(json.dumps(out, indent=1, default=float))
print(chk)
