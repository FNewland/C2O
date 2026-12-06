#!/usr/bin/env python3
"""L1 Chapter 12 -- debris mitigation as a licence condition: every computed number.

Run:  python3 books/L1-space-law-licensing-export/analysis/ch12_debris.py
Writes analysis/ch12_debris.json (read by the Chapter 12 figure scripts and by ch14).

Sections
  D1  Reproduce the H4 baseline (natural and residual lifetimes, disposal dV) with the same
      method as 00_baseline_check.py (prop.yaml: orbit-averaged Gauss equations, CIRA-72
      exponential atmosphere, solar minimum = 0.35 x mean, B = 77.9 kg/m^2, stop at 120 km).
  D2  Lifetime against circular altitude (Figure 12.1) and the altitude that meets 5 yr / 25 yr.
  D3  Disposal sizing: perigee and dV for a target residual lifetime at solar minimum
      (5.0 yr, 4.0 yr) by bisection; perigee sensitivity; the propellant for each.
  D4  Decay histories of the disposal orbit (Figure 12.3).
  D5  Second, independent model: SpaceCDF disposal.py (NRLMSIS 2.1 global-mean table, NOAA
      SWPC cycle-25 prediction, Hathaway cycle 26) for natural decay from 513 km.
  D6  Collision probability screening against ISED D6 (SpaceCDF screening flux).
  D7  Disposal reliability against ISED D11 (series-parallel block model, assumed unit
      reliabilities, labelled as such).
  D8  Re-entry casualty screening (SpaceCDF reentry_casualty) on an assumed component list,
      pending L2 (EOSAT1_EXTENSIONS E-6).
  D9  Rule checks: D9 minimum dimension, D15 apogee, five-year margin.

Standard library + numpy + PyYAML; imports SpaceCDF physics from design/ (MIT).
"""
from __future__ import annotations

import datetime as dt
import json
import math
import sys
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
sys.path.insert(0, str(REPO / "design" / "packages" / "spacecdf-common" / "src"))

MU = 398600.4418          # km^3/s^2
RE = 6378.137             # km
YEAR_S = 365.25 * 86400.0
G0 = 9.80665


def load(rel):
    with open(CFG / rel, encoding="utf-8") as f:
        return yaml.safe_load(f)


orbit = load("orbit.yaml")
prop = load("subsystems/prop.yaml")
geom = load("geometry.yaml")
base = json.loads((HERE / "00_baseline_check.json").read_text(encoding="utf-8"))
H_KM = float(orbit["altitude_km"])
B = float(base["H4"]["inputs"]["B_kg_m2"])            # 77.9 kg/m^2 (prop.yaml comment)
SOLMIN = 0.35
HP_DISP = 390.0

# CIRA-72 exponential atmosphere, as in 00_baseline_check.py (prop.yaml's stated method)
CIRA = [(100, 5.297e-7, 5.877), (110, 9.661e-8, 7.263), (120, 2.438e-8, 9.473),
        (130, 8.484e-9, 12.636), (140, 3.845e-9, 16.149), (150, 2.070e-9, 22.523),
        (180, 5.464e-10, 29.740), (200, 2.789e-10, 37.105), (250, 7.248e-11, 45.546),
        (300, 2.418e-11, 53.628), (350, 9.518e-12, 53.298), (400, 3.725e-12, 58.515),
        (450, 1.585e-12, 60.828), (500, 6.967e-13, 63.822), (600, 1.454e-13, 71.835),
        (700, 3.614e-14, 88.667), (800, 1.170e-14, 124.64), (900, 5.245e-15, 181.05),
        (1000, 3.019e-15, 268.00)]
C_H = np.array([c[0] for c in CIRA], float)
C_R = np.array([c[1] for c in CIRA], float)
C_S = np.array([c[2] for c in CIRA], float)


def rho_vec(h, scale=1.0):
    h = np.atleast_1d(np.asarray(h, float))
    i = np.clip(np.searchsorted(C_H, h, side="right") - 1, 0, len(CIRA) - 1)
    return scale * C_R[i] * np.exp(-(h - C_H[i]) / C_S[i])


NU = np.linspace(0.0, 2 * math.pi, 721)[:-1]


