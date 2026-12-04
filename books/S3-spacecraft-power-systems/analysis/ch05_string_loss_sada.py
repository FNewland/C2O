#!/usr/bin/env python3
"""S3 ch. 5 -- one string lost and a stuck SADA (WE5.3, Fig. 5.3).

Closed-form/quadrature generation for the ECSS one-string-lost case and for
a seized solar array drive, at the worst-generation beta, 3-year EOL, and the
same cases ticked through the production simulator (sim/tools/power_budget.py
run_profile, nominal profile) with the simulator's own failure injections:

  solar_array_partial array=A magnitude=1   (simulator 'string A' = +X, +Y, +Z faces + +Y wing)
  sada_stuck angle_deg=theta

The simulator is only read and run, never edited.  Writes
analysis/out/ch05_string_loss_sada.json.
"""
from __future__ import annotations

import json
import math
import sys
from datetime import timedelta

import numpy as np

import ch05_orbit_power as op

SIM = op.REPO / "sim"
sys.path.insert(0, str(SIM / "tools"))
import power_budget as pb  # noqa: E402

LOAD = 22.9
b, f, K = op.BETA_WORST, op.F_WORST, op.K_EOL
out = {}


def rec(k, v, unit, note=""):
    out[k] = {"value": v, "unit": unit, "note": note}
    print(f"{k:<44s} {v:>10.4g} {unit:<5s} {note}")


nominal = op.total(op.gen_numeric(b, f, K))
rec("gen_nominal_EOL_worst", nominal, "W")
# ECSS 'one string': one 18-cell wing string = half of one wing
g1 = op.total(op.gen_numeric(b, f, K, area_scale={"wpy": 0.5}))
rec("gen_one_wing_string_lost", g1, "W")
rec("loss_one_wing_string", nominal - g1, "W")
rec("ratio_one_wing_string", g1 / LOAD, "", "gen / nominal load 22.9 W")
# a +-X body string (18 of the 19 cells on the face) lost: worst body string
g1x = op.total(op.gen_numeric(b, f, K, area_scale={"px": 18 / 19}))  # placeholder check
# body faces: loss of the whole +X face string
g_px = op.total(op.gen_numeric(b, f, K, area_scale={"px": 0.0}))
rec("gen_px_face_lost", g_px, "W")
# simulator string A (half the array)
gA = op.total(op.gen_numeric(b, f, K, area_scale={"px": 0, "py": 0, "pz": 0, "wpy": 0}))
rec("gen_sim_stringA_lost", gA, "W")
rec("ratio_sim_stringA_lost", gA / LOAD, "")
# body only
gB = op.total(op.gen_numeric(b, f, K, wing="none"))
rec("gen_body_only_EOL", gB, "W")
rec("gen_body_only_BOL", op.total(op.gen_numeric(b, f, op.K_BOL, wing="none")), "W")

# stuck SADA, physical model (cells on one face), sweep of seize angle
thetas = np.arange(-180, 181, 5)
phys = [op.total(op.gen_numeric(b, f, K, wing="stuck_phys", theta_deg=t, n=3600)) for t in thetas]
wing_track = op.gen_numeric(b, f, K)
wtrack = wing_track["wpy"] + wing_track["wmy"]
wphys = [p - gB for p in phys]
rec("wing_track_W", wtrack, "W")
i_best, i_worst = int(np.argmax(phys)), int(np.argmin(phys))
rec("stuck_phys_best_theta", float(thetas[i_best]), "deg", "normal toward zenith = facing orbit noon")
rec("stuck_phys_best_gen", phys[i_best], "W")
rec("stuck_phys_best_wing_loss_frac", 1 - wphys[i_best] / wtrack, "")
rec("stuck_phys_worst_theta", float(thetas[i_worst]), "deg")
rec("stuck_phys_worst_gen", phys[i_worst], "W")
rec("stuck_phys_worst_wing_loss_frac", 1 - wphys[i_worst] / wtrack, "")
rec("stuck_phys_mean_gen", float(np.mean(phys[:-1])), "W", "uniform seize angle")
rec("stuck_phys_mean_wing_loss_frac", 1 - float(np.mean(wphys[:-1])) / wtrack, "")
# fraction of seize angles for which gen < load
rec("stuck_phys_frac_angles_below_load", float(np.mean(np.array(phys[:-1]) < LOAD)), "")
# simulator branch as coded (back-to-back, rotation about z)
simcoded = {t: op.total(op.gen_numeric(b, f, K, wing="stuck_sim", theta_deg=t)) for t in (0, 45, 90)}
for t, g in simcoded.items():
    rec(f"stuck_simcode_theta{t}_gen", g, "W")
    rec(f"stuck_simcode_theta{t}_wing_loss_frac", 1 - (g - gB) / wtrack, "")
