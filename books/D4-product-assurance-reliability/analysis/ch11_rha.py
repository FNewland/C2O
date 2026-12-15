#!/usr/bin/env python3
"""D4 Chapter 11 -- radiation hardness assurance for EOSAT-1: TID bracket, radiation design margins,
shielding check, single-event latch-up detectability, EDAC scrubbing and SEFI/reboot accounting.

Inputs (configs): orbit.yaml / mission (513 km, 97.39 deg); eps.yaml design life 3.0 y, unit powers;
  simulation.yaml overcurrent thresholds; tcs.yaml panel masses and areas; obdh.yaml watchdog;
  fdir.yaml obdh.reboot_count > 4 -> spacecraft_emergency; obdh_basic.py seu_prob = 0.00015 dt.
Published values (read 2026-12-01):
  ALENA2022 Table 3: LEO polar 500 km x 89 deg, 5 mm Al, 1 year: 333 rad(Si) (208 trapped + 120 SPE + 5 GCR).
  ALENA2022 Table 1: LEO ISS, 1 mm Al, 1 year: 6735 rad(Si) (SPENVIS).
  STEINER2025: 800 km x 98 deg, 2.54 mm Al solid sphere, 95 % confidence, solar max: 5.57 krad(Si)/y.
  GR712RC product page: TID up to 300 krad(Si), SEL immune. INA901-SP: RHA 50 krad(Si) LDR.
  D3 EXTENSION X-4: COTS TID qualification level 20 krad(Si). Series baseline: 2.5 mm Al minimum,
  sensitivity at 1, 2.5 and 4 mm.
  ECSS-Q-ST-60-15C Rev.1 cl. 5.1r: TID MRDM 1.2; cl. 5.1y: RVT on each flight lot if TID RDM < 2;
  cl. 5.3cc: RDM 10 on proton error rates simulated from heavy-ion data.
Tool used: SpaceCDF spacecdf_common.physics.radiation.estimate_radiation (Phase A screening model).
Assumptions: A11-1 a COTS part behind a DC/DC converter: 3.3 V rail, converter efficiency 0.85,
  latch-up adds 0.3 A on the rail; A11-2 SEC-DED over 32-bit words (as D3 H5) for the scrub bound;
  A11-3 SEFI rates swept 1/30 d, 1/100 d, 1/365 d (no measured value exists for EOSAT-1).
"""
from __future__ import annotations
import json, math, sys
from pathlib import Path
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.dont_write_bytecode = True  # no __pycache__ outside the volume (review 2026-12-03)
sys.path.insert(0, str(ROOT / "design" / "packages" / "spacecdf-common" / "src"))
from spacecdf_common.physics.radiation import estimate_radiation  # noqa: E402

CFG = ROOT / "sim" / "configs" / "eosat1"
eps = yaml.safe_load((CFG / "subsystems" / "eps.yaml").read_text(encoding="utf-8"))
tcs = yaml.safe_load((CFG / "subsystems" / "tcs.yaml").read_text(encoding="utf-8"))
obdh = yaml.safe_load((CFG / "subsystems" / "obdh.yaml").read_text(encoding="utf-8"))
fdir = yaml.safe_load((CFG / "subsystems" / "fdir.yaml").read_text(encoding="utf-8"))
sim = yaml.safe_load((CFG / "simulation.yaml").read_text(encoding="utf-8"))["eps"]
orbit = yaml.safe_load((CFG / "orbit.yaml").read_text(encoding="utf-8"))
R = {}
life = float(eps["array_losses"]["design_life_years"])
ALT, INC = 513.0, 97.39
R["orbit_text_in_orbit_yaml"] = [k for k in ("513", "97.39") if k in (CFG / "orbit.yaml").read_text()]

# ---- TID bracket ---------------------------------------------------------------------------
for t in (1.0, 2.5, 4.0, 5.0):
    r = estimate_radiation(ALT, INC, life, t)
    R[f"spacecdf_{t}mm_krad_per_y"] = round(r.tid_krad_per_year, 2)
    R[f"spacecdf_{t}mm_mission_krad"] = round(r.tid_mission_krad, 1)
R["alena_polar_500km_5mm_rad_per_y"] = 333
R["alena_polar_5mm_mission_krad"] = round(333 * life / 1000, 2)
R["steiner_800km_polar_2p54mm_krad_per_y"] = 5.57
U = 5.57 * life
R["upper_bound_mission_krad_2p5mm"] = round(U, 2)
R["spacecdf_over_alena_at_5mm"] = round(R["spacecdf_5.0mm_krad_per_y"] / 0.333, 2)
# radiation design margins at the upper bound and at the SpaceCDF estimate
parts = {"GR712RC": 300.0, "INA901-SP": 50.0, "COTS at D3 X-4 level": 20.0}
for name, tids in parts.items():
    R[f"RDM_{name}_upper"] = round(tids / U, 3)
    R[f"RDM_{name}_spacecdf"] = round(tids / R["spacecdf_2.5mm_mission_krad"], 2)
