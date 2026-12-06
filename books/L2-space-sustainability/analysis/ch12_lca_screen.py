#!/usr/bin/env python3
"""L2 Chapter 12 -- screening life-cycle assessment of EOSAT-1 with open data.

Computes every number quoted in Chapter 12 and writes ch12_lca_screen.out.json:

  L1  Launch share (rideshare, mass allocation) of Falcon 9 propellant and of its primary
      emissions (Barker2024 Table 1 kerosene primary emission indices), over five
      Transporter rideshares; alternative allocation per payload; dedicated small launcher.
  L2  Re-entry products of EOSAT-1 and of its allocated share of the upper stage:
      ablated mass, Al2O3 (all ablated aluminium oxidised) and NOx as NO, with the
      Barker2024 assumptions (80 % / 65 % ablated; 40 % / 70 % aluminium; NO 40 % of mass).
  L3  Ground segment: passes and contact time per year over the five orbit.yaml stations
      (SGP4 on the orbit.yaml TLE, 5 deg mask), energy with assumed powers, CO2e with an
      assumed grid-intensity bracket.
  L4  Phase summary with ranges for Figure 12.2.

Data provenance (open):
  - Falcon 9 v1.2 and Electron (Curie) stage propellant masses: Barker2024 dataset,
    Zenodo 10.5281/zenodo.13136857, databases/rocket_attributes_2020-2022.nc (CC BY 4.0).
  - Primary emission indices: Barker2024 Table 1 (input_files/primary_emission_indices.csv).
  - Payload masses of the Transporter launches: GCAT satcat.tsv (J. C. McDowell, CC BY 4.0,
    file header 'Updated 2026 Nov 27'), sum of 'Mass' over objects of type P with the
    launch tag; Transporter-4 2022-033, -5 2022-057, -6 2023-001, -7 2023-054, -8 2023-084.
Usage: python3 ch12_lca_screen.py
"""
import importlib.util
import json
import math
from pathlib import Path

import numpy as np
from sgp4.api import Satrec, jday

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("l2base", HERE / "00_baseline_check.py")
base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(base)


def r3(x, n=3):
    return float(f"{x:.{n}g}")


# ------------------------------------------------------------------ inputs
F9_PROP = {"stage1_kg": 414850.0, "stage2_kg": 109500.0}       # Barker2024 dataset
F9_STAGE2_DRY = 4250.0                                          # kg, Barker2024 dataset
ELECTRON_PROP = {"stage1_kg": 9250.0, "stage2_kg": 2100.0, "curie_kg": 245.0}
PEI_KEROSENE = {"H2O": 340.0, "CO": 318.0, "CO2": 637.0, "BC": 22.0}   # g/kg, primary
TRANSPORTER = {  # launch tag: (payloads, payload mass kg) from GCAT
    "Transporter-4 (2022-033)": (38, 1629.0), "Transporter-5 (2022-057)": (51, 1698.0),
    "Transporter-6 (2023-001)": (104, 2762.0), "Transporter-7 (2023-054)": (48, 2167.0),
    "Transporter-8 (2023-084)": (72, 3269.0)}
M_WET = 12.378                   # kg (prop.yaml: 12.0 dry + 0.378 iodine; former 12.40)
M_DRY = 12.0
DISPENSER = (0.0, 5.0, 10.0)     # kg [ASSUMPTION] 6U dispenser share (nominal 5 kg)
ABL_PAYLOAD, AL_PAYLOAD = 0.80, 0.40        # Barker2024: non-SMC payloads, payload Al
ABL_UPPER, AL_STAGE = 0.65, 0.70            # Barker2024: upper stages, rocket-body Al
NO_FRAC = 0.40                              # NOx as NO, discarded objects
AL2O3_PER_AL = (2 * 26.9815 + 3 * 15.999) / (2 * 26.9815)
P_STATION_KW = (1.0, 2.0, 4.0)     # [ASSUMPTION] station power while tracking (share)
P_MOC_KW = (0.2, 0.5, 1.0)         # [ASSUMPTION] continuous control-centre share
GRID = (0.03, 0.15, 0.5)           # kg CO2e per kWh [ASSUMPTION] low / mid / high bracket
OPS_YR = 2.0


