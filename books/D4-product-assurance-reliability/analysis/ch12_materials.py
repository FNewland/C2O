#!/usr/bin/env python3
"""D4 Chapter 12 -- materials: outgassing screening of the EOSAT-1 payload DML candidates against the
CubeSat Design Specification and ECSS-Q-ST-70-02C limits, condensable inventory, galvanic couples,
and the thermal facts of the cooled focal plane.

Limits (read 2026-12-01):
  CDS-R14.1 2.1.7.1 TML <= 1.0 %; 2.1.7.2 CVCM <= 0.1 %.
  ECSS-Q-ST-70-02C cl. 5.5.3.1: RML < 1.0 %, CVCM < 0.10 %, RML = TML - WVR (cl. 3.2.6).
  ECSS-Q-ST-70-02C cl. 5.1a: dedicated tests if a material sees > 50 C for weeks or > 125 C for hours.
  ECSS-Q-ST-70C Rev.2 Table 5-1: compatible couples for bimetallic contacts (codes 0-3).
Configs: tcs.yaml fpa_envelope (setpoint -20..0 C, default -15 C; uncooled max 12.5 C), alarm band
  for fpa; manual 09 TCS_DECONTAMINATION_START (typically +50 C); tcs_basic.py default 50 C.
Assumption A12-1: material masses in data/ch12_eosat1_dml.yaml.
"""
from __future__ import annotations
import json, sys
from pathlib import Path
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CFG = ROOT / "sim" / "configs" / "eosat1"
tcs = yaml.safe_load((CFG / "subsystems" / "tcs.yaml").read_text(encoding="utf-8"))
dml = yaml.safe_load((HERE / "data" / "ch12_eosat1_dml.yaml").read_text(encoding="utf-8"))["materials"]
R = {}
CDS_TML, CDS_CVCM = 1.0, 0.1
ECSS_RML, ECSS_CVCM = 1.0, 0.10

rows = []
for m in dml:
    rml = round(m["tml"] - m["wvr"], 2)
    cds = (m["tml"] <= CDS_TML) and (m["cvcm"] <= CDS_CVCM)
    ecss = (rml < ECSS_RML) and (m["cvcm"] < ECSS_CVCM)
    cond_mg = m["mass_g"] * m["cvcm"] / 100 * 1000
    rows.append({**m, "rml": rml, "cds_pass": cds, "ecss_pass": ecss, "condensable_mg": round(cond_mg, 2)})
R["rows"] = rows
R["n_materials"] = len(rows)
R["n_pass_both"] = sum(r["cds_pass"] and r["ecss_pass"] for r in rows)
R["fail_cds_only"] = [r["id"] for r in rows if (not r["cds_pass"]) and r["ecss_pass"]]
R["fail_ecss_only"] = [r["id"] for r in rows if r["cds_pass"] and not r["ecss_pass"]]
R["fail_both"] = [r["id"] for r in rows if (not r["cds_pass"]) and (not r["ecss_pass"])]
inv = sorted(rows, key=lambda r: -r["condensable_mg"])
rejected = [r["id"] for r in rows if r["cvcm"] >= ECSS_CVCM]          # CVCM failures are replaced
R["rejected_on_cvcm"] = rejected
tot = sum(r["condensable_mg"] for r in rows if r["id"] not in rejected)
R["condensable_total_mg_retained_set"] = round(tot, 2)
R["condensable_ranking_top3"] = [(r["id"], r["condensable_mg"]) for r in inv[:3]]
R["fr4_share_of_inventory"] = round([r for r in rows if r["id"] == "M01"][0]["condensable_mg"] / tot, 3)
near = sum(r["condensable_mg"] for r in rows if r["near_fpa"])
R["condensable_near_fpa_mg"] = round(near, 2)
# CVCM rounding: a value reported as 0.00 % may be up to 0.005 % -> bound for zero-CVCM entries
R["condensable_bound_for_zero_cvcm_mg"] = round(sum(r["mass_g"] * 0.005 / 100 * 1000 for r in rows if r["cvcm"] == 0.0 and r["mass_g"] > 0), 2)

