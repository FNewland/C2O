#!/usr/bin/env python3
"""V2 Launch: Interfaces and Procurement -- baseline headline numbers.

Loads the EOSAT-1 configuration (sim/configs/eosat1/) and computes the six
headline numbers the volume rests on, each with an independent check:

  H1  Launch mass against dispenser mass limits (CDS Rev 14.1, EXOpod Nova,
      J-SSOD).
  H2  Propulsion tank: MEOP at the hot launch case, pressurant stored energy,
      classification against the SpaceX rideshare thresholds, required burst.
  H3  Stowed, tumbling, beacon-mode power balance (battery as the LEOP clock).
  H4  Separation sequence timing against the CDS timers and rideshare rules.
  H5  Separation geometry: distance from the upper stage at the CDS timers
      (Clohessy-Wiltshire, checked by two-body integration).
  H6  Random-vibration test levels: grms of the SpaceX rideshare MPE and GEVS
      workmanship spectra, protoflight level and enveloping check.

Run from anywhere:  python3 00_baseline_check.py [--json out.json]
Only stdlib + numpy + scipy + PyYAML.  Values tagged ASSUMPTION or EXTENSION
are defined in ../EOSAT1_EXTENSIONS.md and ../NUMBERS.md.
"""
import argparse
import sys as _sys
from pathlib import Path as _P
_sys.path.insert(0, str(_P(__file__).resolve().parent))
from _former_prop import FORMER_PROP  # noqa: E402  former tank, held constants
import json
import math
from pathlib import Path

import numpy as np
import yaml
from scipy.integrate import solve_ivp

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]                      # .../c2o
CFG = REPO / "sim" / "configs" / "eosat1"


