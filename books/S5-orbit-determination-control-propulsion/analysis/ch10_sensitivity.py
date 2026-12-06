#!/usr/bin/env python3
"""S5 Ch 10: sensitivity of the EOSAT-1 Delta-v budget to drag (density factor k and ballistic coefficient B).

Drag make-up scales as k * (77.9 / B) on the design line (da/dt and a_D are linear in rho/B). The
non-drag lines (6.1 m/s) and the disposal (34.32 m/s) are held, except where an option says otherwise.
Areas from geometry.yaml: body ram face (+X) 0.226 x 0.366 m; wings 4 panels of 0.209 x 0.342 m on a
single-axis drive about body Y (= orbit normal in the nominal attitude); a Sun-tracking wing presents
on average 2/pi of its area to the flow. Natural-lifetime scaling: for circular orbit-averaged decay
with a fixed density profile, lifetime is proportional to B (da/dt = -rho v a / B), so prop.yaml's
5.0 yr (mean) and 14.2 yr (solar minimum) at B = 77.9 scale by B/77.9. Tumbling mean projected area
of a convex body is a quarter of its surface area, of a thin plate half its one-side area.

Iodine baseline (2026-12-04): the totals use the low-thrust lines of ch10_budget.py (eccentricity and
disposal divided by their arc efficiencies). For each option the script also computes the iodine
needed by two models (rocket equation plus 12 mg per start; the simulator's 213 mg per arc [SIM],
design note 11.1), total impulse, firing hours and cycles against the published ratings, and the
break-even drag rate for each limit. The former monopropellant capabilities (mean Isp, blowdown,
5 g floor) are kept under 'former' for the comparison in the text.
Run: python3 -I ch10_sensitivity.py
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ch09_common import (load_yaml, dump, iodine, ARC_S, STARTUP_LOSS_KG, RATED_IMPULSE_NS,
                         RATED_HOURS, QUAL_CYCLES)

b = json.loads((Path(__file__).resolve().parent / "ch10_budget_out.json").read_text())
bi = b["iodine"]
drag1 = b["drag_rate_m_s_per_yr"]
other_imp = 3.0 + 0.6 + 1.0 + 1.5
disp_imp = b["lines"]["End-of-life disposal 513 -> 390 km perigee"]
other = sum(v["low_thrust"] for k, v in bi["lines"].items()
            if not k.startswith("Drag") and not k.startswith("End-of-life"))
disp = bi["lines"]["End-of-life disposal 513 -> 390 km perigee"]["low_thrust"]
F = b["factor"]
fo = b["former"]
cap_m, cap_b, cap_f = fo["cap_mean_isp"], fo["cap_blowdown"], fo["cap_blowdown_5g_floor"]
io = iodine()
dv_arc = bi["dv_per_arc_m_s"]
geo = load_yaml("geometry.yaml")
bx, by, bz = geo["bus"]["size_m"]
A_body = by * bz
A_wings = sum(w["panels"] * w["panel_size_m"][0] * w["panel_size_m"][1] for w in geo["wings"])
CD, m_wet, m_dry = 2.2, 12.4, 12.0   # 12.4: the wet mass B was derived on (kept so B and the lifetimes hold)
A_cfg = m_dry / (CD * 77.9)
A_track = A_body + A_wings * 2 / math.pi
S_bus = 2 * (bx * by + bx * bz + by * bz)
A_tumble = S_bus / 4 + A_wings / 2


def total(drag_per_yr, years=2, disposal=disp):
    """Low-thrust total with margins (iodine baseline)."""
    return (years * drag_per_yr + other + disposal) * F


def total_imp(drag_per_yr, years=2, disposal=disp_imp):
    """Impulsive total with margins (former baseline)."""
    return (years * drag_per_yr + other_imp + disposal) * F


def iodine_case(tot):
    arcs = tot / dv_arc
    m_rocket = io["m0"] * (1 - math.exp(-tot / io["ve"])) + arcs * STARTUP_LOSS_KG + io["m_res"]
    m_sim = arcs * bi["sim_mg_per_arc"] * 1e-6 + io["m_res"]
    I = io["m0"] * tot
    h = I / io["F"] / 3600
    return {"total_m_s": tot, "arcs": arcs, "iodine_rocket_kg": m_rocket, "iodine_sim_kg": m_sim,
            "load_over_sim": io["m_p"] / m_sim, "impulse_Ns": I, "impulse_frac": I / RATED_IMPULSE_NS,
            "fire_h": h, "fire_frac": h / RATED_HOURS, "cycles_over_qual": arcs / QUAL_CYCLES,
            "life_test_cycles_1p5": 1.5 * arcs}


out = {"A_cfg_m2": A_cfg, "A_body_m2": A_body, "A_wings_m2": A_wings, "A_track_mean_m2": A_track,
       "A_tumble_m2": A_tumble}
cases = {"configured": 77.9, "body_only_wet": m_wet / (CD * A_body),
         "tracking_wet": m_wet / (CD * A_track), "tumbling_dry": m_dry / (CD * A_tumble)}
out["B"] = cases
out["drag_per_yr"] = {k: drag1 * 77.9 / Bv for k, Bv in cases.items()}
out["lifetime_scaled_yr"] = {k: {"mean": 5.0 * Bv / 77.9, "solar_min": 14.2 * Bv / 77.9}
                             for k, Bv in cases.items()}
# break-even drag rate, iodine baseline: each limit converted to a largest low-thrust total
usable_sim_arcs = (io["m_p"] - io["m_res"]) / (bi["sim_mg_per_arc"] * 1e-6)
limits = {"capability_after_losses": bi["cap_after_residual_and_startup_m_s"],
          "iodine_at_sim_213mg_per_arc": usable_sim_arcs * dv_arc,
          "rated_firing_hours_1500h": RATED_HOURS * 3600 * io["F"] / io["m0"],
          "rated_impulse_5500Ns": RATED_IMPULSE_NS / io["m0"]}
out["breakeven_iodine"] = {}
for name, cap in limits.items():
    d_max = (cap / F - other - disp) / 2
    out["breakeven_iodine"][name] = {"total_max_m_s": cap, "drag_per_yr_max": d_max,
                                     "k_max": d_max / drag1, "B_min": 77.9 * drag1 / d_max}
# break-even drag rate, former baseline
fbe = {}
for name, cap in (("mean", cap_m), ("blowdown", cap_b), ("floor", cap_f)):
    d_max = (cap / F - other_imp - disp_imp) / 2
    fbe[name] = {"drag_per_yr_max": d_max, "k_max": d_max / drag1, "B_min": 77.9 * drag1 / d_max}
# density factor 1.5
out["k1p5"] = {"drag_per_yr": 1.5 * drag1, "total": total(1.5 * drag1), **iodine_case(total(1.5 * drag1)),
               "former_total": total_imp(1.5 * drag1),
               "former_margin_mean": cap_m - total_imp(1.5 * drag1),
               "former_margin_bd": cap_b - total_imp(1.5 * drag1)}
# options for the design-review finding
dt = out["drag_per_yr"]["tracking_wet"]
db = out["drag_per_yr"]["body_only_wet"]
opts = {
    "A_configured": total(drag1),
    "B_tracking_maintain_with_disposal": total(dt),
    "C_tracking_maintain_no_disposal": total(dt, disposal=0.0),
    "D_body_only_feathered_with_disposal": total(db),
    "E_tracking_maintain_1yr_no_disposal": total(dt, years=1, disposal=0.0),
}
out["options_total"] = opts
out["options_iodine"] = {k: iodine_case(x) for k, x in opts.items()}
out["options_margin_iodine"] = {k: bi["cap_after_residual_and_startup_m_s"] - x for k, x in opts.items()}
fopts = {
    "A_configured": total_imp(drag1),
    "B_tracking_maintain_with_disposal": total_imp(dt),
    "C_tracking_maintain_no_disposal": total_imp(dt, disposal=0.0),
    "D_body_only_feathered_with_disposal": total_imp(db),
    "E_tracking_maintain_1yr_no_disposal": total_imp(dt, years=1, disposal=0.0),
}
out["former"] = {"breakeven": fbe, "options_total": fopts,
                 "options_margin_mean": {k: cap_m - x for k, x in fopts.items()},
                 "options_margin_bd": {k: cap_b - x for k, x in fopts.items()}}
# power indication for feathered (zenith-facing) wings vs tracking: (1/pi) / (1 - f_ecl)
f_ecl = 0.372
out["power_ratio_feathered_vs_tracking"] = (1 / math.pi) / (1 - f_ecl)
out["power_feathered_W_indicative"] = 45.1 * out["power_ratio_feathered_vs_tracking"]
# drag make-up for the series solar-activity cases, density at 513 km from Chapter 5's NRLMSIS 2.1 run
ch5 = Path(__file__).resolve().parent / "ch05_lifetime_out.json"
if ch5.exists():
    c5 = json.loads(ch5.read_text())
    out["f107_cases"] = {f: {"rho": c5[f"rho_msis_F{f}_513"],
                             "drag_per_yr_B77p9": drag1 * c5[f"rho_msis_F{f}_513"] / 6.45e-13,
                             "drag_per_yr_Bgeo": drag1 * c5[f"rho_msis_F{f}_513"] / 6.45e-13 * 77.9 / cases["tracking_wet"]}
                         for f in (70, 140, 200)}
dump("ch10_sensitivity", out)
print(json.dumps(out, indent=1))