for t in (0, 90):
    rec(f"stuck_simcode_theta{t}_total_loss_frac", 1 - simcoded[t] / nominal, "", "manual 01_eps.md says ~36 %")
rec("stuck_phys_best_total_loss_frac", 1 - phys[i_best] / nominal, "")
rec("stuck_phys_worst_total_loss_frac", 1 - phys[i_worst] / nominal, "")
flat = [float(t) for t, g in zip(thetas, phys) if g > phys[i_best] - 0.01]
rec("stuck_phys_best_theta_lo", min(flat), "deg")
rec("stuck_phys_best_theta_hi", max(flat), "deg")
# mitigation: re-point the spacecraft so the frozen wing normal faces the Sun (wings only, normal incidence)
rec("wing_sunpoint_gen_wings_only", 0.240 * K * (1 - f), "W", "orbit average, wings at normal incidence")
out["sweep"] = {"theta": thetas.tolist(), "phys": phys}

# orbit profiles for Fig. 5.3 (instantaneous power vs phase)
prof = {}
phis = np.linspace(-180, 180, 721)
for label, wing, th in (("track", "track", 0), ("stuck_noon", "stuck_phys", 90),
                        ("stuck_dawn", "stuck_phys", 0), ("stuck_midnight", "stuck_phys", -90)):
    vals = []
    for ph in phis:
        # single-point evaluation: reuse quadrature with a 1-sample window
        bb = math.radians(b)
        p = math.radians(ph)
        if abs(p) >= math.pi * (1 - f):
            vals.append(0.0)
            continue
        s = (math.cos(bb) * math.sin(p), math.sin(bb), math.cos(bb) * math.cos(p))
        sp = op.sp
        body = (sp["px_area_m2"] * max(0, s[0]) + sp["mx_area_m2"] * max(0, -s[0])
                + sp["my_area_m2"] * max(0, -s[1]) + sp["py_area_m2"] * max(0, s[1])
                + sp["pz_area_m2"] * max(0, s[2]))
        if wing == "track":
            il = math.sqrt(1 - s[1] ** 2)
        else:
            t = math.radians(th)
            il = max(0.0, math.cos(t) * s[0] + math.sin(t) * s[2])
        vals.append(K * (body + 0.240 * il))
    prof[label] = vals
out["profiles"] = {"phase_deg": phis.tolist(), **prof}

# ---------------- simulator runs (read-only use of sim/)
cfg = pb.load_configs(SIM / "configs" / "eosat1")
_, epoch = pb.build_propagator(cfg["orbit"])
sweep = pb.beta_sweep(cfg["orbit"], epoch, days=365)
worst = max(sweep, key=lambda x: abs(x["beta_deg"]))
cstats = pb.contact_stats(cfg["orbit"], cfg["simulation"], epoch)
ep = epoch + timedelta(days=worst["day"])
_orig = pb._make_models


def run_with(inject):
    def mm(c, eol):
        e, t = _orig(c, eol)
        if inject:
            name, kw = inject
            e.inject_failure(name, **kw)
        return e, t
    pb._make_models = mm
    try:
        return pb.run_profile(cfg, "nominal", ep, 4, True, cstats)
    finally:
        pb._make_models = _orig


for label, inj in (("none", None),
                   ("stringA", ("solar_array_partial", {"magnitude": 1.0, "array": "A"})),
                   ("stuck0", ("sada_stuck", {"angle_deg": 0.0})),
                   ("stuck90", ("sada_stuck", {"angle_deg": 90.0}))):
    r = run_with(inj)
    rec(f"sim_{label}_gen", r["gen_avg_w"], "W", f"beta {worst['beta_deg']:.1f}")
    rec(f"sim_{label}_load", r["load_avg_w"], "W")
    rec(f"sim_{label}_socmin", r["soc_min"], "%")
    rec(f"sim_{label}_shed", r["shed_events"], "")

json.dump(out, open(op.HERE / "out" / "ch05_string_loss_sada.json", "w"), indent=1)