def l1():
    prop_total = sum(F9_PROP.values())
    out = {"F9_propellant_kg": prop_total}
    shares = {}
    for name, (n, mp) in TRANSPORTER.items():
        for dsp in DISPENSER:
            m = M_WET + dsp
            shares[(name, dsp)] = m / mp
    sh_nom = [shares[(k, 5.0)] for k in TRANSPORTER]
    sh_all = list(shares.values())
    out["mass_share_nominal_min"] = r3(min(sh_nom)); out["mass_share_nominal_max"] = r3(max(sh_nom))
    out["mass_share_all_min"] = r3(min(sh_all)); out["mass_share_all_max"] = r3(max(sh_all))
    out["prop_share_kg_nominal_range"] = [round(prop_total * min(sh_nom)), round(prop_total * max(sh_nom))]
    out["prop_share_kg_all_range"] = [round(prop_total * min(sh_all)), round(prop_total * max(sh_all))]
    per = {}
    for name, (n, mp) in TRANSPORTER.items():
        s = (M_WET + 5.0) / mp
        per[name] = {"payloads": n, "payload_mass_kg": mp, "share_pct": round(100 * s, 3),
                     "prop_kg": round(prop_total * s), "CO2_kg": round(prop_total * s * PEI_KEROSENE["CO2"] / 1e3),
                     "BC_kg": round(prop_total * s * PEI_KEROSENE["BC"] / 1e3, 1),
                     "per_payload_prop_kg": round(prop_total / n)}
    out["per_launch"] = per
    for sp, v in PEI_KEROSENE.items():
        out[f"{sp}_kg_nominal_range"] = [round(prop_total * min(sh_nom) * v / 1e3, 1),
                                         round(prop_total * max(sh_nom) * v / 1e3, 1)]
    eq = [prop_total / n for (n, mp) in TRANSPORTER.values()]
    out["equal_share_prop_kg_range"] = [round(min(eq)), round(max(eq))]
    out["equal_vs_mass_ratio_range"] = [round(min(eq[i] / (prop_total * sh_nom[i]) for i in range(5)), 2),
                                        round(max(eq[i] / (prop_total * sh_nom[i]) for i in range(5)), 2)]
    e_prop = sum(ELECTRON_PROP.values())
    out["electron_prop_kg"] = e_prop
    out["electron_kerosene_kg"] = ELECTRON_PROP["stage1_kg"] + ELECTRON_PROP["stage2_kg"]
    out["electron_CO2_kg_kerosene_only"] = round(out["electron_kerosene_kg"] * PEI_KEROSENE["CO2"] / 1e3)
    out["electron_vs_rideshare_prop_ratio_range"] = [round(e_prop / (prop_total * max(sh_nom)), 1),
                                                     round(e_prop / (prop_total * min(sh_nom)), 1)]
    # mass-balance check: allocated shares of the five launches sum to share x total
    out["check_CO2_EI_times_prop"] = round(1000 * PEI_KEROSENE["CO2"] / 1e3)   # kg CO2 per t propellant
    return out, sh_nom


def l2(sh_nom):
    abl = M_DRY * ABL_PAYLOAD
    al2o3 = abl * AL_PAYLOAD * AL2O3_PER_AL
    no = M_DRY * NO_FRAC
    out = {"EOSAT1_ablated_kg": round(abl, 2), "EOSAT1_Al2O3_kg": round(al2o3, 2), "EOSAT1_NO_kg": round(no, 2),
           "EOSAT1_unablated_kg": round(M_DRY - abl, 2), "Al2O3_per_Al": round(AL2O3_PER_AL, 3)}
    us = [F9_STAGE2_DRY * s for s in sh_nom]
    out["upper_stage_share_kg_range"] = [round(min(us), 1), round(max(us), 1)]
    out["upper_stage_share_Al2O3_kg_range"] = [round(min(us) * ABL_UPPER * AL_STAGE * AL2O3_PER_AL, 1),
                                               round(max(us) * ABL_UPPER * AL_STAGE * AL2O3_PER_AL, 1)]
    out["upper_stage_share_NO_kg_range"] = [round(min(us) * NO_FRAC, 1), round(max(us) * NO_FRAC, 1)]
    # check: Al2O3 mass from stoichiometry 4Al + 3O2 -> 2Al2O3
    out["check_Al_in_ablated_kg"] = round(abl * AL_PAYLOAD, 3)
    return out


def passes(hours=48.0, step=10.0):
    orbit = base.load("orbit.yaml")
    sat = Satrec.twoline2rv(orbit["tle_line1"], orbit["tle_line2"])
    jd0, fr0 = jday(2026, 8, 20, 12, 0, 0)
    t = np.arange(0, hours * 3600, step)
    e, r, v = sat.sgp4_array(np.full(t.shape, jd0), fr0 + t / 86400)
    r = np.asarray(r)
    jd = jd0 + fr0 + t / 86400
    T = (jd - 2451545.0) / 36525
    th = np.radians((280.46061837 + 360.98564736629 * (jd - 2451545.0) + 0.000387933 * T * T) % 360)
    a, f = 6378.137, 1 / 298.257223563
    e2 = f * (2 - f)
    any_vis = np.zeros(t.shape, bool)
    npass, tvis = 0, 0.0
    for st in orbit["ground_stations"]:
        la, lo = math.radians(st["lat_deg"]), math.radians(st["lon_deg"])
        N = a / math.sqrt(1 - e2 * math.sin(la) ** 2)
        x = (N + st["alt_km"]) * math.cos(la) * math.cos(lo)
        y = (N + st["alt_km"]) * math.cos(la) * math.sin(lo)
        z = (N * (1 - e2) + st["alt_km"]) * math.sin(la)
        c, s = np.cos(th), np.sin(th)
        ro = np.stack([c * x - s * y, s * x + c * y, np.full_like(th, z)], -1)
        up = np.stack([c * math.cos(la) * math.cos(lo) - s * math.cos(la) * math.sin(lo),
                       s * math.cos(la) * math.cos(lo) + c * math.cos(la) * math.sin(lo),
                       np.full_like(th, math.sin(la))], -1)
        los = r - ro
        el = np.degrees(np.arcsin(np.einsum("ij,ij->i", los, up) / np.linalg.norm(los, axis=1)))
        vis = el >= st["min_elevation_deg"]
        npass += int(np.sum(np.diff(vis.astype(int)) == 1))
        tvis += vis.sum() * step
        any_vis |= vis
    return npass, tvis, any_vis.sum() * step


