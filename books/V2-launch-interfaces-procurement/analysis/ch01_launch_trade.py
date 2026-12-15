#!/usr/bin/env python3
"""V2 Chapter 1 -- Getting a small spacecraft to orbit.

Computes every number Chapter 1 quotes:
  1. Orbit transfer from an ISS deployment orbit to EOSAT-1's 513 km (Hohmann),
     and the plane change 51.6 -> 97.39 deg (why it is impossible).
  2. Sensitivity of an SSO to injection errors: J2 node-rate change per 0.1 deg of
     inclination and per 10 km of altitude, the LTAN drift over the design life,
     and the delta-v to remove each error, against EOSAT-1's delta-v budget.
  3. Beta-angle range over a year as a function of LTAN (low-precision Sun),
     compared with the configured 10:00 case (O1: |beta| 20.8-31.2 deg).
  4. Reference price per kilogram from [SOA26] and what it implies per slot.
  5. Weighted launch-route trade with gate (must-meet) criteria and weight
     sensitivity (one-at-a-time +-20 % and 20 000 random weight sets).
  6. Problem answers (schedule risk, 3U re-weighting, 6U vs 12U price).

Inputs: sim/configs/eosat1/orbit.yaml, subsystems/prop.yaml; [JSSOD] release orbit
380-420 km x 51.6 deg; W6U 10.2 kg (340.5 mm) and 10.8 kg (366.0 mm), JAXA JX-ESPC-101133
Rev E clause 2.1.5; [SOA26] Transporter reference price.
Run: python3 ch01_launch_trade.py   (stdlib + numpy + PyYAML)
"""
import json
import math
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
orbit = yaml.safe_load((CFG / "orbit.yaml").read_text(encoding="utf-8"))
prop = yaml.safe_load((CFG / "subsystems" / "prop.yaml").read_text(encoding="utf-8"))

MU = 398600.4418e9
RE = 6378.137e3
J2 = 1.08263e-3
R = {}


def rec(k, v, unit, note=""):
    R[k] = {"value": v, "unit": unit, "note": note}


h_t = orbit["altitude_km"] * 1e3
i_t = math.radians(orbit["inclination_deg"])
r_t = RE + h_t
v_t = math.sqrt(MU / r_t)
rec("orbit.v_circ_513", round(v_t, 1), "m/s", "circular speed at 513 km")


def hohmann(r1, r2):
    a = (r1 + r2) / 2
    dv1 = math.sqrt(MU * (2 / r1 - 1 / a)) - math.sqrt(MU / r1)
    dv2 = math.sqrt(MU / r2) - math.sqrt(MU * (2 / r2 - 1 / a))
    return dv1 + dv2


for h_iss in (380e3, 400e3, 420e3):
    rec(f"iss.hohmann_{int(h_iss/1e3)}_to_513", round(hohmann(RE + h_iss, r_t), 1), "m/s",
        "[JSSOD] release orbit 380-420 km")
# check: small-change approximation dv ~ (v/2) dr/r
dr = r_t - (RE + 400e3)
rec("iss.check_linear_400", round(0.5 * math.sqrt(MU / (RE + 456.5e3)) * dr / (RE + 456.5e3), 1), "m/s",
    "dv ~ v dr/(2r) at mean radius")
di = math.radians(orbit["inclination_deg"] - 51.6)
dv_plane = 2 * v_t * math.sin(di / 2)
rec("iss.plane_change_513", round(dv_plane, 0), "m/s", "2 v sin(di/2), di = 45.79 deg at 513 km")
rec("iss.plane_change_ratio_to_vcirc", round(dv_plane / v_t, 3), "-", "")

