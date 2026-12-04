#!/usr/bin/env python3
"""S3 Spacecraft Power Systems -- baseline check of the EOSAT-1 EPS numbers.

Loads the frozen EOSAT-1 configuration (sim/configs/eosat1/) and computes,
by closed-form routes that are independent of the simulator's tick model,
the headline numbers the volume rests on:

  H1  orbit period, solar beta range and eclipse fraction over a year
  H2  plane-of-array performance constant K, BOL and 3-year EOL
  H3  orbit-average generation in the NOMINAL nadir attitude (SADA tracking),
      BOL and EOL, at the worst-generation and longest-eclipse beta
  H4  nominal orbit-average load, bottom-up from the unit powers
  H5  eclipse energy, depth of discharge and cycle-life check
  H6  energy margin per orbit
  H7  battery bus voltage with one series cell failed, against the
      bus-protection ladder of simulation.yaml

Each result is printed with its independent check (the simulator's own
power_budget.py figures, recorded in the O1 number log, or a second
closed-form route). Results are also written to analysis/out/00_baseline.json.

Standard library + PyYAML only. Run from anywhere:
    python3 books/S3-spacecraft-power-systems/analysis/00_baseline_check.py
"""
from __future__ import annotations

import json
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"

# ---------------------------------------------------------------- constants
MU_E = 398600.4418          # km^3/s^2, Earth gravitational parameter (WGS-84)
RE_EQ = 6378.137            # km, WGS-84 equatorial radius
J2 = 1.08263e-3
S0 = 1361.0                 # W/m^2, Kopp & Lean (2011) TSI at 1 AU
SIDEREAL_YEAR_DAYS = 365.2422

# Reference values from the simulator's own closure run
# (sim/tools/power_budget.py --profile all, EOL; O1 NUMBER_LOG.md, re-run
# 2026-12-01 for this volume with identical output).
SIM = {
    "beta_range_deg": (20.8, 31.2),
    "eclipse_fraction": (0.351, 0.372),
    "gen_eol_worst_beta_w": 45.1, "gen_eol_max_ecl_w": 47.0,
    "gen_bol_worst_beta_w": 49.1, "gen_bol_max_ecl_w": 51.2,
    "load_nominal_w": 22.9,
    "margin_wh_orbit_worst_beta": 35.0,
    "line_avg_nominal_worst_beta": {"aocs_wheels": 9.00, "htr_bat": 0.37,
                                    "obc": 6.00, "payload": 2.40,
                                    "ttc_rx": 1.50, "ttc_tx": 3.60},
    "tx_duty_passes": 0.332,
}


def load(name: str) -> dict:
    return yaml.safe_load((CFG / name).read_text(encoding="utf-8"))


eps = load("subsystems/eps.yaml")
orbit = load("orbit.yaml")
simcfg = load("simulation.yaml")
aocs = load("subsystems/aocs.yaml")
tcs = load("subsystems/tcs.yaml")

out: dict = {"generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
             "config_dir": str(CFG.relative_to(REPO))}


def rec(key, value, unit, inputs, check):
    out[key] = {"value": value, "unit": unit, "inputs": inputs, "check": check}
    v = value if isinstance(value, str) else (
        ", ".join(f"{x:.4g}" for x in value) if isinstance(value, (list, tuple))
        else f"{value:.4g}")
    print(f"{key:<38s} {v:>22s} {unit:<10s} | check: {check}")


# ======================================================== H1 orbit geometry
mm_rev_day = float(orbit["tle_line2"][52:63])
incl = float(orbit["tle_line2"][8:16])
raan0 = float(orbit["tle_line2"][17:25])
T_s = 86400.0 / mm_rev_day
n_rad_s = 2 * math.pi / T_s
a_km = (MU_E / n_rad_s**2) ** (1 / 3)
h_km = a_km - RE_EQ
rec("H1.period_min", T_s / 60, "min", "TLE mean motion 15.24 rev/day",
    f"Kepler with a=R_eq+{orbit['altitude_km']} km gives "
    f"{2*math.pi*math.sqrt((RE_EQ+orbit['altitude_km'])**3/MU_E)/60:.2f} min "
    "(difference = mean vs osculating/altitude convention)")
rec("H1.semi_major_axis_km", a_km, "km", "from mean motion", f"altitude {h_km:.1f} km above R_eq vs orbit.yaml 513 km")

# J2 nodal precession vs Sun-synchronous rate (independent check on 97.39 deg)
raan_dot = -1.5 * n_rad_s * J2 * (RE_EQ / a_km) ** 2 * math.cos(math.radians(incl))
raan_dot_deg_day = math.degrees(raan_dot) * 86400
rec("H1.raan_rate_deg_day", raan_dot_deg_day, "deg/day", f"J2, i={incl}",
    f"Sun-synchronous rate = {360/SIDEREAL_YEAR_DAYS:.4f} deg/day")