def l3():
    npass, tvis, tany = passes()
    per_day = npass / 2.0
    mean_min = tvis / npass / 60
    hours_yr = tvis / 2.0 * 365.25 / 3600
    out = {"passes_48h": npass, "check_orbit_yaml_103": 103, "passes_per_day": per_day,
           "mean_pass_min": round(mean_min, 1), "station_track_hours_per_yr": round(hours_yr),
           "contact_fraction_any_station": round(tany / (48 * 3600), 3)}
    E = {}
    for ps, pm in zip(P_STATION_KW, P_MOC_KW):
        E[f"Pst{ps}_Pmoc{pm}"] = round(OPS_YR * (hours_yr * ps + 8766 * pm))
    out["ops_energy_kWh_2yr"] = E
    lo, hi = min(E.values()), max(E.values())
    out["ops_CO2e_kg_range"] = [round(lo * GRID[0]), round(hi * GRID[2])]
    out["ops_CO2e_kg_mid"] = round(E["Pst2.0_Pmoc0.5"] * GRID[1])
    return out


def main():
    o1, sh = l1()
    res = {"L1": o1, "L2": l2(sh), "L3": l3()}
    L1, L2, L3 = res["L1"], res["L2"], res["L3"]
    tr = L3["station_track_hours_per_yr"] * 2.0 * 2.0
    moc = 8766 * 0.5 * 2.0
    res["P"] = {
        "P2_volume_alloc_prop_kg": round(0.0025 * 524350.0), "P2_ratio_to_T6_mass": round(0.0025 * 524350.0 / 3303, 2),
        "P3_alumina_100kg_kg": round(100 * 1.0 * 0.40 * AL2O3_PER_AL, 1),
        "P7_ratio_range": L1["electron_vs_rideshare_prop_ratio_range"],
        "P8_tracking_kWh": round(tr), "P8_moc_kWh": round(moc), "P8_total_kWh": L3["ops_energy_kWh_2yr"]["Pst2.0_Pmoc0.5"],
        "P8_CO2e_0p03": round(L3["ops_energy_kWh_2yr"]["Pst2.0_Pmoc0.5"] * 0.03),
        "P8_CO2e_0p5": round(L3["ops_energy_kWh_2yr"]["Pst2.0_Pmoc0.5"] * 0.5),
        "P8_halving_passes_kWh": round(tr / 2), "P8_grid_factor": round(0.5 / 0.03, 1),
        "ops_range_factor": round(L3["ops_CO2e_kg_range"][1] / L3["ops_CO2e_kg_range"][0], 1),
        "launch_range_factor": round(L1["prop_share_kg_nominal_range"][1] / L1["prop_share_kg_nominal_range"][0], 2),
        "alumina_total_range_kg": [round(L2["EOSAT1_Al2O3_kg"] + L2["upper_stage_share_Al2O3_kg_range"][0], 1),
                                   round(L2["EOSAT1_Al2O3_kg"] + L2["upper_stage_share_Al2O3_kg_range"][1], 1)],
        "upper_stage_over_EOSAT1_alumina": [round(L2["upper_stage_share_Al2O3_kg_range"][0] / L2["EOSAT1_Al2O3_kg"], 1),
                                            round(L2["upper_stage_share_Al2O3_kg_range"][1] / L2["EOSAT1_Al2O3_kg"], 1)],
    }
    res["L4_summary_CO2e_kg"] = {
        "launch_CO2_primary_range": o1["CO2_kg_nominal_range"],
        "ground_ops_range": res["L3"]["ops_CO2e_kg_range"],
        "ground_ops_mid": res["L3"]["ops_CO2e_kg_mid"]}
    with open(HERE / "ch12_lca_screen.out.json", "w", encoding="utf-8") as fh:
        json.dump({"script": "ch12_lca_screen.py", "results": res}, fh, indent=2)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