R["TIDS_needed_RDM2_upper_krad"] = round(2 * U, 1)
R["TIDS_needed_MRDM1p2_upper_krad"] = round(1.2 * U, 1)
R["max_mission_dose_for_X4_RDM2_krad"] = 20.0 / 2
R["max_dose_rate_for_X4_RDM2_krad_per_y"] = round(20.0 / 2 / life, 2)

# ---- margins restated on D3's computed dose (15 Dec 2026) ----------------------------------
# D3 (books/D3-space-environment/analysis) has since computed the dose: solid sphere at 2.5 mm, the sector
# dose at the OBC, and the solid-sphere bound at the minimum 1.88 mm found by its sector analysis (D3-DR-02).
# Read from D3's result files; fall back to the values printed in D3 Table 6.5 if the files are absent.
_d3 = Path(__file__).resolve().parents[2] / "D3-space-environment" / "analysis"
try:
    _dd = json.loads((_d3 / "ch06_dose_depth.out.json").read_text())
    _ds = json.loads((_d3 / "ch06_sector.out.json").read_text())
    d3 = {"solid_sphere_2p5mm": _dd["head_2.5mm_3yr_95"]["total"] / 1000,
          "sector_obc": _ds["3yr_0.95"]["sector_dose_rad"] / 1000,
          "solid_sphere_min_1p88mm": _ds["3yr_0.95"]["sphere_at_min_rad"] / 1000}
    R["d3_source"] = "D3 analysis result files"
except (OSError, KeyError, ValueError):
    d3 = {"solid_sphere_2p5mm": 6.82, "sector_obc": 2.91, "solid_sphere_min_1p88mm": 10.6}
    R["d3_source"] = "D3 Table 6.5 (printed values)"
for k, v in d3.items():
    R[f"d3_{k}_krad"] = round(v, 2)
    for name, tids in parts.items():
        R[f"RDM_{name}_d3_{k}"] = round(tids / v, 2)
R["d3_condition_dose_le_10krad_at_2p5mm"] = d3["solid_sphere_2p5mm"] <= 10.0
R["d3_condition_dose_le_10krad_at_min"] = d3["solid_sphere_min_1p88mm"] <= 10.0

# ---- shielding check from the thermal-model panel masses ---------------------------------
nodes = {n["name"]: n for n in tcs["network"]["nodes"]}
surf = {s["node"]: s["area_m2"] for s in tcs["network"]["surfaces"] if "wing" not in s}
rho_al = 2.70  # g/cm3
for face in ("panel_px", "panel_py", "panel_pz", "panel_mz"):
    m = nodes[face]["mass_kg"]; a = surf[face]
    areal = m * 1000 / (a * 1e4)            # g/cm2
    R[f"{face}_areal_g_cm2"] = round(areal, 3)
    R[f"{face}_al_equiv_mm"] = round(areal / rho_al * 10, 2)
R["baseline_2p5mm_areal_g_cm2"] = round(0.25 * rho_al, 3)

# ---- single-event latch-up detectability on the payload line -----------------------------
v_bus = eps["battery"]["voltage_nom"]
v_rail, eta, di_rail = 3.3, 0.85, 0.3
di_bus = v_rail * di_rail / (eta * v_bus)
i_nom = eps["payload_power_w"] / v_bus
trip = sim["overcurrent"]["thresholds_a"]["payload"]
R["sel_delta_bus_A"] = round(di_bus, 3)
R["payload_I_nom_A"] = round(i_nom, 3)
R["payload_trip_A"] = trip
R["payload_trip_headroom_A"] = round(trip - i_nom, 3)
R["sel_fraction_of_headroom"] = round(di_bus / (trip - i_nom), 3)
R["sel_rail_power_W"] = round(v_rail * di_rail, 2)
# local limiter on the rail: trip at 1.5 x max normal rail current; example 0.2 A normal
i_rail_max = 0.20
R["local_limiter_trip_A"] = round(1.5 * i_rail_max, 2)