def sun_vector(t: datetime):
    """Low-precision solar ephemeris (Astronomical Almanac, ~0.01 deg)."""
    jd = (t - datetime(2000, 1, 1, 12, tzinfo=timezone.utc)).total_seconds() / 86400
    L = math.radians((280.460 + 0.9856474 * jd) % 360)
    g = math.radians((357.528 + 0.9856003 * jd) % 360)
    lam = L + math.radians(1.915) * math.sin(g) + math.radians(0.020) * math.sin(2 * g)
    eps_ob = math.radians(23.439 - 0.0000004 * jd)
    return (math.cos(lam), math.cos(eps_ob) * math.sin(lam), math.sin(eps_ob) * math.sin(lam))


epoch = datetime.fromisoformat(orbit["t0_epoch"].replace("Z", "+00:00"))
# TLE epoch (day-of-year 232.5 of 2026) is the RAAN reference
tle_epoch = datetime(2026, 1, 1, tzinfo=timezone.utc) + timedelta(days=232.5 - 1)
sx, sy, sz = sun_vector(tle_epoch)
ra_sun = math.degrees(math.atan2(sy, sx)) % 360
ltan_h = (12 + (raan0 - ra_sun) / 15) % 24
rec("H1.LTAN_h", ltan_h, "h", "RAAN 120 deg at TLE epoch, solar RA",
    "mission statement: LTAN about 10:00")


def eclipse_fraction(beta_rad: float) -> float:
    """Cylindrical-shadow eclipse fraction of a circular orbit."""
    c = math.sqrt(h_km**2 + 2 * RE_EQ * h_km) / (a_km * math.cos(beta_rad))
    return 0.0 if c >= 1 else math.acos(c) / math.pi


betas, fracs = [], []
for d in range(0, 366):
    t = tle_epoch + timedelta(days=d)
    raan = math.radians(raan0 + raan_dot_deg_day * d)
    i = math.radians(incl)
    nvec = (math.sin(i) * math.sin(raan), -math.sin(i) * math.cos(raan), math.cos(i))
    s = sun_vector(t)
    beta = math.asin(sum(a * b for a, b in zip(nvec, s)))
    betas.append(math.degrees(beta))
    fracs.append(eclipse_fraction(beta))
abs_b = [abs(b) for b in betas]
rec("H1.beta_abs_range_deg", (min(abs_b), max(abs_b)), "deg",
    "analytic SSO + solar ephemeris, 1 year",
    f"simulator SGP4 sweep {SIM['beta_range_deg']}")
rec("H1.beta_sign", "negative all year" if max(betas) < 0 else "changes sign", "",
    "sign of beta", "manual 01_eps.md: EOSAT-1 flies negative beta")
rec("H1.eclipse_fraction_range", (min(fracs), max(fracs)), "",
    "cylindrical shadow", f"simulator (conical, SGP4) {SIM['eclipse_fraction']}")
rec("H1.eclipse_min_range", (min(fracs) * T_s / 60, max(fracs) * T_s / 60), "min",
    "fraction x period", "O1 number log 33.2-35.2 min")

# ================================================ H2 plane-of-array constant
al = eps["array_losses"]
temp_f = 1 + al["temp_coeff_per_c"] * (al["array_temp_sunlit_c"] - al["temp_ref_c"])
MPPT = 0.97   # eps_basic.EPSState.mppt_efficiency default (code constant)
K_bol = S0 * eps["cell_efficiency"] * al["inherent_degradation"] * temp_f * MPPT * al["harness_efficiency"]
age_eol = 1 - al["annual_degradation"] * al["design_life_years"]
K_eol = K_bol * age_eol
rec("H2.K_BOL_W_m2", K_bol, "W/m2", "1361 x 0.295 x 0.85 x temp x 0.97 x 0.95",
    "eps.yaml comment and manual: 292 W/m2 BOL")
rec("H2.age_factor_EOL", age_eol, "", "1 - 0.0275 x 3 (linear law in eps_basic)",
    f"compounded (1-0.0275)^3 = {(1-al['annual_degradation'])**3:.4f}")
rec("H2.K_EOL_W_m2", K_eol, "W/m2", "K_BOL x age",
    "Endurosat 19.2 W from 0.0715 m2 = 268.5 W/m2 (POWER_SIZING.md)")

# ===================================================== H3 orbit-average gen
sp = eps["solar_panels"]
A_w = sp["wing_py_area_m2"] + sp["wing_my_area_m2"]