# ---- EOSAT-1 propulsion capability (prop.yaml comment numbers, read as constants)
# Iodine baseline since 4 December 2026. The budget lines are the prop.yaml header
# comment's (held constants); the ideal capability is recomputed here as a check.
G0 = 9.80665
m_dry_c, m_prop_c = prop["sc_dry_mass_kg"], prop["propellant_mass_kg"]
m_wet_c = m_dry_c + m_prop_c
cap_ideal = prop["isp_s"] * G0 * math.log(m_wet_c / m_dry_c)
cap_use, need, disposal = 326.9, 65.76, 35.60     # prop.yaml header: usable capability, total required, disposal
rec("prop.capability_ideal", round(cap_ideal, 1), "m/s", "Isp g0 ln(m_wet/m_dry), prop.yaml isp_s 1165 s; header quotes 354 m/s")
rec("prop.capability_usable", cap_use, "m/s", "prop.yaml header: after a 5 % residual and 848 x 12 mg start-up losses")
rec("prop.total_required", need, "m/s", "prop.yaml header")
rec("prop.disposal", disposal, "m/s", "prop.yaml header: 513 km -> 390 km perigee, 34.32 / 0.964")
rec("prop.margin_usable", round(cap_use - need, 1), "m/s", "usable capability - total required")
rec("prop.biasing_line", 3.0, "m/s", "SMA/LTAN biasing allocation, prop.yaml header")
dv_arc = prop["thrust_n"] * 1200.0 / m_wet_c           # one 20-min arc at N1, BOL mass
rec("prop.dv_per_20min_arc", round(dv_arc, 4), "m/s", "0.8 mN x 1200 s / 12.378 kg; prop.yaml quotes 0.078")
rec("prop.cycles_budgeted", 848, "-", "prop.yaml header (109 in the published ground qualification)")
dv_raise400 = hohmann(RE + 400e3, r_t)
rec("iss.raise400_fraction_of_capability", round(100 * dv_raise400 / cap_use, 1), "%", "of the usable 326.9 m/s")
rec("iss.raise400_arcs", round(dv_raise400 / dv_arc), "arcs", "20-min arcs, one per orbit; arc efficiency not applied (lower bound)")
rec("iss.raise400_days", round(dv_raise400 / dv_arc * 2 * math.pi * math.sqrt(r_t ** 3 / MU) / 86400, 0), "days", "at one arc per orbit of the 513 km period")
rec("iss.plane_change_over_capability", round(dv_plane / cap_use, 0), "x", "against the usable capability")

# ---- SSO sensitivity
n = math.sqrt(MU / r_t ** 3)
k = 1.5 * n * J2 * (RE / r_t) ** 2
node_rate = -k * math.cos(i_t)                         # rad/s
rec("sso.node_rate", round(math.degrees(node_rate) * 86400, 4), "deg/day", "J2 secular, circular; Sun 0.9856")
d_rate_di = k * math.sin(i_t)                          # rad/s per rad
di01 = math.radians(0.1)
drift_i = math.degrees(d_rate_di * di01) * 86400 * 365.25   # deg/yr of node
rec("sso.node_drift_per_0.1deg_inc", round(drift_i, 3), "deg/yr", "d(Omega_dot)/di = 1.5 n J2 (R/a)^2 sin i")
rec("sso.ltan_drift_per_0.1deg_inc", round(drift_i / 15 * 60, 1), "min/yr", "15 deg of node = 1 h")
rec("sso.ltan_drift_per_0.1deg_inc_3yr", round(3 * drift_i / 15 * 60, 1), "min", "design life 3 yr")
# altitude: Omega_dot ~ a^-3.5
dh = 10e3
d_rate_da = -3.5 * node_rate / r_t
drift_h = math.degrees(d_rate_da * dh) * 86400 * 365.25
rec("sso.node_drift_per_10km", round(drift_h, 3), "deg/yr", "Omega_dot ~ a^-7/2")
rec("sso.ltan_drift_per_10km", round(drift_h / 15 * 60, 1), "min/yr", "")
rec("sso.ltan_drift_per_10km_3yr", round(3 * drift_h / 15 * 60, 1), "min", "design life 3 yr")
# numerical check by finite difference
def rate(a, inc):
    nn = math.sqrt(MU / a ** 3)
    return -1.5 * nn * J2 * (RE / a) ** 2 * math.cos(inc)