def lifetime(ha_km, hp_km, scale, h_stop=120.0, history=False):
    """Same model as 00_baseline_check.lifetime_years: orbit-averaged Gauss equations
    integrated with scipy RK45 (rtol 1e-8).  Review 2026-12-03: replaces a fixed-fraction
    explicit Euler step that overstated lifetimes by about 1.3 %.  With history=True the
    dense solution is sampled every 10 days (t_yr, apogee_km, perigee_km)."""
    from scipy.integrate import solve_ivp
    Bkm = B * 1e6
    cosnu = np.cos(NU)

    def rates(_t, y):
        a, e = y[0], max(0.0, y[1])
        p = a * (1 - e * e)
        r = p / (1 + e * cosnu)
        v = np.sqrt(MU * (2.0 / r - 1.0 / a))
        dens = rho_vec(r - RE, scale) * 1e9
        aD = 0.5 * dens * v * v / Bkm
        w = (1 - e * e) ** 1.5 / (1 + e * cosnu) ** 2
        w = w / w.sum()
        dadt = float(np.sum(w * (-2.0 * a * a * v / MU * aD)))
        dedt = float(np.sum(w * (-2.0 * (e + cosnu) / v * aD))) if e > 1e-6 else 0.0
        return [dadt, dedt]

    def reentry(_t, y):
        return y[0] * (1 - max(0.0, y[1])) - RE - h_stop
    reentry.terminal = True
    a0 = RE + (ha_km + hp_km) / 2.0
    e0 = (ha_km - hp_km) / (2.0 * a0)
    sol = solve_ivp(rates, (0.0, 5000 * YEAR_S), [a0, e0], method="RK45", events=reentry,
                    rtol=1e-8, atol=[1e-6, 1e-10], max_step=5 * 86400.0, dense_output=history)
    t_end = float(sol.t_events[0][0])
    if not history:
        return t_end / YEAR_S
    ts = np.append(np.arange(0.0, t_end, 10 * 86400.0), t_end)
    a_s, e_s = sol.sol(ts)
    e_s = np.maximum(e_s, 0.0)
    hist = [(t / YEAR_S, a * (1 + e) - RE, a * (1 - e) - RE) for t, a, e in zip(ts, a_s, e_s)]
    return t_end / YEAR_S, hist


def dv_perigee(h1, hp):
    r1, rp = RE + h1, RE + hp
    return (math.sqrt(MU / r1) - math.sqrt(MU * (2.0 / r1 - 2.0 / (r1 + rp)))) * 1e3