# Problem 12.6: conformal coating mass doubled to 20 g
m02 = [r for r in rows if r["id"] == "M02"][0]
tot2 = tot + m02["condensable_mg"]
R["p12_6_inventory_mg"] = round(tot2, 1)
R["p12_6_fr4_share"] = round(15.0 / tot2, 3)

# ---- cooled focal plane facts --------------------------------------------------------------
env = tcs["fpa_envelope"]
R["fpa_setpoint_range_C"] = [env["setpoint_min_c"], env["setpoint_max_c"]]
R["fpa_default_C"] = env["setpoint_default_c"]
R["fpa_uncooled_max_C"] = env["uncooled_max_c"]
R["fpa_alarm_band_C"] = tcs["event_thresholds"]["temperature_alarm"]["fpa"]
R["decontam_target_C"] = 50.0
R["fpa_below_collector_K"] = 25.0 - env["setpoint_default_c"]   # ASTM E595 collector at 25 C
R["decontam_above_ecss_long_exposure_limit"] = 50.0 >= 50.0
R["decontam_above_alarm_high_K"] = 50.0 - tcs["event_thresholds"]["temperature_alarm"]["fpa"][1]

# ---- galvanic couples (ECSS-Q-ST-70C Rev.2 Table 5-1, subset for EOSAT-1) -------------------
G = {("Al-Cu alloy", "SS 300"): 2, ("Al-Cu alloy", "Ti alloy"): 2, ("Al-Cu alloy", "Au"): 3,
     ("Al-Cu alloy", "Ni"): 2, ("Al-Cu alloy", "Sn-Pb"): 1, ("Al-Cu alloy", "Cu/brass"): 3,
     ("Al pure / Al-Zn", "SS 300"): 3, ("Al pure / Al-Zn", "Ti alloy"): 3, ("Al pure / Al-Zn", "Au"): 3,
     ("Al pure / Al-Zn", "Ni"): 3, ("Al pure / Al-Zn", "Sn-Pb"): 2, ("Al pure / Al-Zn", "Cu/brass"): 3,
     ("Al-Cu alloy", "Al pure / Al-Zn"): 1, ("SS 300", "Ti alloy"): 0, ("Au", "SS 300"): 0,
     ("Au", "Ti alloy"): 0, ("Au", "Ni"): 2, ("Au", "Sn-Pb"): 3, ("Cu/brass", "Au"): 2,
     ("Ni", "SS 300"): 1, ("Ni", "Ti alloy"): 1, ("Ni", "Sn-Pb"): 2, ("Sn-Pb", "SS 300"): 1,
     ("Sn-Pb", "Ti alloy"): 3, ("Cu/brass", "SS 300"): 1, ("Cu/brass", "Ti alloy"): 0,
     ("Cu/brass", "Ni"): 1, ("Cu/brass", "Sn-Pb"): 2}
R["galvanic_codes"] = {f"{a} | {b}": v for (a, b), v in G.items()}
(HERE / "data" / "ch12_galvanic_subset.json").write_text(json.dumps(R["galvanic_codes"], indent=1))

if __name__ == "__main__":
    if "--json" in sys.argv:
        print(json.dumps(R, indent=1))
    else:
        for k, v in R.items():
            if k == "rows":
                for r in v:
                    print(f"  {r['id']} {r['name'][:44]:44s} TML {r['tml']:.2f} CVCM {r['cvcm']:.2f} WVR {r['wvr']:.2f} RML {r['rml']:.2f}  CDS {'P' if r['cds_pass'] else 'F'} ECSS {'P' if r['ecss_pass'] else 'F'}  cond {r['condensable_mg']} mg")
            elif k != "galvanic_codes":
                print(f"{k}: {v}")