fd_i = (rate(r_t, i_t + di01) - rate(r_t, i_t)) * 86400 * 365.25
fd_h = (rate(r_t + dh, i_t) - rate(r_t, i_t)) * 86400 * 365.25
rec("sso.check_fd_inc", round(math.degrees(fd_i), 3), "deg/yr", "finite difference")
rec("sso.check_fd_alt", round(math.degrees(fd_h), 3), "deg/yr", "finite difference")
dv_inc01 = 2 * v_t * math.sin(di01 / 2)
dv_h10 = hohmann(r_t - dh, r_t)
rec("sso.dv_fix_0.1deg_inc", round(dv_inc01, 1), "m/s", "2 v sin(0.05 deg)")
rec("sso.dv_fix_10km", round(dv_h10, 2), "m/s", "Hohmann 503 -> 513 km")
rec("sso.arcs_fix_0.1deg_inc", round(dv_inc01 / dv_arc), "arcs", "20-min arcs; lower bound, cross-track arcs centred on the nodes")
rec("sso.arcs_fix_10km", round(dv_h10 / dv_arc), "arcs", "20-min arcs; lower bound")
rec("sso.dv_fix_0.1deg_inc_pct_usable", round(100 * dv_inc01 / cap_use, 1), "%", "of 326.9 m/s")
rec("sso.dv_fix_10km_pct_usable", round(100 * dv_h10 / cap_use, 1), "%", "of 326.9 m/s")
rec("sso.arcs_fix_0.1deg_inc_pct_cycles", round(100 * dv_inc01 / dv_arc / 848, 0), "%", "of the 848 budgeted firing cycles")

# ---- beta angle range vs LTAN (low-precision Sun, year 2027)
def sun_radec(jd):
    d = jd - 2451545.0
    g = math.radians((357.529 + 0.98560028 * d) % 360)
    q = (280.459 + 0.98564736 * d) % 360
    L = math.radians(q + 1.915 * math.sin(g) + 0.020 * math.sin(2 * g))
    e = math.radians(23.439 - 0.00000036 * d)
    ra = math.atan2(math.cos(e) * math.sin(L), math.cos(L))
    dec = math.asin(math.sin(e) * math.sin(L))
    return ra, dec, d


def gmst_free_beta(ltan_h, jd):
    """beta for an SSO whose ascending node keeps local mean time ltan_h."""
    ra, dec, d = sun_radec(jd)
    # mean Sun RA (fictitious mean Sun) for local mean time
    ra_mean = math.radians((280.459 + 0.98564736 * d) % 360)
    raan = ra_mean + math.radians((ltan_h - 12.0) * 15.0)
    sb = (math.cos(dec) * math.sin(i_t) * math.sin(raan - ra) + math.sin(dec) * math.cos(i_t))
    return math.degrees(math.asin(sb))


jd0 = 2461406.5  # 2027-01-01
jd_ep = 2461273.0  # 2026-08-20T12:00Z, orbit.yaml t0_epoch
_, _, d_ep = sun_radec(jd_ep)
ra_mean_ep = (280.459 + 0.98564736 * d_ep) % 360
raan_ep = float(orbit["tle_line2"][17:25])
ltan_cfg = 12 + (raan_ep - ra_mean_ep) / 15
rec("beta.ltan_of_config_tle", round(ltan_cfg, 3), "h", f"RAAN {raan_ep} deg vs mean-Sun RA {ra_mean_ep:.2f} deg")
rho = math.asin(RE / r_t)
rec("beta.shadow_limit", round(math.degrees(rho), 1), "deg", "beta* = asin(R/r): no eclipse above")
ltan_rows = {}
for ltan in (9.0, 9.5, 10.0, round(ltan_cfg, 3), 10.5, 11.0, 12.0):
    betas = [gmst_free_beta(ltan, jd0 + dd) for dd in np.arange(0, 365, 1.0)]
    b = np.abs(betas)
    fe = []
    for bb in betas:
        bbr = math.radians(abs(bb))
        if bbr >= rho:
            fe.append(0.0)
        else:
            fe.append(math.acos(math.sqrt(h_t ** 2 + 2 * RE * h_t) / (r_t * math.cos(bbr))) / math.pi)
    ltan_rows[ltan] = (round(float(b.min()), 1), round(float(b.max()), 1),
                       round(min(fe), 3), round(max(fe), 3))
    rec(f"beta.range_LTAN_{ltan}", [round(float(b.min()), 1), round(float(b.max()), 1)], "deg",
        f"|beta| over 2027; cylindrical eclipse fraction {min(fe):.3f}-{max(fe):.3f}")