R = {"generated": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")}

# ---------------- D1 reproduce H4 ----------------
d1 = {"natural_mean_yr": lifetime(H_KM, H_KM, 1.0), "natural_solmin_yr": lifetime(H_KM, H_KM, SOLMIN),
      "disposal_mean_yr": lifetime(H_KM, HP_DISP, 1.0), "disposal_solmin_yr": lifetime(H_KM, HP_DISP, SOLMIN),
      "dv_disposal_mps": dv_perigee(H_KM, HP_DISP)}
for k, v in d1.items():
    assert abs(round(v, 2) - base["H4"][k]) < 0.011, (k, v, base["H4"][k])
# limiting case: lifetime scales exactly as 1/density-scale for a fixed shape of rho(h)
d1["check_ratio_solmin_over_mean_natural"] = d1["natural_solmin_yr"] / d1["natural_mean_yr"]
d1["check_1_over_0p35"] = 1 / SOLMIN
d1["margin_to_5yr_solmin_yr"] = 5.0 - d1["disposal_solmin_yr"]
d1["margin_to_5yr_solmin_pct"] = 100 * d1["margin_to_5yr_solmin_yr"] / 5.0
# independent check: single-scale-height closed form, t ~ B H / (rho0 sqrt(mu a)) (dh >> H)


def closed_form_years(h, scale=1.0):
    i = int(np.clip(np.searchsorted(C_H, h, side="right") - 1, 0, len(CIRA) - 1))
    Hm = C_S[i] * 1e3
    r0 = float(rho_vec(h, scale)[0])
    sq = math.sqrt(MU * 1e9 * (RE + h) * 1e3)
    return B * Hm / (r0 * sq) / YEAR_S


d1["check_closed_form_513_mean_yr"] = closed_form_years(H_KM)
d1["check_closed_form_450_mean_yr"] = closed_form_years(450.0)
d1["lifetime_450_mean_integrated_yr"] = lifetime(450.0, 450.0, 1.0)
d1["check_initial_decay_km_per_day"] = float(rho_vec(H_KM)[0]) * 1e9 * math.sqrt(MU * (RE + H_KM)) / (B * 1e6) * 86400
R["D1"] = {k: round(v, 3) for k, v in d1.items()}

# ---------------- D2 lifetime vs altitude ----------------
alts = list(range(350, 701, 25))
curve = {"alt_km": alts,
         "mean_yr": [round(lifetime(h, h, 1.0), 3) for h in alts],
         "solmin_yr": [round(lifetime(h, h, SOLMIN), 3) for h in alts]}


def alt_for(years, scale, lo=350.0, hi=750.0):
    for _ in range(30):
        mid = 0.5 * (lo + hi)
        if lifetime(mid, mid, scale) <= years:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


curve["alt_5yr_mean_km"] = round(alt_for(5.0, 1.0), 1)
curve["alt_5yr_solmin_km"] = round(alt_for(5.0, SOLMIN), 1)
curve["alt_25yr_mean_km"] = round(alt_for(25.0, 1.0, 450, 800), 1)
curve["alt_25yr_solmin_km"] = round(alt_for(25.0, SOLMIN, 450, 800), 1)
R["D2"] = curve

# ---------------- D3 disposal sizing ----------------


def perigee_for(years, scale, lo=200.0, hi=H_KM - 1.0):
    for _ in range(30):
        mid = 0.5 * (lo + hi)
        if lifetime(H_KM, mid, scale) <= years:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


# Iodine baseline (prop.yaml since 2026-12-04; S5 Ch 9-10): 20-min arcs of 0.0776 m/s,
# apsis efficiency 0.964 for the disposal, Isp 1165 s, 213 mg of iodine per arc from all causes
# in the simulator (design note 11.1). Former module (LMP-103S, 0.400 kg, 0.145 kg used in the
# active phase, Isp 205/196 s at the disposal) kept for the former-baseline comparison.
m_wet = float(prop["sc_dry_mass_kg"]) + float(prop["propellant_mass_kg"])
ISP_IO, F_IO = float(prop["isp_s"]), float(prop["thrust_n"])
DV_ARC = F_IO / m_wet * 1200.0
PHI = math.pi * 1200.0 / (86400.0 / 15.24)
ETA_APSIS = (1 + math.sin(PHI) / PHI) / 2
MG_PER_ARC = 213.0
m_before_disposal_io = m_wet - m_wet * (1 - math.exp(-24.64 / (ISP_IO * G0)))   # S5 Ch 10 active phase 24.64 m/s
M_WET_FORMER = 12.40
m_before_disposal = M_WET_FORMER - 0.145     # former prop.yaml: active phase used 0.145 kg


def prop_mass(dv, isp, m0=m_before_disposal):
    return m0 * (1 - math.exp(-dv / (isp * G0)))


def iodine_for(dv_imp):
    dv_arcs = dv_imp / ETA_APSIS
    arcs = dv_arcs / DV_ARC
    return {"dv_arcs_mps": round(dv_arcs, 2), "arcs": round(arcs, 1),
            "iodine_g_rocket": round(1e3 * prop_mass(dv_arcs, ISP_IO, m_before_disposal_io), 1),
            "iodine_g_sim": round(arcs * MG_PER_ARC / 1e3, 1),
            "days": round(arcs / 15.24, 1)}


d3 = {}
for target in (5.0, 4.0):
    hp = perigee_for(target, SOLMIN)
    dv = dv_perigee(H_KM, hp)
    d3[f"target_{target:.1f}yr_solmin"] = {"perigee_km": round(hp, 1), "dv_mps": round(dv, 2),
                                           "iodine": iodine_for(dv),
                                           "former_prop_kg_isp196": round(prop_mass(dv, 196.0), 3),
                                           "former_prop_kg_isp205": round(prop_mass(dv, 205.0), 3)}
d3["sensitivity_km_per_mps"] = round((H_KM - HP_DISP) / d1["dv_disposal_mps"], 2)
d3["iodine_390"] = iodine_for(d1["dv_disposal_mps"])
d3["eta_apsis"] = round(ETA_APSIS, 4)
d3["dv_per_arc_mps"] = round(DV_ARC, 4)
d3["former_prop_390_kg_isp196"] = round(prop_mass(d1["dv_disposal_mps"], 196.0), 3)
d3["former_prop_390_kg_isp205"] = round(prop_mass(d1["dv_disposal_mps"], 205.0), 3)
d3["reserve_1p1_dv_mps"] = round(1.1 * d1["dv_disposal_mps"] / ETA_APSIS, 2)       # prop.yaml rounds to 40
d3["former_reserve_1p1_dv_mps"] = round(1.1 * d1["dv_disposal_mps"], 2)
d3["capability_iodine_mps"] = round(ISP_IO * G0 * math.log(m_wet / float(prop["sc_dry_mass_kg"])), 1)
d3["disposal_fraction_of_capability"] = round(d1["dv_disposal_mps"] / ETA_APSIS / d3["capability_iodine_mps"], 3)
# perigee reached if the campaign stops at 30 m/s (O1 problem 19.5): invert dv_perigee
lo, hi = 300.0, H_KM
for _ in range(60):
    mid = 0.5 * (lo + hi)
    if dv_perigee(H_KM, mid) > 30.0:
        lo = mid
    else:
        hi = mid
hp30 = 0.5 * (lo + hi)
d3["perigee_after_30mps_km"] = round(hp30, 1)
d3["arcs_for_30mps"] = round(30.0 / ETA_APSIS / DV_ARC, 0)
d3["residual_solmin_after_30mps_yr"] = round(lifetime(H_KM, hp30, SOLMIN), 2)
# six-burn perigee ladder (equal dV per burn), cf. NOM-014 Step 1
ladder = []
for k in range(7):
    dvk = k * d1["dv_disposal_mps"] / 6.0
    lo, hi = 300.0, H_KM + 1e-9
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if dv_perigee(H_KM, mid) > dvk:
            lo = mid
        else:
            hi = mid
    ladder.append(round(0.5 * (lo + hi), 1))
d3["six_burn_perigees_km"] = ladder
d3["dv_per_burn_mps"] = round(d1["dv_disposal_mps"] / 6.0, 2)
# independent check of dV: energy route.  dE = v*dv; apogee speed from angular momentum
r1, rp = RE + H_KM, RE + HP_DISP
a2 = 0.5 * (r1 + rp)
va_h = math.sqrt(MU * a2 * (1 - ((r1 - rp) / (r1 + rp)) ** 2)) / r1        # h / r_a
d3["check_dv_angular_momentum_mps"] = round((math.sqrt(MU / r1) - va_h) * 1e3, 2)
R["D3"] = d3

# ---------------- D4 decay histories ----------------
hist = {}
for name, scale in (("mean", 1.0), ("solmin", SOLMIN)):
    t_end, h = lifetime(H_KM, HP_DISP, scale, history=True)
    h = np.array(h)
    idx = np.linspace(0, len(h) - 1, min(400, len(h))).astype(int)
    hist[name] = {"t_yr": [round(x, 4) for x in h[idx, 0]], "apogee_km": [round(x, 2) for x in h[idx, 1]],
                  "perigee_km": [round(x, 2) for x in h[idx, 2]], "t_end_yr": round(t_end, 3)}
R["D4"] = hist

# ---------------- D5 SpaceCDF second model ----------------
from spacecdf_common.physics import disposal as sd   # noqa: E402

t0 = dt.datetime.fromisoformat(orbit["t0_epoch"].replace("Z", "+00:00"))
t0_year = t0.year + (t0.timetuple().tm_yday - 0.5) / 365.25
area = float(prop["sc_dry_mass_kg"]) / (2.2 * B)          # 0.070 m^2, the area behind B
d5 = {"start_year": round(t0_year, 3), "area_m2": round(area, 4), "cd": 2.2, "mass_kg": float(prop["sc_dry_mass_kg"])}
for sc in ("strong", "nominal", "weak"):
    d5[f"natural_from_T0_{sc}_yr"] = round(sd.decay_lifetime_years(H_KM, t0_year, d5["mass_kg"], area, sc), 2)
# decay starting at the planned end of operations, T0 + 2 yr (prop.yaml active phase; D2 X-07/X-08)
eoo = t0_year + 2.0
for sc in ("strong", "nominal", "weak"):
    d5[f"natural_from_EOO_{sc}_yr"] = round(sd.decay_lifetime_years(H_KM, eoo, d5["mass_kg"], area, sc), 2)
# the SpaceCDF circular model from the disposal orbit's mean altitude (bracketing only)
hbar = 0.5 * (H_KM + HP_DISP)
for sc in ("nominal", "weak"):
    d5[f"circular_{hbar:.1f}km_from_EOO_{sc}_yr"] = round(sd.decay_lifetime_years(hbar, eoo, d5["mass_kg"], area, sc), 2)
    d5[f"circular_390km_from_EOO_{sc}_yr"] = round(sd.decay_lifetime_years(HP_DISP, eoo, d5["mass_kg"], area, sc), 2)
d5["f107_at_T0"] = round(sd.f107_at(t0_year), 1)
d5["f107_at_EOO_nominal"] = round(sd.f107_at(eoo, "nominal"), 1)
# CIRA-72 bracket for the eccentric orbit: circular at 390 km and at the mean altitude
d5["cira_circ_390_mean_yr"] = round(lifetime(HP_DISP, HP_DISP, 1.0), 2)
d5["cira_circ_hbar_mean_yr"] = round(lifetime(hbar, hbar, 1.0), 2)
# estimate of the eccentric-orbit residual life in the SpaceCDF model: scale its circular
# mean-altitude result by the eccentric/circular ratio of the CIRA-72 model (an estimate)
ratio = d1["disposal_mean_yr"] / lifetime(hbar, hbar, 1.0)
d5["ecc_over_circ_ratio_cira"] = round(ratio, 3)
for sc in ("nominal", "weak"):
    d5[f"est_disposal_orbit_from_EOO_{sc}_yr"] = round(ratio * sd.decay_lifetime_years(hbar, eoo, d5["mass_kg"], area, sc), 2)
R["D5"] = d5

# ---------------- D6 collision probability screening ----------------
flux = sd._flux_large_per_m2_yr(H_KM)                     # objects >= 10 cm, /m^2/yr (screening)
ops_years = 2.0                                          # prop.yaml active phase (D2 X-08)
pc_large = 1 - math.exp(-flux * area * ops_years)
pc_small = 1 - math.exp(-flux * sd._flux_small_ratio() * area * ops_years)
# tumbling-average area (bus S/4 + wings A/2) as an upper case
bx, by, bz = geom["bus"]["size_m"]
s_bus = 2 * (bx * by + by * bz + bx * bz)
wings = sum(w["panels"] * w["panel_size_m"][0] * w["panel_size_m"][1] for w in geom["wings"].values()) \
    if isinstance(geom.get("wings"), dict) else None
R["D6"] = {"flux_large_per_m2_yr": float(f"{flux:.3e}"), "area_m2": round(area, 4), "ops_years": ops_years,
           "pc_large": float(f"{pc_large:.2e}"), "pc_small": float(f"{pc_small:.2e}"),
           "limit_large": 1e-3, "limit_small": 1e-2,
           "check_linear_pc_large": float(f"{flux * area * ops_years:.2e}"),
           "pc_large_tumbling_0p214m2": float(f"{1 - math.exp(-flux * 0.214 * ops_years):.2e}"),
           "pc_large_area_x5": float(f"{1 - math.exp(-flux * 5 * area * ops_years):.2e}")}

# ---------------- D7 disposal reliability (assumed unit reliabilities) ----------------
# [ASSUMPTION: three-year end-of-life reliabilities, illustrative, not EOSAT-1 data]
units = {
    "TT&C uplink (two receivers, either works)": ("parallel", 0.95, 2),
    "OBC and command chain": ("series", 0.97, 1),
    "EPS at end of life (power for preheat and burns)": ("series", 0.97, 1),
    "AOCS (retrograde yaw hold, attitude < 2 deg)": ("series", 0.95, 1),
    # iodine baseline: the former feed (two latch-valve branches) and thruster/FCV/catalyst-bed
    # blocks are replaced by the two neutraliser filaments and the thruster with its power unit.
    # [ASSUMPTION: the former unit values are kept until a basis for the iodine unit exists; the
    # 30-day campaign also lengthens the time the AOCS and EPS blocks must survive (S5 Ch 15).]
    "Neutralisers (two filaments, either works)": ("parallel", 0.97, 2),
    "Thruster, power unit and grids": ("series", 0.96, 1),
}
rel = 1.0
rows = []
for name, (kind, r, n) in units.items():
    rb = 1 - (1 - r) ** n if kind == "parallel" else r
    rel *= rb
    rows.append({"block": name, "kind": kind, "unit_R": r, "n": n, "block_R": round(rb, 4)})
d7 = {"blocks": rows, "P_disposal": round(rel, 4), "limit": 0.90}
# what single-string thruster reliability brings P to 0.90, others fixed
others = rel / 0.96
d7["product_of_other_blocks"] = round(others, 4)
d7["thruster_R_needed_for_0p90"] = round(0.90 / others, 4)   # > 1 means unreachable by the thruster alone
# sensitivity: same blocks, AOCS and thruster at 0.90
d7["P_disposal_pessimistic"] = round(rel / (0.95 * 0.96) * (0.90 * 0.90), 4)
d7["aocs_R_needed_for_0p90"] = round(0.90 * 0.95 / rel, 4)
# redundant thruster branch (two thrusters in parallel)
d7["P_disposal_two_thrusters"] = round(rel / 0.96 * (1 - 0.04 ** 2), 4)
# independent check: product by logs
d7["check_log_sum"] = round(math.exp(sum(math.log(x["block_R"]) for x in rows)), 4)
R["D7"] = d7

# ---------------- D8 casualty screening (assumed component list) ----------------
from spacecdf_common.physics import debris as sdeb   # noqa: E402

# [ASSUMPTION: component list for screening only; L2 owns the real list (E-6)]
components = [
    {"name": "4x reaction wheel", "mass_kg": 0.13, "quantity": 4},        # inside aocs node 0.9 kg (tcs.yaml)
    {"name": "battery pack (18650 cells)", "mass_kg": 0.50, "quantity": 1},  # eps.yaml ~500 g
    {"name": "imager lens and filter assembly", "mass_kg": 0.25, "quantity": 1},  # inside payload 1.1 kg
    {"name": "star tracker optic", "mass_kg": 0.05, "quantity": 2},
    # the former "titanium thruster and valve body" (0.10 kg) is removed: the iodine unit has no
    # titanium or pressurised part (design note 11.7); L2 owns the real list (E-6)
    {"name": "fasteners", "mass_kg": 0.15, "quantity": 1},
]
cas = sdeb.reentry_casualty(components, float(orbit["inclination_deg"]))
R["D8"] = {"components": components, "dca_m2": cas["dca_m2"], "population_density_km2": cas["population_density_km2"],
           "casualty_expectation": cas["casualty_expectation"], "one_in": cas["one_in"], "limit": cas["limit"],
           "compliant": cas["compliant"], "surviving_mass_kg": cas["surviving_mass_kg"],
           "fragments_counted": sum(1 for f in cas["fragments"] if f["counted"]),
           "check_dca_x_density": float(f"{cas['dca_m2'] * cas['population_density_km2'] * 1e-6:.3e}"),
           "method": cas["method"]}

# ---------------- D9 rule checks ----------------
R["D9"] = {"max_latitude_ground_track_deg": round(180.0 - float(orbit["inclination_deg"]), 2),"smallest_dimension_cm": round(100 * min(geom["bus"]["size_m"]), 1), "D9_limit_cm": 10.0,
           "apogee_max_km_config_comment": 530.0, "D15_limit_km": 600.0,
           "natural_meets_25yr_solmin": d1["natural_solmin_yr"] <= 25.0,
           "natural_meets_5yr_solmin": d1["natural_solmin_yr"] <= 5.0,
           "disposal_meets_5yr_solmin": d1["disposal_solmin_yr"] <= 5.0,
           "bus_surface_m2": round(s_bus, 4)}

out = HERE / "ch12_debris.json"
out.write_text(json.dumps(R, indent=1), encoding="utf-8")
brief = {k: v for k, v in R.items() if k not in ("D4",)}
print(json.dumps(brief, indent=1))
print("written", out.relative_to(REPO))