def gen_avg(beta_deg: float, f_ecl: float, K: float) -> float:
    """Closed-form orbit-average generation, NOMINAL nadir hold, SADA tracking.

    Body frame (ruling Q4): s_body = (cos b sin phi, sin b, cos b cos phi),
    phi = 0 at orbit noon. Sunlit while |phi| < phi_s = pi (1 - f).
    """
    b = math.radians(beta_deg)
    phi_s = math.pi * (1 - f_ecl)
    cb, sb = math.cos(b), math.sin(b)
    wings = A_w * cb * (1 - f_ecl)                        # tracking: illum = cos b
    side = (sp["py_area_m2"] if sb > 0 else sp["my_area_m2"]) * abs(sb) * (1 - f_ecl)
    zen = sp["pz_area_m2"] * cb * (2 * math.sin(min(phi_s, math.pi / 2))) / (2 * math.pi)
    ram_wake = (sp["px_area_m2"] + sp["mx_area_m2"]) * cb * (1 - math.cos(phi_s)) / (2 * math.pi)
    return K * (wings + side + zen + ram_wake)


def gen_avg_numeric(beta_deg, f_ecl, K, n=20000):
    b = math.radians(beta_deg)
    phi_s = math.pi * (1 - f_ecl)
    tot = 0.0
    for k in range(n):
        phi = -math.pi + 2 * math.pi * (k + 0.5) / n
        if abs(phi) >= phi_s:
            continue
        s = (math.cos(b) * math.sin(phi), math.sin(b), math.cos(b) * math.cos(phi))
        p = A_w * math.sqrt(max(0.0, 1 - s[1] ** 2))
        p += sp["px_area_m2"] * max(0, s[0]) + sp["mx_area_m2"] * max(0, -s[0])
        p += sp["py_area_m2"] * max(0, s[1]) + sp["my_area_m2"] * max(0, -s[1])
        p += sp["pz_area_m2"] * max(0, s[2])
        tot += p
    return K * tot / n


i_worst = abs_b.index(max(abs_b))
i_maxecl = fracs.index(max(fracs))
cases = {"worst_beta": (betas[i_worst], fracs[i_worst]),
         "max_eclipse": (betas[i_maxecl], fracs[i_maxecl])}
for name, (b, f) in cases.items():
    for life, K, simkey in (("BOL", K_bol, "bol"), ("EOL", K_eol, "eol")):
        g = gen_avg(b, f, K)
        gn = gen_avg_numeric(b, f, K)
        ref = SIM[f"gen_{simkey}_{'worst_beta' if name=='worst_beta' else 'max_ecl'}_w"]
        rec(f"H3.gen_{life}_{name}_W", g, "W",
            f"beta {b:.1f} deg, f_ecl {f:.3f}, K {K:.1f}",
            f"numeric quadrature {gn:.2f} W; simulator {ref} W ({100*(g-ref)/ref:+.1f} %)")
P_peak = K_bol * (A_w + sp["px_area_m2"] * 0 + sp["pz_area_m2"])
rec("H3.wings_BOL_beta0_W", K_bol * A_w, "W", "2 x 0.120 m2 x K_BOL",
    "MMA eHaWK 6U+ class 'starts at 72 W' (POWER_SIZING.md); manual 70 W")

# ============================================================ H4 load (nominal)
modes = aocs["control"]["modes"]
P_obc = eps["obc_power_w"]
P_rx = eps["transponder_rx_power_w"]
P_aocs = modes["NOMINAL"]["power_w"]
P_pl_sb = eps["payload_standby_power_w"]
P_tx_lo, P_tx_hi = eps["transponder_power_w"], eps["transponder_hi_power_w"]
fixed = P_obc + P_rx + P_aocs + P_pl_sb
cmd_duty = 0.25   # power_budget.COMMANDING_DUTY['nominal']
tx_duty = SIM["tx_duty_passes"] + cmd_duty * (1 - SIM["tx_duty_passes"])
tx_avg_lo = P_tx_lo * tx_duty
rec("H4.fixed_loads_W", fixed, "W", "OBC 6 + RX 1.5 + AOCS NOMINAL 9 + payload standby 2.4",
    "simulator line averages obc+ttc_rx+aocs+payload = 18.90 W")
rec("H4.tx_duty", tx_duty, "", "pass duty 0.332 incl. hold + 25 % commanding of the rest",
    "power_budget.py COMMANDING_DUTY convention")
rec("H4.tx_avg_LOW_only_W", tx_avg_lo, "W", "5 W x duty (no HIGH-tier passes)",
    f"simulator ttc_tx average {SIM['line_avg_nominal_worst_beta']['ttc_tx']} W incl. 11 W HIGH-tier dumps")
load_bottom_up = fixed + SIM["line_avg_nominal_worst_beta"]["ttc_tx"] + SIM["line_avg_nominal_worst_beta"]["htr_bat"]
rec("H4.load_nominal_W", load_bottom_up, "W", "fixed + simulator TX + heater line averages",
    f"simulator total {SIM['load_nominal_w']} W (difference = noise term); "
    "manual 01_eps.md mode table still quotes ~29 W (stale)")