rec("beta.check_O1_10h", [20.8, 31.2], "deg", "O1 NUMBER_LOG (SGP4 + conical): 20.8-31.2")

# ---- reference price
price, mass_ref = 350e3, 50.0
rec("price.reference_per_kg", round(price / mass_ref), "USD/kg", "[SOA26]: from about $350k for about 50 kg")
m_wet = prop["sc_dry_mass_kg"] + prop["propellant_mass_kg"]
rec("price.eosat1_at_ref_rate", round(price / mass_ref * m_wet / 1e3, 1), "kUSD", "12.378 kg x reference rate")
rec("price.slot_16kg_at_ref_rate", round(price / mass_ref * 16.0 / 1e3, 1), "kUSD",
    "if priced on the 6UXL slot allowance, not the actual mass")
# problem 4: 6U (12 kg) and 12U (24 kg assumed)
rec("prob.price_6U_12kg", round(price / mass_ref * 12 / 1e3, 1), "kUSD", "")
rec("prob.price_12U_24kg", round(price / mass_ref * 24 / 1e3, 1), "kUSD", "")

# ---- weighted trade --------------------------------------------------------
routes = ["SSO rideshare, 6UXL dispenser", "Dedicated small launcher",
          "ISS deployment (J-SSOD)", "Rideshare + orbital transfer vehicle",
          "Secondary on another customer's SSO flight"]
short = ["Rideshare", "Dedicated", "ISS", "Rideshare+OTV", "Secondary"]
gates = {  # must-meet: orbit reachable with EOSAT-1's own delta-v; mass within a published limit
    "ISS deployment (J-SSOD)": ["orbit: 51.6 deg, plane change 5.9 km/s", "mass: 12.378 > 10.8 kg (W6U at 366.0 mm, JX-ESPC-101133 Rev E 2.1.5)"],
}
criteria = ["Orbit and LTAN match", "Mass and envelope compliance", "Schedule certainty",
            "Price", "Hazard acceptance (prop., battery)", "Integration maturity"]
w0 = np.array([0.25, 0.15, 0.20, 0.20, 0.10, 0.10])
# scores 1..5, [ASSUMPTION: author judgement, evidence in Table 1.4 of the chapter]
S = np.array([
    [4, 5, 3, 5, 4, 5],   # rideshare
    [5, 5, 3, 1, 4, 3],   # dedicated
    [1, 1, 3, 3, 2, 4],   # ISS (fails gates anyway)
    [5, 4, 2, 3, 3, 3],   # rideshare + OTV
    [3, 4, 1, 4, 3, 3],   # secondary
], float)
tot = S @ w0
for nme, t in zip(short, tot):
    rec(f"trade.score[{nme}]", round(float(t), 2), "of 5", "")
feasible = [j for j, r_ in enumerate(routes) if r_ not in gates]
best = max(feasible, key=lambda j: tot[j])
rec("trade.winner", short[best], "-", "")
srt = sorted(feasible, key=lambda j: -tot[j])
rec("trade.margin_to_second", round(float(tot[srt[0]] - tot[srt[1]]), 2), "points",
    f"second: {short[srt[1]]}")