# ---- EDAC scrubbing (simulator rate, D3 H5) ----------------------------------------------
dt_rate = 0.00015                     # per second, obdh_basic.py
upsets_day = dt_rate * 86400
bits = 256 * 2 ** 20 * 8
lam_b = upsets_day / bits             # per bit per day
W = bits / 32                         # data words, A11-2
n = 39                                # 32 data + 7 check bits, SEC-DED
R["sim_upsets_per_day"] = round(upsets_day, 2)
R["sim_per_bit_per_day"] = lam_b
def uncorrectable_per_year(lb, ts_days):
    p2 = (n * lb * ts_days) ** 2 / 2.0          # P(>=2 upsets in one word per interval), small-x
    return W * p2 * 365.25 / ts_days
for ts in (1 / 24, 1.0, 30.0):
    R[f"uncorr_per_year_scrub_{ts:.4g}d"] = float(f"{uncorrectable_per_year(lam_b, ts):.2g}")
# D3 H5 used data bits only (32 per word); reproduce with n = 32 as the check
n_save = n; n = 32
R["check_D3_daily_scrub_per_year"] = float(f"{uncorrectable_per_year(lam_b, 1.0):.2g}")
n = n_save
# sensitivity to the true per-bit rate (decades around the simulator value)
for f in (0.01, 0.1, 10.0, 100.0):
    R[f"uncorr_daily_scrub_rate_x{f:g}"] = float(f"{uncorrectable_per_year(lam_b * f, 1.0):.2g}")
# scrub period that keeps uncorrectable words below 1e-3 per year at 100 x the simulator rate
target = 1e-3
ts_req = target / (W * (n * lam_b * 100) ** 2 / 2.0 * 365.25)
R["scrub_period_for_1e-3_at_100x_minutes"] = float(f"{ts_req * 1440:.3g}")
# and at the simulator rate itself
ts_sim = target / (W * (n * lam_b) ** 2 / 2.0 * 365.25)
R["scrub_period_for_1e-3_at_sim_rate_days"] = float(f"{ts_sim:.3g}")

# ---- SEFI recovery and the lifetime reboot counter ---------------------------------------
wd = obdh["watchdog_period_ticks"]
rule = [r for r in fdir["rules"] if r["parameter"] == "obdh.reboot_count"][0] if isinstance(fdir, dict) and "rules" in fdir else None
if rule is None:
    for key, val in fdir.items():
        if isinstance(val, list):
            for r in val:
                if isinstance(r, dict) and r.get("parameter") == "obdh.reboot_count":
                    rule = r
R["watchdog_s"] = wd
R["reboot_rule_threshold"] = rule["threshold"]; R["reboot_rule_action"] = rule["action"]
k = int(rule["threshold"]) + 1   # emergency at the 5th reboot
days = life * 365.25
for mean_days in (30.0, 100.0, 365.0):
    lam = days / mean_days
    p = 1.0 - sum(math.exp(-lam) * lam ** j / math.factorial(j) for j in range(k))
    R[f"P_emergency_within_life_sefi_every_{mean_days:.0f}d"] = round(p, 3)
    R[f"days_to_5th_reboot_mean_sefi_every_{mean_days:.0f}d"] = round(k * mean_days, 0)
R["outage_per_sefi_s_min"] = wd + 10       # watchdog expiry + bootloader 10 s auto-boot delay


R["p11_2_scrub_at_10x_days"] = float(f"{ts_sim / 100:.3g}")
R["p11_2_scrub_at_10x_minutes"] = round(ts_sim / 100 * 1440, 1)
R["dose_below_tolerance_X4_upper_pct"] = round((1 - U / 20.0) * 100, 1)
R["expected_reboots_life_100d"] = round(days / 100.0, 1)
# ---- problem values ----------------------------------------------------------------------
for t in (1.0, 2.5, 4.0):
    D = R[f"spacecdf_{t}mm_mission_krad"]
    for name, tids in parts.items():
        R[f"p11_1_RDM_{name}_{t}mm"] = round(tids / D, 2)
# spot shield: 5 cm cube box, extra 1.5 mm Al on all six faces
R["p11_4_spot_shield_mass_g"] = round(6 * 5.0 * 5.0 * 0.15 * rho_al, 1)
R["p11_4_dose_ratio_4mm_over_2p5mm_spacecdf"] = round(R["spacecdf_4.0mm_mission_krad"] / R["spacecdf_2.5mm_mission_krad"], 2)
# a SEL protection that cycles power within 10 ms: energy dumped into the latched structure
R["p11_3_energy_in_10ms_mJ"] = round(v_rail * di_rail * 0.010 * 1e3, 1)

if __name__ == "__main__":
    print(json.dumps(R, indent=1) if "--json" in sys.argv else "\n".join(f"{k}: {v}" for k, v in R.items()))