def load(rel):
    with open(CFG / rel, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


eps = load("subsystems/eps.yaml")
prop = load("subsystems/prop.yaml")
geom = load("geometry.yaml")
orbit = load("orbit.yaml")
sim = load("simulation.yaml")
ttc = load("subsystems/ttc.yaml")

R = {}  # results


def rec(key, value, unit, note=""):
    R[key] = {"value": value, "unit": unit, "note": note}


# ---------------------------------------------------------------- constants
MU = 398600.4418e9          # m^3/s^2
RE_EQ = 6378.137e3          # m (WGS-84 equatorial; used for the CW mean motion)
G0 = 9.80665
P_ATM = 101325.0

# ---------------------------------------------------------------- H1 mass
m_dry = prop["sc_dry_mass_kg"]
m_prop = prop["propellant_mass_kg"]
m_wet = m_dry + m_prop
limits = {
    "CDS Rev 14.1 6U (Table 1)": 12.00,
    "EXOpod Nova 6U (UM rev 1.2 Table 1)": 14.0,
    "EXOpod Nova 6UXL (UM rev 1.2 Table 1)": 16.0,
    # JAXA JX-ESPC-101133 Rev E (April 2023), clause 2.1.5(1): W6U 10.2 kg at 340.5 mm,
    # 10.8 kg at 366.0 mm. EOSAT-1 is 366 mm long, so the 10.8 kg line applies to it.
    # (6.8 kg, used before 2026-12-15, is in no revision that could be read.)
    "J-SSOD W6U 366.0 mm (JX-ESPC-101133 Rev E 2.1.5)": 10.8,
    "J-SSOD W6U 340.5 mm (JX-ESPC-101133 Rev E 2.1.5)": 10.2,
}
rec("H1.wet_mass", round(m_wet, 3), "kg", "prop.yaml sc_dry_mass_kg + propellant_mass_kg")
for name, lim in limits.items():
    margin = lim - m_wet
    rec(f"H1.margin[{name}]", round(margin, 3), "kg",
        f"{100 * margin / lim:+.1f} % of the limit")
# Independent check: mass per U against the 2.00 kg/U the CDS table implies
rec("H1.check.mass_per_U", round(m_wet / 6, 3), "kg/U", "CDS Table 1 implies 2.00 kg/U")
size = geom["bus"]["size_m"]
rec("H1.envelope_mm", [round(1000 * s, 1) for s in size], "mm",
    "geometry.yaml bus.size_m; Z = 366 mm: the CDS Rev 14.1 6U rail length is 366.0 mm; Exolaunch calls 340.5 mm 6U and 365.9 mm 6UXL")
# Independent check of the J-SSOD W6U figures: Rev E 2.1.5(2) caps the ballistic number at
# 115 kg/m2 with Cd = 2 and A = mean of the three face areas; the mass limits follow from it.
for zl, lim in ((0.3660, 10.8), (0.3405, 10.2)):
    a_mean = (0.100 * 0.2263 + 0.2263 * zl + 0.100 * zl) / 3
    rec(f"H1.check.JSSOD_BN_mass[{zl*1000:.1f} mm]", round(115 * 2 * a_mean, 2), "kg",
        f"115 kg/m2 x Cd 2 x mean face area {a_mean:.5f} m2; clause states {lim} kg")

# ---------------------------------------------------------------- H2 tank
V_tank = FORMER_PROP["tank_volume_cm3"] * 1e-6   # former tank (worked example)
rho_p = FORMER_PROP["propellant_density_kg_m3"]
V_liq = FORMER_PROP["propellant_mass_kg"] / rho_p   # former 0.400 kg load in the former tank
V_ull = V_tank - V_liq
p_load = FORMER_PROP["tank_pressure_bol_bar"] * 1e5          # absolute, at load temperature
T_load = 273.15 + 20.0      # [ASSUMPTION A2: loaded and pressurised at 20 degC]
T_hot = 273.15 + 50.0       # [EXTENSION X3: maximum predicted tank temperature on the pad/ascent, 50 degC]
# Hot case, ullage gas only (liquid expansion neglected first, then bounded)
p_hot_gas = p_load * T_hot / T_load
# Liquid thermal expansion shrinks the ullage. [ASSUMPTION A3: volumetric
# expansion coefficient of LMP-103S taken as 6e-4 /K, typical of aqueous
# ammonium-salt/methanol blends; to be replaced by the propellant datasheet.]
beta = 6e-4
V_liq_hot = V_liq * (1 + beta * (T_hot - T_load))
V_ull_hot = V_tank - V_liq_hot
p_hot = p_load * (V_ull / V_ull_hot) * (T_hot / T_load)
rec("H2.ullage_volume_bol", round(V_ull * 1e6, 1), "cm^3", "tank 560 cm3 - 0.400 kg / 1240 kg/m3")
rec("H2.MEOP_gas_only", round(p_hot_gas / 1e5, 2), "bar abs", "22.0 bar x T_hot/T_load")
rec("H2.MEOP", round(p_hot / 1e5, 2), "bar abs", "with liquid expansion (A3); proposed MEOP X3")
rec("H2.MEOP_psid", round((p_hot - P_ATM) / 6894.757, 0), "psid", "threshold 100 psid (SpaceX RPUG Table 5-7)")


def stored_energy_isentropic(p, V, gamma, pa=P_ATM):
    """Energy released by isentropic expansion of an ideal gas from p to pa."""
    return p * V / (gamma - 1) * (1 - (pa / p) ** ((gamma - 1) / gamma))


for gas, gam in (("N2", 1.40), ("He", 1.66)):
    E = stored_energy_isentropic(p_hot, V_ull_hot, gam)
    rec(f"H2.stored_energy[{gas}]", round(E, 0), "J", "isentropic expansion to 1 atm; threshold 20 000 J")
# Independent checks: two analytic bounds
E_upper_iso = p_hot * V_ull_hot * math.log(p_hot / P_ATM)        # isothermal (upper)
E_upper_adiab = p_hot * V_ull_hot / (1.40 - 1)                   # expansion to vacuum, N2
rec("H2.check.E_isothermal_bound", round(E_upper_iso, 0), "J", "p V ln(p/pa), upper bound")
rec("H2.check.E_to_vacuum_N2", round(E_upper_adiab, 0), "J", "p V/(gamma-1), N2")
rec("H2.burst_required_2xMEOP", round(2 * p_hot / 1e5, 1), "bar",
    "SpaceX RPUG Table 5-6, non-DOT vessel, burst 2.0 x MEOP")
rec("H2.proof_required_1.5xMEOP", round(1.5 * p_hot / 1e5, 1), "bar", "proof 1.5 x MEOP")
rec("H2.check.EOL_pressure", round(p_load * V_ull / V_tank / 1e5, 2), "bar",
    "isothermal blowdown to empty tank; prop.yaml quotes 9.33 bar")

# ---------------------------------------------------------------- H3 power
al = eps["array_losses"]
K_bol = (1361 * eps["cell_efficiency"] * al["inherent_degradation"]
         * (1 + al["temp_coeff_per_c"] * (al["array_temp_sunlit_c"] - al["temp_ref_c"]))
         * 0.97 * al["harness_efficiency"])
sp = eps["solar_panels"]
A_body = sum(sp[k] for k in ("px_area_m2", "mx_area_m2", "py_area_m2", "my_area_m2",
                              "pz_area_m2", "mz_area_m2"))
f_ecl_max = 0.372            # NUMBER_LOG (O1): eclipse fraction 0.351-0.372
f_sun = 1 - f_ecl_max
# Uniform random attitude: each flat face averages <max(cos,0)> = 1/4
P_tumble = K_bol * A_body / 4 * f_sun
P_load = eps["obc_power_w"] + eps["transponder_rx_power_w"] + ttc["beacon"]["dc_power_w"]
rec("H3.K_BOL", round(K_bol, 1), "W/m^2", "eps.yaml loss stack; config comment 292 W/m2")
rec("H3.body_cell_area", round(A_body, 3), "m^2", "stowed: wings not deployed")
rec("H3.P_tumble_orbit_avg", round(P_tumble, 2), "W", "K A/4 x (1 - eclipse fraction 0.372)")
rec("H3.P_beacon_mode_load", round(P_load, 2), "W", "OBC 6 + S-band RX 1.5 + UHF beacon 1.8")
rec("H3.balance", round(P_tumble - P_load, 2), "W", "orbit average, stowed, tumbling, bootloader")
# Battery-only endurance (eclipse-side bound): from initial SoC to the UV/shed level
soc0 = sim["eps"]["initial"]["soc_pct"]
uv_soc = (sim["eps"]["bus_protection"]["uv_v"] - eps["battery"]["soc_0_v"]) / \
         (eps["battery"]["soc_100_v"] - eps["battery"]["soc_0_v"]) * 100
E_avail = eps["battery"]["capacity_wh"] * (soc0 - uv_soc) / 100
rec("H3.SoC_UV", round(uv_soc, 1), "%", "simulation.yaml uv_v on the linear OCV")
rec("H3.battery_only_endurance", round(E_avail / P_load, 2), "h",
    f"{E_avail:.1f} Wh from {soc0:.0f} % to the UV level at {P_load:.1f} W, no sun")
# Independent check: Monte Carlo over random attitudes
rng = np.random.default_rng(20261201)
q = rng.normal(size=(200000, 3))
s = q / np.linalg.norm(q, axis=1, keepdims=True)          # sun direction in body
face = {"px": (0, 1), "mx": (0, -1), "py": (1, 1), "my": (1, -1), "pz": (2, 1), "mz": (2, -1)}
proj = np.zeros(len(s))
for f, (ax, sg) in face.items():
    proj += sp[f"{f}_area_m2"] * np.clip(sg * s[:, ax], 0, None)
rec("H3.check.MC_mean_projected_area", round(float(proj.mean()), 4), "m^2",
    f"closed form A/4 = {A_body / 4:.4f} m2")

# ---------------------------------------------------------------- H4 timing
t_sep_timer = sim["phases"]["separation_timer_s"]
t_ant = t_sep_timer              # burn wire at timer expiry (manual 09_leop 3.4)
t_beacon = t_sep_timer + 30 + 60 + 10   # POWER_STABILIZE + ANTENNA_DEPLOY + BEACON_START (manual 09_leop 3.1)
CDS_DEPLOY = 30 * 60             # CDS 2.4.4
CDS_RF = 45 * 60                 # CDS 2.4.5
rec("H4.antenna_deploy_time", t_ant / 60, "min", "CDS 2.4.4 requires >= 30 min")
rec("H4.first_RF", round(t_beacon / 60, 2), "min", "CDS 2.4.5 requires >= 45 min")
rec("H4.RF_shortfall", round((CDS_RF - t_beacon) / 60, 2), "min", "positive = non-compliant")
rec("H4.timer_needed_for_RF", round((CDS_RF - 100) / 60, 2), "min",
    "separation timer value that makes first RF land at 45 min")

# ---------------------------------------------------------------- H5 geometry
a = (MU / (2 * math.pi * float(orbit["tle_line2"][52:63]) / 86400) ** 2) ** (1 / 3)
n = math.sqrt(MU / a ** 3)
v_sep = 1.5                      # [ASSUMPTION A5: deployer ejection 1.5 m/s, EXOpod UM Fig. 15 band 1.2-2.4 m/s]


def cw(t, dv, axis):
    """CW position (x radial, y along-track, z cross-track) for an impulse dv along axis."""
    nt = n * t
    if axis == "radial":
        return np.array([dv / n * math.sin(nt), 2 * dv / n * (math.cos(nt) - 1), 0.0])
    if axis == "along":
        return np.array([2 * dv / n * (1 - math.cos(nt)), dv / n * (4 * math.sin(nt) - 3 * nt), 0.0])
    if axis == "cross":
        return np.array([0.0, 0.0, dv / n * math.sin(nt)])
    raise ValueError(axis)


def twobody(t, dv, axis):
    r0 = np.array([a, 0, 0])
    v0 = np.array([0, math.sqrt(MU / a), 0])
    e = {"radial": np.array([1, 0, 0]), "along": np.array([0, 1, 0]), "cross": np.array([0, 0, 1])}[axis]

    def f(_, y):
        r = y[:3]
        return np.concatenate([y[3:], -MU * r / np.linalg.norm(r) ** 3])

    sol_c = solve_ivp(f, (0, t), np.concatenate([r0, v0]), rtol=1e-12, atol=1e-6)
    sol_d = solve_ivp(f, (0, t), np.concatenate([r0, v0 + dv * e]), rtol=1e-12, atol=1e-6)
    rc, vc = sol_c.y[:3, -1], sol_c.y[3:, -1]
    dr = sol_d.y[:3, -1] - rc
    xh = rc / np.linalg.norm(rc)
    zh = np.cross(rc, vc) / np.linalg.norm(np.cross(rc, vc))
    yh = np.cross(zh, xh)
    return np.array([dr @ xh, dr @ yh, dr @ zh])


rec("H5.semi_major_axis", round(a / 1e3, 1), "km", "Kepler from TLE mean motion (O1 NUMBER_LOG 6871.9 km)")
for t_min in (30, 45, 94.49):
    for axis in ("along", "radial", "cross"):
        d_cw = np.linalg.norm(cw(t_min * 60, v_sep, axis))
        d_2b = np.linalg.norm(twobody(t_min * 60, v_sep, axis))
        rec(f"H5.range[{axis},{t_min} min]", round(d_cw, 0), "m",
            f"two-body check {d_2b:.0f} m (difference {d_2b - d_cw:+.0f} m)")
# Along-track drift per orbit and period change (O1 ch.14 quotes 2.2 s per 1 m/s)
T = 2 * math.pi / n
rec("H5.period_change_per_m_s", round(3 * T / math.sqrt(MU / a), 2), "s per m/s", "dT/T = 3 dv/v; O1 quotes 2.2 s")
rec("H5.drift_per_orbit_along", round(abs(cw(T, v_sep, 'along')[1]), 0), "m",
    "along-track separation: -6 pi dv/n per orbit")

# ---------------------------------------------------------------- H6 vibration


def grms(bp):
    """Overall grms of a piecewise log-log ASD given as [(f, g2/Hz), ...]."""
    tot = 0.0
    for (f1, a1), (f2, a2) in zip(bp[:-1], bp[1:]):
        m = math.log(a2 / a1) / math.log(f2 / f1)
        if abs(m + 1) < 1e-9:
            tot += a1 * f1 * math.log(f2 / f1)
        else:
            tot += a1 / (m + 1) * f1 * ((f2 / f1) ** (m + 1) - 1)
    return math.sqrt(tot)


spacex_mpe = [(20, 0.01), (50, 0.015), (700, 0.015), (800, 0.03), (925, 0.03), (2000, 0.00644)]
# GEVS workmanship (GSFC-STD-7000B; as tabulated in D1 ch.12): 20 Hz 0.01, +3 dB/oct to
# 80 Hz, 0.04 to 500 Hz, -3 dB/oct to 2000 Hz
gevs_wm = [(20, 0.01), (80, 0.04), (500, 0.04), (2000, 0.01)]
g_sx = grms(spacex_mpe)
g_gv = grms(gevs_wm)
rec("H6.grms_SpaceX_MPE", round(g_sx, 2), "grms", "RPUG v11 Table 4-6 publishes 5.57 grms")
rec("H6.grms_GEVS_workmanship", round(g_gv, 2), "grms", "GEVS/D1 quote 6.8 grms")
rec("H6.grms_protoflight_MPE+3dB", round(g_sx * math.sqrt(2), 2), "grms", "MPE + 3 dB")


def asd_at(bp, f):
    for (f1, a1), (f2, a2) in zip(bp[:-1], bp[1:]):
        if f1 <= f <= f2:
            m = math.log(a2 / a1) / math.log(f2 / f1)
            return a1 * (f / f1) ** m
    return float("nan")


ff = np.clip(np.logspace(math.log10(20), math.log10(2000), 2000), 20.0, 2000.0)
# Reviewer fix 2026-12-03: add the break points of both spectra so the minimum lands on the
# 925 Hz corner exactly (the log grid alone put it at 924 Hz).
ff = np.unique(np.concatenate([ff, [f for f, _ in spacex_mpe + gevs_wm]]))
ratio_db = np.array([10 * math.log10(asd_at(gevs_wm, f) / (2 * asd_at(spacex_mpe, f))) for f in ff])
rec("H6.GEVS_minus_PF_min", round(float(ratio_db.min()), 2), "dB",
    f"worst at {ff[ratio_db.argmin()]:.0f} Hz; negative = GEVS workmanship does NOT envelope MPE+3 dB")
# Independent check: numerical trapezoid of the same spectra
g_sx_num = math.sqrt(np.trapezoid([asd_at(spacex_mpe, f) for f in ff], ff))
rec("H6.check.grms_SpaceX_numerical", round(g_sx_num, 2), "grms", "trapezoid on 2000 log-spaced points")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json")
    args = ap.parse_args()
    w = max(len(k) for k in R)
    for k, v in R.items():
        print(f"{k:<{w}}  {v['value']!s:>22} {v['unit']:<10} {v['note']}")
    if args.json:
        Path(args.json).write_text(json.dumps(R, indent=2))


if __name__ == "__main__":
    main()
