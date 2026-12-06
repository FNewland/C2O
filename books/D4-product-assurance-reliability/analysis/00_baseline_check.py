#!/usr/bin/env python3
"""D4 Product Assurance and Reliability -- baseline check (planning pass, 2026-12-01).

Loads the EOSAT-1 configuration values this volume rests on and computes its six headline
numbers, each with an independent check. Standard library + numpy + PyYAML only.

    python3 analysis/00_baseline_check.py            # human-readable report
    python3 analysis/00_baseline_check.py --json     # machine-readable (for NUMBERS.md)

H1  EOSAT-1 mission reliability over the 3-year design life (reliability block diagram,
    C2O planning failure rates, EOSAT-1 redundancy architecture) and the single-string
    comparison. Check: Monte Carlo simulation of the same architecture.
H2  Cold-standby OBC pair (OBC-A/B): closed form with dormant failure rate vs Monte Carlo,
    plus the two limiting cases (dormant rate -> 0, dormant rate -> operating rate).
H3  First-year survival of a launched CubeSat from the published GSFC Weibull fit
    (Kaminskiy 2015: beta 0.54, eta 200.25 d). Check: Weibull median vs the reported
    Kaplan-Meier median of 110 d.
H4  Small-satellite failure fraction 2009-2016 (Jacklin 2019: 42.6 % of 383) with a 95 %
    Wilson interval. Check: exact Clopper-Pearson interval by bisection.
H5  Minimum voltage rating of a ceramic capacitor on the EOSAT-1 unregulated bus
    (EEE-INST-002 voltage derating factor 0.60). Check: stress ratio of the selected
    standard rating at the highest bus voltage any config defines.
H6  Stored energies that set the safety case: battery (100 Wh) and propellant-tank
    pressurant (22 bar BOL, ullage from tank volume and propellant mass).
    Check: isothermal and adiabatic expansion bracket the pneumatic energy.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[3]          # .../c2o
CFG = ROOT / "sim" / "configs" / "eosat1"
RATES = ROOT / "design" / "configs" / "reliability_rates.yaml"
HOURS_PER_YEAR = 365.25 * 24.0
RNG = np.random.default_rng(20261201)
N_MC = 400_000


def load(p: Path) -> dict:
    with p.open(encoding="utf-8") as f:
        return yaml.safe_load(f)


eps = load(CFG / "subsystems" / "eps.yaml")
aocs = load(CFG / "subsystems" / "aocs.yaml")
prop = load(CFG / "subsystems" / "prop.yaml")
sim = load(CFG / "simulation.yaml")
rates = load(RATES)

FIT = {k: v["fit"] for k, v in rates["types"].items()}
ONE_SHOT = {k: v.get("one_shot", 1.0) for k, v in rates["types"].items()}
DORMANT = float(rates["dormant_ratio"])
DEFAULT_FIT = float(rates["default_fit"])

# ---------------------------------------------------------------------------- inputs
design_life_y = float(eps["array_losses"]["design_life_years"])          # 3.0
T = design_life_y * HOURS_PER_YEAR                                        # h
n_wheels = int(aocs["reaction_wheels"]["count"])                          # 4


def lam(fit: float) -> float:
    """failures per hour from FIT (failures per 1e9 h)."""
    return fit * 1e-9


def r_exp(fit: float, t: float = T) -> float:
    return math.exp(-lam(fit) * t)


def r_cold_pair(fit: float, t: float = T, d: float = DORMANT) -> float:
    """Two identical units, one operating, one cold spare failing at d*lambda while dormant,
    perfect switching. R = e^{-lt} [1 + (1/d)(1 - e^{-d l t})]."""
    l = lam(fit)
    if d == 0.0:
        return math.exp(-l * t) * (1.0 + l * t)
    return math.exp(-l * t) * (1.0 + (1.0 - math.exp(-d * l * t)) / d)


def r_k_of_n(r: float, k: int, n: int) -> float:
    return sum(math.comb(n, i) * r**i * (1 - r) ** (n - i) for i in range(k, n + 1))


# EOSAT-1 mission-success chain. Architecture from the flight manual (00_mission_overview.md
# §4.3, 02_aocs.md §2.1, 04_obdh.md §2.1) and ttc.yaml; unit types and rates from the C2O
# planning table. [ASSUMPTION] lines are listed in NUMBERS.md.
BLOCKS = [
    # name, type, arrangement, params
    ("structure", "structure", "single", {}),
    ("harness", "harness", "single", {}),
    ("EPS control/MPPT", None, "single", {"fit": FIT["eps"] / 2}),          # [ASSUMPTION] half of eps FIT
    ("PDM A/B", None, "cold", {"fit": FIT["eps"] / 2}),                       # cold-redundant PDM
    ("battery (BPX 8S1P)", "battery", "single", {}),
    ("solar wings (1 of 2)", "solar_array", "k_of_n", {"k": 1, "n": 2}),       # see H1 check on power
    ("body panels", "solar_array", "single", {"one_shot": 1.0}),             # body-mounted, no deployment
    ("OBC A/B", "obc", "cold", {}),
    ("S-band transponder P/R", "transceiver", "cold", {}),
    ("S-band patches (burn-wire release)", "antenna", "single", {}),
    ("reaction wheels (3 of 4)", "reaction_wheel", "k_of_n", {"k": 3, "n": n_wheels}),
    ("star cameras (1 of 2, hot)", "star_tracker", "k_of_n", {"k": 1, "n": 2}),
    ("magnetometer (single string)", None, "single", {"fit": DEFAULT_FIT}),  # no C2O type -> default
    ("magnetorquers (3 rods)", "magnetorquer", "series", {"n": 3}),
    ("gyro unit", None, "single", {"fit": DEFAULT_FIT}),                     # no C2O type -> default
    ("CSS assembly", "sun_sensor", "single", {}),
    ("thermal (heaters, thermostats)", "thermal", "single", {}),
    ("payload imager", "payload", "single", {}),
]
# Outside the mission-success chain (reported separately): UHF beacon (lifeline only), GPS
# (degradation: time and orbit fall back to ground OD), propulsion (disposal function).
OUTSIDE = [("UHF beacon", "transceiver"), ("GPS receiver", "gnss"), ("propulsion module", "thruster")]


def block_r(arr: str, typ: str | None, p: dict, t: float = T, redundant: bool = True) -> float:
    fit = p.get("fit", FIT.get(typ, DEFAULT_FIT) if typ else DEFAULT_FIT)
    shot = p.get("one_shot", ONE_SHOT.get(typ, 1.0) if typ else 1.0)
    if arr == "single":
        return shot * r_exp(fit, t)
    if arr == "series":
        return (shot * r_exp(fit, t)) ** p["n"]
    if arr == "cold":
        return r_cold_pair(fit, t) if redundant else r_exp(fit, t)
    if arr == "k_of_n":
        r1 = shot * r_exp(fit, t)
        if not redundant:                      # single-string: k units, all needed
            return r1 ** p["k"]
        return r_k_of_n(r1, p["k"], p["n"])
    raise ValueError(arr)


def system_r(t: float = T, redundant: bool = True) -> tuple[float, list[tuple[str, float]]]:
    rows = [(n, block_r(a, ty, p, t, redundant)) for n, ty, a, p in BLOCKS]
    return math.prod(r for _, r in rows), rows


def mc_system(t: float = T) -> float:
    """Monte Carlo of the redundant architecture: sample unit lifetimes, apply the logic."""
    ok = np.ones(N_MC, dtype=bool)
    for name, typ, arr, p in BLOCKS:
        fit = p.get("fit", FIT.get(typ, DEFAULT_FIT) if typ else DEFAULT_FIT)
        shot = p.get("one_shot", ONE_SHOT.get(typ, 1.0) if typ else 1.0)
        l = lam(fit)
        if arr == "single":
            alive = (RNG.random(N_MC) < shot) & (RNG.exponential(1 / l, N_MC) > t)
        elif arr == "series":
            alive = np.ones(N_MC, bool)
            for _ in range(p["n"]):
                alive &= (RNG.random(N_MC) < shot) & (RNG.exponential(1 / l, N_MC) > t)
        elif arr == "cold":
            t1 = RNG.exponential(1 / l, N_MC)                 # primary life
            td = RNG.exponential(1 / (DORMANT * l), N_MC)     # spare life while dormant
            t2 = RNG.exponential(1 / l, N_MC)                 # spare life once switched on
            alive = (t1 > t) | ((td > t1) & (t1 + t2 > t))
        elif arr == "k_of_n":
            cnt = np.zeros(N_MC, int)
            for _ in range(p["n"]):
                cnt += (RNG.random(N_MC) < shot) & (RNG.exponential(1 / l, N_MC) > t)
            alive = cnt >= p["k"]
        ok &= alive
    return float(ok.mean())


# ---------------------------------------------------------------------------- H1
R_red, rows = system_r()
R_ss, _ = system_r(redundant=False)
R_red_1y, _ = system_r(t=HOURS_PER_YEAR)
R_mc = mc_system()
se_mc = math.sqrt(R_mc * (1 - R_mc) / N_MC)
unrel = sorted(((n, 1 - r) for n, r in rows), key=lambda x: -x[1])
# one-wing power check (estimated): peak share of one wing in the 88.6 W BOL peak
K_bol = 292.0                                   # W/m2, eps.yaml array_losses comment (BOL)
wing_area = eps["solar_panels"]["wing_py_area_m2"]
peak_total = 88.6                               # W, eps.yaml comment / manual 00 §4.2
gen_eol_worst = 45.1                            # W orbit-average, NUMBER_LOG power profiles
load_nominal = 22.9                             # W orbit-average, NUMBER_LOG power profiles
one_wing_share = (K_bol * wing_area) / peak_total
gen_one_wing = gen_eol_worst * (1 - one_wing_share)

# ---------------------------------------------------------------------------- H2
fit_obc = FIT["obc"]
R_obc_single = r_exp(fit_obc)
R_obc_cold = r_cold_pair(fit_obc)
R_obc_cold_d0 = r_cold_pair(fit_obc, d=0.0)
R_obc_hot = 1 - (1 - R_obc_single) ** 2          # d = 1 limit equals hot parallel
R_obc_cold_d1 = r_cold_pair(fit_obc, d=1.0)
l = lam(fit_obc)
N2 = 16_000_000                                   # large: the quantity of interest is 1 - R ~ 1e-3
t1 = RNG.exponential(1 / l, N2); td = RNG.exponential(1 / (DORMANT * l), N2); t2 = RNG.exponential(1 / l, N2)
R_obc_mc = float(((t1 > T) | ((td > t1) & (t1 + t2 > T))).mean())
se_obc = math.sqrt(R_obc_mc * (1 - R_obc_mc) / N2)
del t1, td, t2

# ---------------------------------------------------------------------------- H3
beta, eta = 0.54, 200.25                         # Kaminskiy (GSFC) 2015, days
R_1y_weib = math.exp(-((365.25 / eta) ** beta))
median_weib = eta * math.log(2) ** (1 / beta)
km_median = 110.0
haz_ratio = (30 / eta) ** (beta - 1) / (365 / eta) ** (beta - 1)  # h(30 d)/h(365 d)

# ---------------------------------------------------------------------------- H4
n_j, p_j = 383, 0.426
x_j = round(p_j * n_j)


def wilson(x: int, n: int, z: float = 1.959964) -> tuple[float, float]:
    ph = x / n
    c = (ph + z * z / (2 * n)) / (1 + z * z / n)
    h = z * math.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return c - h, c + h


def binom_cdf(k: int, n: int, p: float) -> float:
    return sum(math.comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(0, k + 1))


def clopper_pearson(x: int, n: int, a: float = 0.05) -> tuple[float, float]:
    def bis(f, lo, hi):
        for _ in range(200):
            mid = 0.5 * (lo + hi)
            if f(mid) > 0:
                lo = mid
            else:
                hi = mid
        return 0.5 * (lo + hi)
    lower = bis(lambda p: (a / 2) - (1 - binom_cdf(x - 1, n, p)), 0.0, 1.0)
    upper = bis(lambda p: binom_cdf(x, n, p) - a / 2, 0.0, 1.0)
    return lower, upper


w_lo, w_hi = wilson(x_j, n_j)
cp_lo, cp_hi = clopper_pearson(x_j, n_j)

# ---------------------------------------------------------------------------- H5
v_bat_max = float(eps["battery"]["soc_100_v"])                 # 33.6 V
v_ov = float(sim["eps"]["bus_protection"]["ov_v"])             # 34.0 V
v_worst = max(v_bat_max, v_ov)
derate_ceramic = 0.60                                           # EEE-INST-002 Table 4 (CKS/CKR/CDR/CCR)
v_rated_min = v_worst / derate_ceramic
std_ratings = [16, 25, 35, 50, 63, 100, 200]
v_selected = next(v for v in std_ratings if v >= v_rated_min)
stress_ratio = v_worst / v_selected

# ---------------------------------------------------------------------------- H6
# Former LMP-103S blowdown tank, held constants (prop.yaml at commit 300f32c). The iodine thruster
# that replaced it on 2026-12-04 has no pressurised tank (iodine vapour <= 12.1 kPa at 113.7 C).
FORMER_TANK = {"tank_volume_cm3": 560.0, "propellant_mass_kg": 0.400, "propellant_density_kg_m3": 1240.0,
               "tank_pressure_bol_bar": 22.0, "tank_pressure_eol_bar": 9.33}
E_bat_kJ = float(eps["battery"]["capacity_wh"]) * 3.6           # Wh -> kJ
V_tank = float(FORMER_TANK["tank_volume_cm3"]) * 1e-6
V_prop = float(FORMER_TANK["propellant_mass_kg"]) / float(FORMER_TANK["propellant_density_kg_m3"])
V_ull = V_tank - V_prop
p0 = float(FORMER_TANK["tank_pressure_bol_bar"]) * 1e5
pa = 1.01325e5
E_iso = p0 * V_ull * math.log(p0 / pa)
gam = 1.4                                                       # [ASSUMPTION] N2 pressurant
E_adi = p0 * V_ull / (gam - 1) * (1 - (pa / p0) ** ((gam - 1) / gam))
p_eol_check = float(FORMER_TANK["tank_pressure_bol_bar"]) * V_ull / V_tank   # vs tank_pressure_eol_bar

# ---------------------------------------------------------------------------- report
res = {
    "inputs": {
        "design_life_years": design_life_y, "T_hours": T, "wheels": n_wheels,
        "dormant_ratio": DORMANT, "fit_table": str(RATES.relative_to(ROOT)),
        "battery_wh": eps["battery"]["capacity_wh"], "v_bat_max": v_bat_max, "v_ov": v_ov,
        "tank_cm3_former": FORMER_TANK["tank_volume_cm3"], "tank_bar_bol_former": FORMER_TANK["tank_pressure_bol_bar"],
        "propellant_kg": prop["propellant_mass_kg"], "propellant": prop["propellant"], "rho_former": FORMER_TANK["propellant_density_kg_m3"],
    },
    "H1": {"R_3y_redundant": R_red, "R_3y_single_string": R_ss, "R_1y_redundant": R_red_1y,
           "R_3y_MC": R_mc, "MC_1sigma": se_mc, "MC_minus_closed_in_sigma": (R_mc - R_red) / se_mc,
           "top_unreliability": unrel[:6], "one_wing_share_of_peak": one_wing_share,
           "gen_one_wing_eol_W": gen_one_wing, "load_nominal_W": load_nominal},
    "H2": {"R_single": R_obc_single, "R_cold": R_obc_cold, "R_cold_MC": R_obc_mc, "MC_1sigma": se_obc,
           "limit_d0": R_obc_cold_d0, "limit_d1": R_obc_cold_d1, "hot_parallel": R_obc_hot},
    "H3": {"R_1y_after_launch": R_1y_weib, "median_days": median_weib, "KM_median_days": km_median,
           "hazard_30d_over_365d": haz_ratio},
    "H4": {"failures": x_j, "n": n_j, "wilson95": [w_lo, w_hi], "clopper_pearson95": [cp_lo, cp_hi]},
    "H5": {"V_worst": v_worst, "V_rated_min": v_rated_min, "V_selected": v_selected,
           "stress_ratio": stress_ratio},
    "H6": {"E_battery_kJ": E_bat_kJ, "V_ullage_cm3": V_ull * 1e6, "E_iso_J": E_iso, "E_adi_J": E_adi,
           "p_eol_check_bar": p_eol_check, "p_eol_config_bar_former": FORMER_TANK["tank_pressure_eol_bar"]},
}

if "--json" in sys.argv and __name__ == "__main__":
    print(json.dumps(res, indent=2))
    sys.exit(0)

print(f"Design life {design_life_y} y = {T:.0f} h; dormant ratio {DORMANT}; FIT table {RATES.name}")
print("\nH1 EOSAT-1 mission-success RBD")
for n, r in rows:
    print(f"   {n:38s} R = {r:.4f}")
print(f"   R(3 y) redundant      = {R_red:.4f}")
print(f"   R(3 y) single-string  = {R_ss:.4f}")
print(f"   R(1 y) redundant      = {R_red_1y:.4f}")
print(f"   Monte Carlo R(3 y)    = {R_mc:.4f} +/- {se_mc:.4f} (diff {(R_mc-R_red)/se_mc:+.1f} sigma)")
print("   largest unreliability contributors:", ", ".join(f"{n} {u:.3f}" for n, u in unrel[:5]))
print(f"   one-wing check: wing = {one_wing_share:.2f} of peak; EOL orbit-average gen with one wing "
      f"~{gen_one_wing:.1f} W vs nominal load {load_nominal} W")
print("\nH2 cold-standby OBC pair")
print(f"   single {R_obc_single:.4f}; cold pair {R_obc_cold:.5f}; MC {R_obc_mc:.5f} +/- {se_obc:.5f}")
print(f"   limits: d=0 -> {R_obc_cold_d0:.4f}; d=1 -> {R_obc_cold_d1:.4f} (hot parallel {R_obc_hot:.4f})")
print("\nH3 Weibull (GSFC 2015)")
print(f"   R(1 y after launch) = {R_1y_weib:.3f}; Weibull median {median_weib:.1f} d vs KM median {km_median} d")
print(f"   hazard at 30 d is {haz_ratio:.1f}x the hazard at 365 d (beta < 1, infant mortality)")
print("\nH4 Jacklin 2009-2016")
print(f"   {x_j}/{n_j} = {x_j/n_j:.3f}; Wilson 95 % [{w_lo:.3f}, {w_hi:.3f}]; Clopper-Pearson [{cp_lo:.3f}, {cp_hi:.3f}]")
print("\nH5 ceramic capacitor derating on the EOSAT-1 bus")
print(f"   worst bus {v_worst} V / 0.60 = {v_rated_min:.1f} V minimum rating -> select {v_selected} V "
      f"(stress ratio {stress_ratio:.2f} <= 0.60)")
print("\nH6 stored energies")
print(f"   battery {E_bat_kJ:.0f} kJ; ullage {V_ull*1e6:.1f} cm3 at {p0/1e5:.0f} bar; pneumatic energy "
      f"{E_adi:.0f} J (adiabatic, N2) to {E_iso:.0f} J (isothermal)")
print(f"   ullage check (former tank): depletion pressure {p_eol_check:.2f} bar vs former config {FORMER_TANK['tank_pressure_eol_bar']} bar")