# one-at-a-time +-20 %
flips = []
for c in range(len(criteria)):
    for f in (0.8, 1.2):
        w = w0.copy(); w[c] *= f; w /= w.sum()
        t = S @ w
        b = max(feasible, key=lambda j: t[j])
        if b != best:
            flips.append((criteria[c], f, short[b]))
rec("trade.oat_flips", len(flips), "of 12", str(flips))
# random weights: Dirichlet around w0 (concentration 20) and uniform
rng = np.random.default_rng(20261201)
for label, W in (("dirichlet20", rng.dirichlet(w0 * 20, 20000)), ("uniform", rng.dirichlet(np.ones(6), 20000))):
    T = W @ S.T
    T[:, [j for j in range(len(routes)) if j not in feasible]] = -1
    wins = np.bincount(T.argmax(axis=1), minlength=len(routes)) / len(W)
    rec(f"trade.win_fraction_{label}", {short[j]: round(float(wins[j]), 3) for j in range(len(routes))}, "-", "")
# price weight at which rideshare and dedicated tie (scan 0 -> 0.6, rest scaled pro rata)
def scores_with(cidx, cw):
    w = w0.copy(); w[cidx] = 0; w = w / w.sum() * (1 - cw); w[cidx] = cw
    return S @ w
prev = None
for pw in np.linspace(0, 0.6, 6001):
    t = scores_with(3, pw)
    d = t[0] - t[1]
    if prev is not None and prev < 0 <= d:
        rec("trade.price_weight_breakeven_vs_dedicated", round(float(pw), 3), "-",
            "below this price weight the dedicated launcher outscores the rideshare")
        break
    prev = d
# what weight on orbit match makes rideshare+OTV win?
for ow in np.linspace(0, 0.9, 901):
    w = w0.copy(); w[0] = 0; w = w / w.sum() * (1 - ow); w[0] = ow
    t = S @ w
    b = max(feasible, key=lambda j: t[j])
    if b != best:
        rec("trade.orbit_weight_where_winner_changes", round(float(ow), 3), "-", f"new winner {short[b]}")
        break

# problem 2: 3U without propulsion: hazard criterion score 5 for all, mass all 5, price weight up
w3 = np.array([0.20, 0.10, 0.20, 0.35, 0.05, 0.10])
S3 = S.copy(); S3[:, 4] = 5; S3[:, 1] = 5; S3[2, 0] = 2  # ISS orbit acceptable for many 3U science goals
t3 = S3 @ w3
rec("prob.3U_scores", {short[j]: round(float(t3[j]), 2) for j in range(5)}, "of 5",
    "ISS gate removed (3U fits J-SSOD, 1.33 kg/U), orbit score 2")

# problem 3: schedule risk. Primary slips with probability p per quarter, up to N quarters.
p, N = 0.3, 4
probs = [(1 - p) * p ** k for k in range(N)] + [p ** N]
exp_q = sum(k * pr for k, pr in enumerate(probs[:-1])) + N * probs[-1]
rec("prob.sched_P_on_time", round(1 - p, 2), "-", "p = 0.3 per quarter")
rec("prob.sched_P_slip_ge_2q", round(p ** 2, 3), "-", "")
rec("prob.sched_expected_slip_untruncated", round(3 * p / (1 - p), 2), "months", "dT p/(1-p)")
rec("prob.sched_expected_slip", round(exp_q * 3, 2), "months", "truncated at 4 quarters")
# problem 5: LTAN tolerance -- range at 9:30 / 10:30 above
rec("prob.ltan_tolerance_note", "see beta.range_LTAN_*", "-", "")
# problem 1 also: ISS-deployed orbit lifetime context only (no number)

out = HERE / "ch01_results.json"
out.write_text(json.dumps(R, indent=2))
w = max(len(k_) for k_ in R)
for k_, v in R.items():
    print(f"{k_:<{w}}  {v['value']!s:>30} {v['unit']:<8} {v['note']}")