# ===================================================== H5 eclipse DoD & life
bat = eps["battery"]
E_nom = bat["capacity_wh"]
E_window = 87.0   # GomSpace DS 1076870 rev 1.1.0, 23.6-32.0 V window
t_ecl_max_h = max(fracs) * T_s / 3600
P_ecl = SIM["load_nominal_w"]          # conservative: TX duty kept in eclipse
E_ecl = P_ecl * t_ecl_max_h / bat.get("discharge_efficiency", 1.0)
dod = E_ecl / E_nom
rec("H5.eclipse_energy_Wh", E_ecl, "Wh", f"{P_ecl} W x {t_ecl_max_h*60:.1f} min",
    "O1 ch.17: about 13 Wh per 35-min eclipse")
rec("H5.DoD_nameplate", dod, "", "E_ecl / 100 Wh", "manual limit: max 35 % DoD in nominal ops")
rec("H5.DoD_datasheet_window", E_ecl / E_window, "", "E_ecl / 87 Wh (GomSpace window)",
    "same energy against the usable window of the reference part")
cycles_yr = mm_rev_day * 365.25
rec("H5.cycles_per_year", cycles_yr, "1/yr", "15.24 orbits/day x 365.25",
    "GomSpace DS 1076871 lifetime projection assumes 5500 cycles/yr")
N_life = 618.0 * dod ** -1.88     # D1 sect. 9.3.2 NMC fit to Preger et al. (2020)
rec("H5.NMC_cycle_life_at_DoD", N_life, "cycles", f"D1 fit N = 618 DoD^-1.88 at DoD {dod:.3f}",
    f"required 3-yr cycles {3*cycles_yr:.0f}; ratio {N_life/(3*cycles_yr):.2f}")
v_ocv = lambda soc: bat["soc_0_v"] + (bat["soc_100_v"] - bat["soc_0_v"]) * soc
rec("H5.OCV_at_eclipse_end_from_90pct", v_ocv(0.90 - dod), "V",
    "linear OCV, start of eclipse at the 90 % CV-taper knee",
    f"stays above UV flag {simcfg['eps']['bus_protection']['uv_v']} V")

# ============================================================ H6 energy margin
for name, (b, f) in cases.items():
    g = gen_avg(b, f, K_eol)
    m_wh = (g - SIM["load_nominal_w"]) * T_s / 3600
    rec(f"H6.margin_Wh_per_orbit_EOL_{name}", m_wh, "Wh",
        f"(gen {g:.1f} - load {SIM['load_nominal_w']}) x T",
        f"simulator {SIM['margin_wh_orbit_worst_beta']} Wh (worst beta)" if name == "worst_beta"
        else "simulator +37.9 Wh (max eclipse)")
    gsfc = (g - SIM["load_nominal_w"]) / g
    rec(f"H6.power_margin_GSFC_def_{name}", gsfc, "",
        "(available - estimated)/available, GSFC-STD-1000I Table 1.06-1",
        "Phase D/launch threshold > 5 %; Pre-Phase A > 25 %")

# ===================================================== H7 one failed cell
bp = simcfg["eps"]["bus_protection"]
n_s = round(bat["voltage_nom"] / 3.6)         # 3.6 V nominal cell (DS 1076871)
v_cell_max, v_cell_min = bat["soc_100_v"] / n_s, bat["soc_0_v"] / n_s
v7_full = (n_s - 1) * v_cell_max
v7_rec = (n_s - 1) * 4.0                         # GomSpace recommended EOCV
soc_at_uv_8s = (bp["uv_v"] - bat["soc_0_v"]) / (bat["soc_100_v"] - bat["soc_0_v"])
rec("H7.series_cells", float(n_s), "", "28.8 V / 3.6 V per cell", "BPX 8S-1P")
rec("H7.bus_full_charge_one_cell_shorted_V", v7_full, "V", f"{n_s-1} x {v_cell_max:.2f} V",
    f"UV flag {bp['uv_v']} V, EPS safe {bp['eps_safe_v']} V: full charge only {v7_full-bp['uv_v']:+.1f} V from UV")
rec("H7.bus_recommended_EOCV_one_cell_shorted_V", v7_rec, "V", f"{n_s-1} x 4.0 V",
    f"below UV flag {bp['uv_v']} V -> permanent shed/safe; simulator models the cell loss as -3.7 V")
rec("H7.SoC_at_UV_flag_8S", soc_at_uv_8s, "", "linear OCV", "simulation.yaml comment: 45.8 %")

(HERE / "out").mkdir(exist_ok=True)
(HERE / "out" / "00_baseline.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(f"\nwrote {HERE/'out'/'00_baseline.json'}")
