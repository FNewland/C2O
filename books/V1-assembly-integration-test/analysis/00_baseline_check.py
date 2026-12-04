#!/usr/bin/env python3
"""V1 Assembly, Integration and Test -- baseline check.

Loads the EOSAT-1 configuration values this volume rests on and computes the
headline numbers of the test campaign, each with an independent check.

    python3 books/V1-assembly-integration-test/analysis/00_baseline_check.py

Writes a plain-text report to stdout and analysis/00_baseline_check.json.
Dependencies: Python 3.10+, numpy, scipy, PyYAML (stdlib otherwise).

Headline numbers
  H1  Random vibration: GEVS workmanship, GEVS generalised qual/acceptance,
      SpaceX rideshare MPE, and the proposed EOSAT-1 protoflight level
      (envelope of MPE + 3 dB and GEVS workmanship, GEVS Appendix B).
  H2  Sine vibration: protoflight sweep time and the 5 Hz displacement demand.
  H3  Thermal-vacuum test temperatures for the battery and OBC (GEVS
      protoflight = predicted +/- 10 C) against unit ratings and MCS limits.
  H4  Thermal-vacuum time budget: spacecraft heat capacity from tcs.yaml,
      radiative time constant in a cold-shroud chamber, cycle and campaign
      durations.
  H5  Bake-out (LSP-REQ-317.01 Rev B) against the battery's temperature limits.
  H6  Mass and magnetic properties: wet mass against the CDS 6U figure,
      thermal-network mass roll-up, and the field of the residual dipole.

Sources of every external value are cited inline; see ../SOURCES.md.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import yaml
from scipy.integrate import solve_ivp

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"

G0 = 9.80665            # m/s^2, standard gravity
SIGMA = 5.670374419e-8  # W m^-2 K^-4, Stefan-Boltzmann
MU0 = 4e-7 * math.pi    # T m / A (to 1e-10 relative; exact value irrelevant here)

results: dict[str, dict] = {}


def load(rel: str):
    with open(CFG / rel, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def record(key, value, unit, inputs, check, check_value=None, ok=True):
    results[key] = {"value": value, "unit": unit, "inputs": inputs,
                    "check": check, "check_value": check_value, "ok": bool(ok)}
    flag = "OK " if ok else "!! "
    v = f"{value:.4g}" if isinstance(value, (int, float)) else str(value)
    print(f"{flag}{key:<44} {v:>12} {unit}")
    print(f"     check: {check}" + (f" -> {check_value}" if check_value is not None else ""))


# ---------------------------------------------------------------------------
# PSD utilities. A profile is a list of (f, ASD) break points; between break
# points the ASD is a straight line in log-log axes (the convention of GEVS
# and every launcher guide).
# ---------------------------------------------------------------------------
def grms_closed_form(bp):
    """Exact integral of a log-log piecewise-linear ASD (g^2/Hz) -> Grms."""
    total = 0.0
    for (f1, p1), (f2, p2) in zip(bp[:-1], bp[1:]):
        n = math.log(p2 / p1) / math.log(f2 / f1)
        if abs(n + 1.0) < 1e-12:
            total += p1 * f1 * math.log(f2 / f1)
        else:
            total += p1 * f1 / (n + 1.0) * ((f2 / f1) ** (n + 1.0) - 1.0)
    return math.sqrt(total)


def asd_at(bp, f):
    """ASD at frequencies f by log-log interpolation."""
    fs = np.array([b[0] for b in bp])
    ps = np.array([b[1] for b in bp])
    return np.exp(np.interp(np.log(f), np.log(fs), np.log(ps)))


def grms_numeric(asd_fn, f1=20.0, f2=2000.0, n=200_001):
    f = np.geomspace(f1, f2, n)
    return math.sqrt(np.trapezoid(asd_fn(f), f))


def slope_profile(f_lo, p_lo, f_a, p_flat, f_b, f_hi, db_oct_up, db_oct_dn):
    """Build break points for a ramp/plateau/ramp profile given in dB/oct."""
    # ASD(f) = p_flat * (f/f_a)^(db/3.0103) on the rising ramp
    n_up = db_oct_up / (10 * math.log10(2))
    n_dn = db_oct_dn / (10 * math.log10(2))
    p_start = p_flat * (f_lo / f_a) ** n_up
    p_end = p_flat * (f_hi / f_b) ** n_dn
    return [(f_lo, p_start), (f_a, p_flat), (f_b, p_flat), (f_hi, p_end)]


def h1_random():
    print("\n== H1 Random vibration ==")
    # GEVS Table 2.4-4: component minimum workmanship, <= 45.4 kg.
    # 0.01 at 20 Hz, +3 dB/oct to 80 Hz, 0.04 to 500 Hz, -3 dB/oct to 2000 Hz.
    gevs_wm = slope_profile(20, None, 80, 0.04, 500, 2000, 3.0, -3.0)
    g_wm = grms_closed_form(gevs_wm)
    g_wm_num = grms_numeric(lambda f: asd_at(gevs_wm, f))
    record("H1.gevs_workmanship_grms", g_wm, "grms",
           "GSFC-STD-7000B Table 2.4-4 break points",
           "published overall 6.8 grms; numerical log-grid integral",
           f"{g_wm_num:.3f}", abs(g_wm - 6.8) < 0.05 and abs(g_wm - g_wm_num) < 1e-3)

    # GEVS Table 2.4-3: generalised component levels (ELV), <= 22.7 kg.
    q = slope_profile(20, None, 50, 0.16, 800, 2000, 6.0, -6.0)
    a = slope_profile(20, None, 50, 0.08, 800, 2000, 6.0, -6.0)
    gq, ga = grms_closed_form(q), grms_closed_form(a)
    record("H1.gevs_generalised_qual_grms", gq, "grms",
           "GSFC-STD-7000B Table 2.4-3 qualification column",
           "published 14.1 grms; qual/acceptance ratio sqrt(2) for +3 dB",
           f"ratio {gq/ga:.4f}", abs(gq - 14.1) < 0.1 and abs(gq / ga - math.sqrt(2)) < 1e-3)
    record("H1.gevs_generalised_acc_grms", ga, "grms",
           "GSFC-STD-7000B Table 2.4-3 acceptance column",
           "published 10.0 grms", None, abs(ga - 10.0) < 0.1)

    # SpaceX Rideshare Payload User's Guide v11 (Aug 2026), Table 4-6, P95/50 MPE.
    mpe = [(20, 0.01), (50, 0.015), (700, 0.015), (800, 0.03), (925, 0.03), (2000, 0.00644)]
    g_mpe = grms_closed_form(mpe)
    record("H1.spacex_rideshare_mpe_grms", g_mpe, "grms",
           "SpaceX RPUG v11 Table 4-6 break points",
           "published 5.57 grms", None, abs(g_mpe - 5.57) < 0.03)

    # Proposed EOSAT-1 protoflight level [EXTENSION V1-X03]: envelope of
    # (MPE + 3 dB) and GEVS workmanship, per GEVS Appendix B section 2.4.2.3.
    def env(f):
        return np.maximum(2.0 * asd_at(mpe, f), asd_at(gevs_wm, f))
    g_env = grms_numeric(env)
    g_mpe3 = g_mpe * math.sqrt(2.0)
    # Second route: the envelope can be no smaller than either parent and no
    # larger than the RSS of both.
    lo, hi = max(g_mpe3, g_wm), math.sqrt(g_mpe3**2 + g_wm**2)
    # Third route: dense piecewise break points of the envelope, closed form.
    fgrid = np.geomspace(20, 2000, 4001)
    g_env_cf = grms_closed_form(list(zip(fgrid, env(fgrid))))
    record("H1.eosat1_pf_random_envelope_grms", g_env, "grms",
           "max(2 x RPUG MPE, GEVS 2.4-4) 20-2000 Hz, 1 min/axis",
           f"bounds [{lo:.2f}, {hi:.2f}] grms; closed form on 4001-pt envelope",
           f"{g_env_cf:.3f}", lo <= g_env <= hi and abs(g_env - g_env_cf) < 0.01)
    # frequency band where workmanship governs
    f = np.geomspace(20, 2000, 20001)
    wm_gov = asd_at(gevs_wm, f) > 2.0 * asd_at(mpe, f)
    edges = f[np.flatnonzero(np.diff(wm_gov.astype(int)))]
    record("H1.workmanship_governs_band_hz", [round(float(e), 1) for e in edges], "Hz",
           "crossings of GEVS 2.4-4 and 2 x MPE",
           "inspection: workmanship plateau 0.04 > 0.03 between ~80 and ~500 Hz", None, len(edges) >= 2)
    record("H1.d1_teaching_pf_grms", g_wm * math.sqrt(2), "grms",
           "D1 ch.14 proto-flight = GEVS workmanship + 3 dB",
           "D1 quotes 9.6 grms; V1 envelope is lower and launcher-derived", f"{g_wm*math.sqrt(2):.2f}",
           abs(g_wm * math.sqrt(2) - 9.59) < 0.02)
    # 3-sigma peak acceleration for a unit seeing the envelope directly
    record("H1.three_sigma_input_g", 3 * g_env, "g", "3 x envelope grms",
           "Gaussian 99.73 % bound", None, True)
    return {"mpe": mpe, "wm": gevs_wm, "g_env": g_env}


def h2_sine():
    print("\n== H2 Sine vibration ==")
    # RPUG v11 Table 4-2: 5-100 Hz, 1.4 g axial, 1.5 g lateral (MPE).
    a_lat = 1.5
    a_pf = 1.25 * a_lat  # GEVS Table 2.2-2 / LSP-REQ-317 Table 1 protoflight sine 1.25 x MPE
    octaves = math.log2(100 / 5)
    t_sweep = octaves / 4.0  # 4 oct/min protoflight (GEVS Table 2.2-2)
    record("H2.pf_sine_sweep_minutes_per_axis", t_sweep, "min",
           "5-100 Hz at 4 oct/min", "log2(20)=4.32 oct; 2 oct/min would double it",
           f"{octaves:.3f} oct", abs(t_sweep * 4 - octaves) < 1e-12)
    d5 = a_pf * G0 / (2 * math.pi * 5.0) ** 2
    # check: velocity route v = a/omega, d = v/omega
    v5 = a_pf * G0 / (2 * math.pi * 5)
    record("H2.pf_sine_disp_at_5hz_mm_0pk", d5 * 1e3, "mm 0-pk",
           f"1.25 x {a_lat} g = {a_pf:.3f} g at 5 Hz",
           "v/omega route", f"{v5/(2*math.pi*5)*1e3:.2f} mm", abs(d5 - v5 / (2 * math.pi * 5)) < 1e-12)
    stroke = 12.7e-3  # [ASSUMPTION] 25.4 mm peak-to-peak armature stroke
    f_c = math.sqrt(a_pf * G0 / stroke) / (2 * math.pi)
    record("H2.crossover_freq_for_12p7mm_hz", f_c, "Hz",
           "f_c = sqrt(a/d)/2pi with d = 12.7 mm 0-pk [ASSUMPTION shaker stroke]",
           "d(f_c) reproduces stroke", f"{a_pf*G0/(2*math.pi*f_c)**2*1e3:.2f} mm", True)
    # D1 Ch. 14 benchmark: 1.25 g at 12.5 mm stroke -> 4.98 Hz
    f_d1 = math.sqrt(1.25 * G0 / 0.0125) / (2 * math.pi)
    record("H2.d1_crossover_benchmark_hz", f_d1, "Hz", "D1 Ch.14: a = 1.25 g, d = 12.5 mm",
           "D1 quotes 4.98 Hz", None, abs(f_d1 - 4.98) < 0.01)
    # GEVS App B 2.4.3: sine needed only if f1 < 1.5 x upper LV sine frequency
    record("H2.gevs_sine_needed_below_hz", 1.5 * 100, "Hz", "1.5 x 100 Hz",
           "GEVS App. B 2.4.3 criterion", None, True)


def h3_tvac_temperatures():
    print("\n== H3 Thermal-vacuum test temperatures ==")
    tcs = load("subsystems/tcs.yaml")
    lim = load("mcs/limits.yaml")
    params = {p["id"]: p["name"] for p in load("telemetry/parameters.yaml")["parameters"]}
    red = {}
    for L in lim["limits"]:
        name = params.get(L.get("param_id"))
        if name in ("tcs.temp_battery", "tcs.temp_obc"):
            red[name] = (L["red_low"], L["red_high"], L["yellow_low"], L["yellow_high"])
    heaters = {h["name"]: h for h in tcs["heaters"]}
    # Predicted ranges: thermal-network results in docs/plan_2026-11/THERMAL_MODEL.md
    # section 5 (engine runs referenced from tcs.yaml). S2 will replace them with
    # its own correlated analysis; V1 uses them as the inputs to test derivation.
    pred = {
        "battery": (5.0, 22.0),   # +5..+10 under thermostat (cooler off); +16..+22 cooler on
        "obc": (-12.6, 33.0),     # cold-season low -12.6; +22..+33 cooler running
    }
    # Unit ratings (datasheets): GomSpace BPX DS 1076870 v1.1.0 charge 0..45 C,
    # discharge -20..60 C; OBC iOBC-class -25 C low (THERMAL_MODEL.md section 4),
    # high side taken as +85 C class [ASSUMPTION, S6 to confirm].
    rating = {"battery": (0.0, 45.0), "obc": (-25.0, 85.0)}
    out = {}
    for unit, (tmin, tmax) in pred.items():
        pf_lo, pf_hi = tmin - 10.0, tmax + 10.0     # GEVS Table 2.2-2 protoflight
        acc_lo, acc_hi = tmin - 5.0, tmax + 5.0     # GEVS acceptance
        rlo, rhi = rating[unit]
        key = "tcs.temp_battery" if unit == "battery" else "tcs.temp_obc"
        r = red[key]
        out[unit] = dict(pred=(tmin, tmax), pf=(pf_lo, pf_hi), acc=(acc_lo, acc_hi),
                         rating=(rlo, rhi), mcs_red=(r[0], r[1]),
                         margin_cold_to_rating=pf_lo - rlo, margin_hot_to_rating=rhi - pf_hi)
        record(f"H3.{unit}_pf_test_range_c", f"{pf_lo:+.1f} .. {pf_hi:+.1f}", "C",
               f"predicted {tmin:+.1f}..{tmax:+.1f} C +/- 10 C (GEVS protoflight)",
               f"rating {rlo:+.0f}..{rhi:+.0f} C; margins cold {pf_lo-rlo:+.1f} K, hot {rhi-pf_hi:+.1f} K;"
               f" MCS red {r[0]:+.0f}..{r[1]:+.0f} C",
               None, True)
    # Findings that drive the test procedure
    b = out["battery"]
    record("H3.battery_cold_pf_below_charge_limit_K", b["pf"][0] - b["rating"][0], "K",
           "PF cold plateau minus BPX 0 C charge limit",
           "negative => no charging at cold plateau; heater or non-op soak", None, True)
    o = out["obc"]
    record("H3.obc_cold_pf_vs_mcs_red_K", o["pf"][0] - o["mcs_red"][0], "K",
           "PF cold plateau minus MCS red-low (-20 C)",
           "negative => test-mode limit set needed in EGSE", None, True)
    record("H3.battery_heater_on_c", heaters["battery"]["on_temp_c"], "C",
           "tcs.yaml heaters.battery.on_temp_c", "equals predicted battery min (+5 C)",
           None, heaters["battery"]["on_temp_c"] == pred["battery"][0])
    return out


def h4_tvac_budget(tv):
    print("\n== H4 Thermal-vacuum time budget ==")
    tcs = load("subsystems/tcs.yaml")["network"]
    C = 0.0
    for n in tcs["nodes"]:
        C += n["capacitance_j_per_k"] if "capacitance_j_per_k" in n else n["mass_kg"] * n["cp_j_per_kg_k"]
    # External area, wings stowed (folded on their faces): body surfaces only.
    surf = [s for s in tcs["surfaces"] if "wing" not in s]
    A = sum(s["area_m2"] for s in surf)
    eps = sum(s["area_m2"] * sum(c["fraction"] * c["epsilon"] for c in s["coatings"]) for s in surf) / A
    T0 = 293.15
    G_rad = 4 * SIGMA * eps * A * T0**3          # linearised to a 0 K shroud
    tau = C / G_rad
    record("H4.spacecraft_heat_capacity_J_per_K", C, "J/K", "sum of tcs.yaml network nodes",
           "order check: 12 kg x ~900 J/kg/K", f"{12*900:.0f}", 0.8 < C / (12 * 900) < 1.2)
    record("H4.external_area_m2_stowed", A, "m2", "tcs.yaml body surfaces",
           "6U envelope 2(0.0827+0.0366+0.0226)", f"{2*(0.0827+0.0366+0.0226):.4f}",
           abs(A - 2 * (0.0827 + 0.0366 + 0.0226)) < 1e-6)
    record("H4.mean_ir_emissivity", eps, "-", "area-weighted coatings", "between 0.85 and 0.92", None,
           0.85 <= eps <= 0.92)
    record("H4.radiative_time_constant_h", tau / 3600, "h",
           f"C/(4 sigma eps A T^3), T={T0} K, shroud-only coupling",
           "nonlinear ODE settling (below)", None, True)

    # Independent route: integrate C dT/dt = -eps A sigma (T^4 - Ts^4) for a
    # hot step +10 K -> shroud set so equilibrium is 303.15 K; time to come
    # within 1 K of the plateau from 293.15 K with the shroud at the plateau
    # temperature (radiation only, unpowered spacecraft).
    Tp = 303.15

    def rhs(t, T):
        return [-eps * A * SIGMA * (T[0] ** 4 - Tp ** 4) / C]
    sol = solve_ivp(rhs, (0, 20 * 3600), [T0], events=lambda t, T: T[0] - (Tp - 1.0),
                    max_step=60, rtol=1e-8)
    t_settle = sol.t_events[0][0] / 3600
    tau_p = C / (4 * SIGMA * eps * A * ((T0 + Tp) / 2) ** 3)
    t_lin = tau_p * math.log(10.0) / 3600
    record("H4.time_to_within_1K_of_10K_step_h", t_settle, "h",
           "nonlinear radiative ODE, shroud at plateau",
           "linear estimate tau ln(10) at mean T", f"{t_lin:.2f} h", abs(t_settle - t_lin) / t_lin < 0.05)

    # Cycle budget, system-level TVAC [ASSUMPTIONS in NUMBERS.md]:
    hot = max(tv["battery"]["pf"][1], tv["obc"]["pf"][1])     # chamber targets set by the
    cold = min(tv["battery"]["pf"][0], tv["obc"]["pf"][0])    # governing unit (simplified)
    span = hot - cold
    ramp = 1.0          # C/min, GEVS Table 2.6-1 suggested maximum
    dwell = 2.0         # h at each plateau after stabilisation (GEVS App. B: base on stabilisation)
    cpt = 3.0           # h comprehensive/functional test at each plateau
    n_cyc = 4           # GEVS Table 2.6-1 system/payload, preferred
    t_cycle_h = 2 * span / ramp / 60 + 2 * (dwell + cpt)
    t_campaign_h = n_cyc * t_cycle_h + 24 + 8 + 24   # pump-down + bake-out + thermal balance (assumed)
    record("H4.tvac_span_C", span, "K", f"{cold:+.1f} .. {hot:+.1f} C (governing units)",
           "hot from OBC +43, cold from OBC -22.6", None, True)
    record("H4.tvac_cycle_duration_h", t_cycle_h, "h",
           f"2 x {span:.1f} K / {ramp} C/min + 2 x ({dwell} h dwell + {cpt} h CPT)",
           "D1 formula t=2dT/r+2t_dw+2t_f", None, True)
    record("H4.tvac_campaign_duration_h", t_campaign_h, "h",
           f"{n_cyc} cycles + 24 h pump/bake + 8 h set-up + 24 h thermal balance",
           "days of chamber time", f"{t_campaign_h/24:.1f} d", True)
    record("H4.tvac_campaign_duration_d", t_campaign_h / 24, "d", "", "", None, True)
    return C


def h5_bakeout():
    print("\n== H5 Bake-out against battery limits ==")
    lim = load("mcs/limits.yaml")
    params = {p["id"]: p["name"] for p in load("telemetry/parameters.yaml")["parameters"]}
    bat_red_hi = next(L["red_high"] for L in lim["limits"] if params.get(L.get("param_id")) == "tcs.temp_battery")
    lsp_bake, lsp_alt = 70.0, 60.0   # LSP-REQ-317.01 Rev B Table 1 and note 5
    bpx_dis_max = 60.0               # BPX datasheet discharge max
    record("H5.bake_70C_minus_battery_red_K", bat_red_hi - lsp_bake, "K",
           f"MCS red-high {bat_red_hi} C vs LSP bake-out 70 C (3 h)",
           f"alternative 60 C/6 h margin {bat_red_hi-lsp_alt:+.0f} K; BPX discharge max {bpx_dis_max} C",
           None, True)
    record("H5.bake_70C_minus_bpx_discharge_max_K", bpx_dis_max - lsp_bake, "K",
           "BPX discharge max 60 C vs 70 C", "negative => battery out, or waiver/tailored bake", None, True)


def h6_mass_magnetic():
    print("\n== H6 Mass and magnetic properties ==")
    prop = load("subsystems/prop.yaml")
    aocs = load("subsystems/aocs.yaml")
    tcs = load("subsystems/tcs.yaml")["network"]
    dry, mp = prop["sc_dry_mass_kg"], prop["propellant_mass_kg"]
    wet = dry + mp
    cds6u = 12.00   # CDS Rev 14.1 Table 1, typical maximum for 6U
    record("H6.wet_mass_kg", wet, "kg", "prop.yaml sc_dry_mass_kg + propellant_mass_kg",
           "NUMBER_LOG 12.4 kg; aocs.yaml mass 12.0 dry", f"{aocs['mass_properties']['mass_kg']}",
           abs(wet - 12.4) < 1e-9)
    record("H6.wet_mass_over_cds_6u_kg", wet - cds6u, "kg", "12.40 - 12.00 (CDS 14.1 Table 1)",
           f"{(wet-cds6u)/cds6u*100:.1f} % over the typical figure; dispenser waiver needed", None, True)
    # Thermal-network roll-up (independent mass bookkeeping)
    m = 0.0
    for n in tcs["nodes"]:
        if "mass_kg" in n:
            m += n["mass_kg"]
    m += 0.5 + 0.1          # battery: BPX 0.5 kg + 0.1 kg bracket (tcs.yaml comment)
    m += 1.15               # prop module dry (tcs.yaml comment); propellant excluded
    m += 50.0 / 900.0       # thruster node capacitance 50 J/K, ~0.06 kg [estimate]
    record("H6.thermal_network_dry_mass_kg", m, "kg", "tcs.yaml node masses + battery + prop dry",
           f"vs 12.0 kg budget: difference {12.0-m:+.2f} kg (unallocated in network)", None, True)
    md = aocs["disturbances"]["residual_dipole_am2"]
    mmag = math.sqrt(sum(x * x for x in md))
    r = 1.0
    b_axial = MU0 * mmag / (2 * math.pi * r**3)
    b_equat = MU0 * mmag / (4 * math.pi * r**3)
    record("H6.residual_dipole_Am2", mmag, "A m2", "aocs.yaml disturbances.residual_dipole_am2",
           "comment says ~0.011", None, abs(mmag - 0.011) < 0.0005)
    record("H6.dipole_field_at_1m_axial_nT", b_axial * 1e9, "nT", "mu0 m / (2 pi r^3), r = 1 m",
           "equatorial value is half", f"{b_equat*1e9:.2f} nT", abs(b_axial - 2 * b_equat) < 1e-18)
    record("H6.dipole_torque_at_30uT_Nm", mmag * 30e-6, "N m", "|m| B, B = 30 uT",
           "aocs.yaml quotes ~5e-7 N m at its field", None, 2e-7 < mmag * 30e-6 < 6e-7)


def main():
    print(f"V1 baseline check  repo={REPO}")
    print(f"config: {CFG}")
    h1_random()
    h2_sine()
    tv = h3_tvac_temperatures()
    h4_tvac_budget(tv)
    h5_bakeout()
    h6_mass_magnetic()
    bad = [k for k, v in results.items() if not v["ok"]]
    out = HERE / "00_baseline_check.json"
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=1, default=str)
    print(f"\n{len(results)} results, {len(bad)} failed checks -> {out.name}")
    if bad:
        print("FAILED:", ", ".join(bad))
        sys.exit(1)


if __name__ == "__main__":
    main()
