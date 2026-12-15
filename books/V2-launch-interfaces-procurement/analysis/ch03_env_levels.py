#!/usr/bin/env python3
"""V2 Chapter 3 -- The launch environment as an interface.

Every number of Chapter 3. The random-vibration arithmetic uses the C2O tool
`tools/testlevels` (T5, MIT) and checks it with an independent log-log
integration written here (the method of 00_baseline_check.py).

  1. Random: grms of the SpaceX rideshare MPE, MPE + 3 dB, GEVS workmanship and
     the series protoflight envelope; enveloping margin GEVS-workmanship vs
     MPE + 3 dB; velocity and displacement rms; Miles and exact SDOF responses.
  2. Quasi-static: inertial loads at 10 g / 17 g and rail-end bearing stress.
  3. Sine: displacement at 5 Hz and the stroke-limited crossover.
  4. Acoustic: rms pressure of the 139.3 dB overall level.
  5. Shock: slope and pseudo-velocity of the LV MPE and separation-system limit.
  6. Venting: internal over-pressure of a vented volume under the fairing
     pressure decay (compressible orifice model; incompressible check).
Inputs: [SXRPUG] Tables 4-1, 4-2, 4-3/4-4, 4-5, 4-6, Sec. 4.1.8; GEVS workmanship
(GSFC-STD-7000B Table 2.4-4); prop.yaml masses; S1 extensions E-07/E-10/E-12.
Run: python3 ch03_env_levels.py
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / "tools" / "testlevels" / "src"))
from c2o_testlevels import PSD, random_level, miles, sdof_grms, workmanship  # noqa: E402

prop = yaml.safe_load((REPO / "sim/configs/eosat1/subsystems/prop.yaml").read_text(encoding="utf-8"))
G0 = 9.80665
R = {}


def rec(k, v, unit, note=""):
    R[k] = {"value": v, "unit": unit, "note": note}


# ------------------------------------------------------------- 1. random
bp_mpe = [(20, 0.01), (50, 0.015), (700, 0.015), (800, 0.03), (925, 0.03), (2000, 0.00644)]
bp_wm = [(20, 0.01), (80, 0.04), (500, 0.04), (2000, 0.01)]
mpe = PSD.from_points(bp_mpe)
pf_env = random_level(mpe, "protoflight", "gevs")       # max(MPE+3dB, workmanship)
wm = workmanship("gevs") if callable(workmanship) else None
wm = PSD.from_points(bp_wm)
mpe3 = PSD.from_points([(f, 2 * a) for f, a in bp_mpe])


def grms_ll(bp):
    tot = 0.0
    for (f1, a1), (f2, a2) in zip(bp[:-1], bp[1:]):
        m = math.log(a2 / a1) / math.log(f2 / f1)
        tot += a1 * f1 * math.log(f2 / f1) if abs(m + 1) < 1e-12 else a1 / (m + 1) * f1 * ((f2 / f1) ** (m + 1) - 1)
    return math.sqrt(tot)


rec("rv.grms_MPE", round(mpe.grms(), 2), "grms", f"tool; own log-log {grms_ll(bp_mpe):.3f}; published 5.57")
rec("rv.grms_MPE_plus3dB", round(mpe3.grms(), 2), "grms", f"x sqrt(2) check {grms_ll(bp_mpe)*math.sqrt(2):.3f}")
rec("rv.grms_GEVS_WM", round(wm.grms(), 2), "grms", f"own {grms_ll(bp_wm):.3f}; GEVS prints 6.8")
rec("rv.grms_PF_envelope", round(pf_env.grms, 2), "grms", "series baseline 8.19 (S1 E-03)")
rec("rv.wm_governs_band", [round(a, 1) for a in pf_env.workmanship_bands_hz[0]], "Hz", "band where workmanship sets the envelope")
rec("rv.grms_quadrature_bound", round(math.hypot(mpe3.grms(), wm.grms()), 2), "grms", "envelope must lie below this")
ff = np.logspace(math.log10(20), math.log10(2000), 20001)
ratio_db = 10 * np.log10(wm(ff) / mpe3(ff))
k = int(ratio_db.argmin())
rec("rv.WM_minus_PF_min_dB", round(float(ratio_db[k]), 2), "dB", f"at {ff[k]:.0f} Hz")
rec("rv.WM_minus_PF_min_freq", round(float(ff[k])), "Hz", "")
rec("rv.WM_minus_PF_max_dB", round(float(ratio_db.max()), 2), "dB", f"at {ff[ratio_db.argmax()]:.0f} Hz")
pos = ff[ratio_db >= 0]
rec("rv.WM_covers_PF_band", [round(float(pos.min()), 1), round(float(pos.max()), 1)], "Hz",
    "only band where workmanship alone covers MPE + 3 dB (elsewhere it falls short)")
rec("rv.WM_at_925", round(0.04 * 500 / 925, 4), "g2/Hz", "-3 dB/oct roll-off from 0.04 at 500 Hz")
# envelope breakpoints for the figure/text
rec("rv.PF_env_breakpoints", [(round(s[0], 1), round(s[1], 4)) for s in pf_env.psd.segments] +
    [(round(pf_env.psd.segments[-1][2], 1), round(pf_env.psd.segments[-1][3], 5))], "Hz, g2/Hz", "")
for name, p in (("MPE", mpe), ("PF_env", pf_env.psd)):
    rec(f"rv.vrms_{name}", round(p.velocity_rms() * 1000, 1) if hasattr(p, "velocity_rms") else None, "mm/s", "")
    rec(f"rv.xrms_{name}", round(p.displacement_rms() * 1000, 3) if hasattr(p, "displacement_rms") else None, "mm", "")
# numeric check of the envelope grms
rec("rv.check_PF_env_trapz", round(math.sqrt(np.trapezoid(pf_env.psd(ff), ff)), 2), "grms", "trapezoid, 20 001 log points")
# SDOF responses (Q = 10, S1 E-12)
cases = [("panel 150 Hz, MPE", mpe, 150), ("mode 924 Hz, MPE", mpe, 924), ("mode 924 Hz, PF env", pf_env.psd, 924),
         ("imager 300 Hz, PF env", pf_env.psd, 300), ("stowed wing 47.6 Hz, PF env", pf_env.psd, 47.6)]
for lab, p, fn in cases:
    gm = miles(p, fn, 10)
    gx = sdof_grms(p, fn, 10)
    rec(f"sdof.miles[{lab}]", round(gm, 2), "grms", f"exact SDOF integral {gx:.2f}; 3-sigma {3*gm:.1f} g")
rec("sdof.check_limit_fn_to_0", round(miles(mpe, 20, 10), 2), "grms", "Miles at 20 Hz: small, quasi-static limit")
# segment contributions of the MPE (hand-integration table)
segs = []
for (f1, a1), (f2, a2) in zip(bp_mpe[:-1], bp_mpe[1:]):
    N = 10 * math.log10(a2 / a1) / math.log2(f2 / f1)
    mexp = math.log(a2 / a1) / math.log(f2 / f1)
    area = a1 * f1 * math.log(f2 / f1) if abs(mexp + 1) < 1e-12 else a1 / (mexp + 1) * f1 * ((f2 / f1) ** (mexp + 1) - 1)
    segs.append((f1, f2, round(N, 2), round(mexp, 3), round(area, 3)))
rec("rv.MPE_segments", segs, "(f1, f2, dB/oct, m, g2)", f"sum {sum(x[4] for x in segs):.3f} g2")
# problem 2: 6 dB notch at a 924 Hz mode under the PF envelope
g_notch = miles(pf_env.psd, 924, 10) * math.sqrt(10 ** (-6 / 10))
rec("prob.notch6dB_924_response", round(g_notch, 2), "grms", "Miles scales with sqrt(ASD)")
rec("prob.notch6dB_input_level", round(0.06 * 10 ** (-0.6), 4), "g2/Hz", "0.06 g2/Hz less 6 dB")
rec("prob.notch_vs_MPE_at_924", round(10 * math.log10(0.06 * 10 ** (-0.6) / 0.03), 2), "dB", "notched input relative to MPE")
# problem 1: flat spectrum
rec("prob.flat_0.04_20_2000", round(math.sqrt(0.04 * 1980), 2), "grms", "sqrt(0.04 x 1980)")
rec("prob.flat_tool_check", round(PSD.from_points([(20, .04), (2000, .04)]).grms(), 2), "grms", "")
# problem 5: envelope of two launchers -- MPE and a hypothetical second MPE (Vega-like flat 0.02 to 1000 Hz then -6 dB/oct)
bp_b = [(20, 0.005), (100, 0.02), (1000, 0.02), (2000, 0.005)]
from c2o_testlevels import psd_envelope  # noqa: E402
env2 = psd_envelope([mpe, PSD.from_points(bp_b)])
rec("prob.two_launcher_envelope", round(env2.grms(), 2), "grms",
    f"envelope of RPUG MPE and an illustrative second MPE ({PSD.from_points(bp_b).grms():.2f} grms)")

# ------------------------------------------------------------- 2. quasi-static
m = prop["sc_dry_mass_kg"] + prop["propellant_mass_kg"]
Fa, Fl = m * 10 * G0, m * 17 * G0
rec("qs.axial_force", round(Fa), "N", "12.378 kg x 10 g")
rec("qs.lateral_force", round(Fl), "N", "12.378 kg x 17 g")
A_end = 6.5e-3 ** 2
sig_end = Fa / 4 / A_end
rec("qs.rail_end_stress", round(sig_end / 1e6, 2), "MPa", "four 6.5 x 6.5 mm rail ends; S1 H6.7 7.20 MPa")
rec("qs.rail_end_MoS_yield", round(503e6 / (1.65 * sig_end) - 1, 0), "-",
    "[ASSUMPTION sy = 503 MPa, 7075 typical]; yield design factor 1.65 (S1 H6.2); agrees with S1 H6.7 MoS_y = 41")
rec("qs.rail_end_ratio_unfactored", round(503e6 / sig_end - 1, 0), "-", "allowable/applied - 1 without factors")
rec("qs.lateral_over_clamp_min", round(Fl / 1431, 2), "-", "lateral limit load / EXOpod 6U clamp force at minimum rail size (1431 N)")
rec("qs.lateral_over_clamp_max", round(Fl / 4365, 2), "-", "at maximum rail size (4365 N)")
# problem 4: per rail (four rails share equally, axial)
rec("prob.axial_per_rail", round(Fa / 4), "N", "")

# ------------------------------------------------------------- 3. sine
for f in (5.0, 10.0, 100.0):
    x = 1.5 * G0 / (2 * math.pi * f) ** 2
    rec(f"sine.disp_peak_1.5g_{int(f)}Hz", round(x * 1000, 2), "mm", "x = a/(2 pi f)^2")
x_lim = 12.7e-3
rec("sine.crossover_1.4g_12.7mm", round(math.sqrt(1.4 * G0 / x_lim) / (2 * math.pi), 2), "Hz",
    "stroke 25.4 mm p-p [ASSUMPTION typical shaker]")
rec("sine.crossover_1.5g_12.7mm", round(math.sqrt(1.5 * G0 / x_lim) / (2 * math.pi), 2), "Hz", "")

# ------------------------------------------------------------- 4. acoustic
p_rms = 20e-6 * 10 ** (139.3 / 20)
rec("ac.p_rms_OASPL", round(p_rms), "Pa", "139.3 dB re 20 uPa")
rec("ac.force_on_X_face", round(p_rms * 0.366 * 0.226, 1), "N rms", "366 x 226 mm face, in-phase bound")

# ------------------------------------------------------------- 5. shock
lv = [(100, 30), (1000, 1000), (10000, 1000)]
sep = [(100, 30), (1950, 2850), (10000, 2850)]
sl_lv = 20 * math.log10(1000 / 30) / math.log2(1000 / 100)
sl_sep = 20 * math.log10(2850 / 30) / math.log2(1950 / 100)
rec("sh.slope_LV", round(sl_lv, 2), "dB/oct", "100-1000 Hz")
rec("sh.slope_sep", round(sl_sep, 2), "dB/oct", "100-1950 Hz")
rec("sh.sep_over_LV_at_1950", round(20 * math.log10(2850 / 1000), 2), "dB", "")
for nm, (f, a) in (("LV_knee", (1000, 1000)), ("sep_knee", (1950, 2850))):
    rec(f"sh.PV_{nm}", round(a * G0 / (2 * math.pi * f), 2), "m/s", "pseudo-velocity = SRS g0/(2 pi f)")

# ------------------------------------------------------------- 6. venting
Rg, T, gam, Cd = 287.05, 293.15, 1.4, 0.6
V_env = 0.100 * 0.226 * 0.366
V_free = 0.5 * V_env      # [ASSUMPTION: half the envelope is free gas volume]
rec("vent.V_envelope", round(V_env * 1e3, 2), "L", "")
rec("vent.V_free", round(V_free * 1e3, 2), "L", "[ASSUMPTION 50 %]")


def mdot(A, pin, pout):
    if pin <= pout:
        return 0.0
    pr = pout / pin
    crit = (2 / (gam + 1)) ** (gam / (gam - 1))
    if pr <= crit:
        return Cd * A * pin * math.sqrt(gam / (Rg * T)) * (2 / (gam + 1)) ** ((gam + 1) / (2 * (gam - 1)))
    return Cd * A * pin * math.sqrt(2 * gam / (Rg * T * (gam - 1)) * (pr ** (2 / gam) - pr ** ((gam + 1) / gam)))


def run(A, rate, V=V_free, p0=101325.0, dt=1e-3, tend=60.0):
    pin, t, dpmax, pmax_rel = p0, 0.0, 0.0, 0.0
    while t < tend:
        pout = max(p0 - rate * t, 10.0)
        dp = pin - pout
        dpmax = max(dpmax, dp)
        pin -= mdot(A, pin, pout) * Rg * T / V * dt
        t += dt
    return dpmax


for A_mm2 in (1.0, 5.0, 10.0, 50.0):
    for rate in (2.8e3, 4.5e3):
        d = run(A_mm2 * 1e-6, rate)
        rec(f"vent.dpmax[A={A_mm2} mm2, {rate/1e3} kPa/s]", round(d), "Pa", f"V/A = {V_free/(A_mm2*1e-6):.0f} m")
# incompressible check at lift-off conditions, A = 10 mm2
Q = V_free * 2.8e3 / 101325
dp_inc = 1.2 / 2 * (Q / (Cd * 10e-6)) ** 2
rec("vent.check_incompressible_t0_10mm2", round(dp_inc), "Pa", "rho/2 (V |dp/dt| /(p Cd A))^2 at 1 atm")
rec("vent.sealed_bound", 101325, "Pa", "a sealed volume ends with 1 atm across its walls")

(HERE / "ch03_results.json").write_text(json.dumps(R, indent=2, default=str))
w = max(len(x) for x in R)
for kk, v in R.items():
    print(f"{kk:<{w}}  {v['value']!s:>24} {v['unit']:<9} {v['note']}")
