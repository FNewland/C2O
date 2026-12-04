#!/usr/bin/env python3
"""S3 ch. 8 -- weighted architecture trade for the EOSAT-1 EPS (WE8.2, Fig. 8.4).

Five options, six criteria.  Weights fixed before scoring (stated in the text).
The energy criterion is computed from ch08_det_vs_mppt (orbit energy per cell
at the nominal bus and at a 26.0 V recovery bus, EOL), with converter
efficiencies: buck 0.97 (eps_basic), boost 0.95, buck-boost 0.94, battery
charge/discharge regulators 0.95 each [ASSUMPTIONS, typical CubeSat-class
values, to replace with datasheet values].  The other scores are engineering
judgements on a 1-5 scale, each with its reason in the chapter's table.
Sensitivity: one-at-a-time weight changes of +-20 % (renormalised) and 20 000
Monte-Carlo weight sets with each weight perturbed uniformly by +-20 %.
"""
from __future__ import annotations

import json

import numpy as np

import ch05_orbit_power as op

d = json.loads((op.HERE / "out" / "ch08_det_vs_mppt.json").read_text())["numbers"]
OPTS = ["DET + shunt (16-cell)", "Buck MPPT (18-cell)", "Boost MPPT (7-cell)",
        "Buck-boost MPPT (15-cell)", "Regulated 28 V bus"]
CRIT = ["energy", "mass", "parts", "fault_tol", "user_rails", "emc"]
W = np.array([0.25, 0.15, 0.15, 0.20, 0.15, 0.10])
out = {}
import ch05_cell_model as cm  # noqa: E402


def rec(k, v, unit="", note=""):
    out[k] = {"value": float(v), "unit": unit, "note": note}
    print(f"{k:<44s} {v:>9.4g} {unit:<4s} {note}")


# string lengths behind the options (cell model of ch05)
c65e, c65, cm60 = cm.cell_at(65, True), cm.cell_at(65, False), cm.cell_at(-60, False)
v65e, v65, vm60 = c65e.mpp()[0], c65.mpp()[0], cm60.mpp()[0]
for N in (7, 15, 16, 18):
    rec(f"N{N}_Vmp_hot_EOL", N * v65e, "V")
    rec(f"N{N}_Vmp_hot_BOL", N * v65, "V")
    rec(f"N{N}_Vmp_cold", N * vm60, "V")
    rec(f"N{N}_Voc_cold", N * cm60.pts[1], "V")
rec("sim_MPP_32p4_cells_hot_BOL", 32.4 / v65, "cells", "eps_basic _SA_MPP_V / Vmp(65 C, BOL)")
rec("sim_MPP_32p4_cells_28C", 32.4 / cm.VMP0, "cells")
rec("boost_strings_per_wing", 39 // 7, "", "39 positions / 7")
# energy per cell per orbit (Wh), average of nominal-bus and low-bus cases
buck_nom = d["E_mppt18_EOL_Wh"]["value"] / 18
buck_low = d["E_mppt18_EOL_bus26.0_Wh"]["value"] / 18
det_nom = d["E_det16_EOL_Wh"]["value"] / 16
det_low = d["E_det16_EOL_bus26.0_Wh"]["value"] / 16
ecl_share = 13.34 / (13.34 + 22.9 * (1 - op.F_ECL) * op.T_MIN / 60)   # eclipse share of load energy
reg_factor = (1 - ecl_share) + ecl_share * 0.95 * 0.95   # BCR and BDR added in series with the battery path
rec("eclipse_share_load_energy", ecl_share)
rec("regulated_bus_factor", reg_factor)
energy = {
    OPTS[0]: 0.5 * (det_nom + det_low),
    OPTS[1]: 0.5 * (buck_nom + buck_low),
    OPTS[2]: 0.5 * (buck_nom + buck_low) * 0.95 / 0.97,
    OPTS[3]: 0.5 * (buck_nom + buck_low) * 0.94 / 0.97,
    OPTS[4]: 0.5 * (buck_nom + buck_low) * reg_factor,
}
for k, v in energy.items():
    rec(f"energy_per_cell_{k}", v, "Wh")
e = np.array([energy[o] for o in OPTS])
e_score = 1 + 4 * (e - e.min()) / (e.max() - e.min())
S = np.array([
    # energy, mass, parts, fault_tol, user_rails, emc
    [e_score[0], 5, 5, 3, 2, 4],
    [e_score[1], 4, 4, 4, 2, 3],
    [e_score[2], 3, 3, 3, 2, 3],
    [e_score[3], 3, 2, 3, 2, 2],
    [e_score[4], 2, 1, 3, 5, 2],
])
tot = S @ W
for o, t in zip(OPTS, tot):
    rec(f"score_{o}", t)
rank = np.argsort(-tot)
rec("winner_index", rank[0], "", OPTS[rank[0]])
rec("runner_up_index", rank[1], "", OPTS[rank[1]])
rec("margin_winner_runner", tot[rank[0]] - tot[rank[1]])
# one-at-a-time
flips = []
for j, c in enumerate(CRIT):
    for sgn in (+1, -1):
        w = W.copy()
        w[j] *= 1 + 0.2 * sgn
        w /= w.sum()
        win = int(np.argmax(S @ w))
        if win != rank[0]:
            flips.append(f"{c}{'+' if sgn > 0 else '-'}20%->{OPTS[win]}")
rec("oat_flips", len(flips), "", "; ".join(flips) or "none")
# Monte Carlo
rng = np.random.default_rng(20261201)
wins = np.zeros(len(OPTS))
for _ in range(20000):
    w = W * (1 + rng.uniform(-0.2, 0.2, len(W)))
    w /= w.sum()
    wins[int(np.argmax(S @ w))] += 1
for o, n in zip(OPTS, wins):
    rec(f"mc_win_frac_{o}", n / 20000)
# weight at which the user-rail criterion would make the regulated bus win
for wu in np.arange(0.10, 0.61, 0.01):
    w = W.copy()
    w[4] = wu
    rest = 1 - wu
    w[[0, 1, 2, 3, 5]] = W[[0, 1, 2, 3, 5]] / W[[0, 1, 2, 3, 5]].sum() * rest
    if int(np.argmax(S @ w)) == 4:
        rec("user_rail_weight_regulated_wins", wu)
        break
json.dump({"numbers": out, "options": OPTS, "criteria": CRIT, "weights": W.tolist(),
           "scores": S.tolist(), "totals": tot.tolist(), "mc_wins": (wins / 20000).tolist()},
          open(op.HERE / "out" / "ch08_trade.json", "w"), indent=1)
