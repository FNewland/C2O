#!/usr/bin/env python3
"""S1 Ch. 10 -- post-processing of the cached EOSAT-1 FE results (analysis/out/ch10_eosat1_fe.json):
budget CG with the model's deck split, the model-check table of Fig 10.5, comparisons with the
hand and lumped results quoted in Chapter 10. Run after ch10_eosat1_fe.py; needs no solver.
"""
from __future__ import annotations

import json

import numpy as np

from ch09_psd import OUT, save
import ch10_eosat1_fe as fe


def main():
    r = json.load(open(OUT / "ch10_eosat1_fe.json"))
    # budget CG (NUMBERS H1b) and the effect of distributing the decks as the model does
    H1b = np.array([0.0, -5.1, 0.4])
    m_tot = 12.40
    m_mz, m_other = fe.M_DECK_MZ, (fe.M_DECKS - fe.M_DECK_MZ) / 2
    dz = (m_mz * (-fe.ZH) + m_other * 0.0 + m_other * fe.ZH) / m_tot * 1e3
    cg_budget_split = H1b + np.array([0.0, 0.0, dz])
    cg_fe = np.array(r["unitg"]["cg_from_reactions_mm"])
    r["cg_budget_deck_split_mm"] = cg_budget_split.tolist()
    r["cg_deck_shift_mm"] = dz
    r["cg_fe_minus_split_mm"] = (cg_fe - cg_budget_split).tolist()
    ch = r["checks"]
    ff = ch["free_free_f"]
    n0 = sum(1 for f in ff if f < 1e-2 * ff[6])
    rb = ch["rigid"]
    emax = max(rb[k]["strain_energy_J"] for k in ("Tx", "Ty", "Tz"))
    fmax = max(rb[k]["max_residual_N"] for k in ("Tx", "Ty", "Tz"))
    ug = r["unitg"]
    dm = max(abs(x - ug["budget_mass_kg"]) for x in ug["mass_from_reactions_kg"])
    d_split = float(np.abs(cg_fe - cg_budget_split).max())
    d_h1b = float(np.abs(cg_fe - H1b).max())
    r["check_table"] = [
        {"check": "Free-free modes", "criterion": "six rigid-body modes near 0 Hz", "result": f"{n0} below {1e-2 * ff[6]:.2f} Hz; 1st elastic {ff[6]:.1f} Hz", "pass": n0 == 6},
        {"check": "Rigid-body strain energy, unit translation", "criterion": "<= 1E-3 J", "result": f"max {emax:.1e} J", "pass": emax <= 1e-3},
        {"check": "Residual force, unit translation", "criterion": "<= 0.1 N", "result": f"max {fmax:.1e} N", "pass": fmax <= 0.1},
        {"check": "Rigid rotation (scaled to 1 rad)", "criterion": "<= 1E-3 J, <= 0.1 N", "result": f"{rb['Rz']['scaled_to_1rad']['energy_J']:.1e} J, {rb['Rz']['scaled_to_1rad']['residual_N']:.1e} N", "pass": rb['Rz']['scaled_to_1rad']['energy_J'] <= 1e-3 and rb['Rz']['scaled_to_1rad']['residual_N'] <= 0.1},
        {"check": "Unit-g reactions = mass x g0", "criterion": "12.40 kg, each axis", "result": "{:.4f} / {:.4f} / {:.4f} kg".format(*ug["mass_from_reactions_kg"]), "pass": dm < 1e-3 * ug["budget_mass_kg"]},
        {"check": "Mass from free-free run", "criterion": "12.40 kg", "result": "{:.4f} kg".format(ch["free_free_total_mass"][0]), "pass": abs(ch["free_free_total_mass"][0] - 12.40) < 0.0124},
        {"check": "CG from reactions vs NUMBERS H1b", "criterion": "within 1 mm [project tolerance]", "result": "({:.2f}, {:.2f}, {:.2f}) mm; dZ {:.1f} mm".format(*cg_fe, cg_fe[2] - H1b[2]), "pass": d_h1b <= 1.0,
         "explained": "budget lumps structure at the centre; model's decks are not symmetric in mass"},
        {"check": "CG vs budget, model's deck split", "criterion": "within 1 mm", "result": "({:.2f}, {:.2f}, {:.2f}) mm".format(*cg_budget_split), "pass": d_split <= 1.0},
    ]
    # comparisons quoted in the chapter
    r["compare"] = {"ch08_x1_Hz": 122.5, "ch08_x1_meff_kg": 3.157, "fe_x1_Hz": r["mesh"]["10"]["f_x1"],
                    "fe_x1_meff_kg": r["mesh"]["10"]["meff_x1"],
                    "diff_x1_pct": 100 * (r["mesh"]["10"]["f_x1"] / 122.5 - 1),
                    "conv_x1_5_10_15": [r["mesh"][k]["f_x1"] for k in ("5", "10", "15")],
                    "conv_z1_5_10_15": [r["mesh"][k]["f_z1"] for k in ("5", "10", "15")],
                    "conv_y1_5_10_15": [r["mesh"][k]["f_y1"] for k in ("5", "10", "15")],
                    "we91_grms": round(json.load(open(OUT / "ch09_random_response.json"))["we91"]["grms_miles"], 2),  # read from WE 9.1 (review 2026-12-03; was hard-coded 13.72)
                    "imager_ratio_x": r["random_A"]["x"]["grms"] / json.load(open(OUT / "ch09_random_response.json"))["we91"]["grms_miles"],
                    "aocs_inertia_cfg": [0.180, 0.150, 0.060],
                    "fe_inertia_about_origin": r["checks"]["free_free_total_mass"][3:]}
    import math
    r["compare"]["k_osc_N_per_m"] = {n: fe.UNITS[n][0] * (2 * math.pi * fe.UNITS[n][3][0])**2 for n in ("wing_py", "imager", "prop")}
    sh = json.load(open(OUT / "ch10_fe_modeshapes.json"))["energy_shares"]
    r["compare"]["mode_owner"] = [[round(x["f_Hz"], 1)] + sorted(((round(v, 2), k) for k, v in x.items() if k != "f_Hz"), reverse=True)[:2] for x in sh]
    save("ch10_eosat1_fe", r)
    return r


if __name__ == "__main__":
    r = main()
    print("deck shift", r["cg_deck_shift_mm"], "split", r["cg_budget_deck_split_mm"], "fe-split", r["cg_fe_minus_split_mm"])
    for c in r["check_table"]:
        print(c)
    print(r["compare"])

