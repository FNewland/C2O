#!/usr/bin/env python3
"""Chapter 12 (Technology, Manufacturing and Integration Readiness): every number it computes.

  12A  X-05 TRL table against three published thresholds at PDR and CDR:
         NPR 7120.5F (technology plan: TRL 6 by PDR), ECSS-E-HB-11A Table 7-1 (TRL 6 is the
         normal threshold to start Phase C), GAO-20-48G (at least TRL 6, preferably 7; below
         TRL 7 at PDR lacks a solid technical basis). Gaps -> design-review findings D2-DR-13 and D2-DR-14.
       Schedule cost of the options for the imager, from the Chapter 11 network (ch11_cpm.py).
  12B  TRA of the 1U green-monopropellant module: required total impulse from prop.yaml and
       comparison with the integrated monopropellant systems listed in NASA SST-SOA 2026
       Table 4-3 (values typed from the open report, see SOURCES), heritage category per
       ECSS-E-HB-11A Table 7-3.

Usage: python3 ch12_readiness.py [--json ch12_results.json]
"""
import argparse
import sys as _sys
from pathlib import Path as _P
_sys.path.insert(0, str(_P(__file__).resolve().parent))
from _former_prop import overlay as _former_overlay  # noqa: E402
import datetime as dt
import json
import pathlib
import sys

import yaml

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from ch11_cpm import cpm, eosat_network, week_to_date  # noqa: E402

ROOT = HERE.parents[2]
live = yaml.safe_load(open(ROOT / "sim/configs/eosat1/subsystems/prop.yaml", encoding="utf-8"))
# 12B first repeats the TRA as made at PDR on the former LMP-103S module (_former_prop.py), then
# assesses the iodine thruster that ECR-006 brought in (prop.yaml live).
prop = _former_overlay(live)
G0 = 9.80665
out = {"date": dt.date.today().isoformat()}


def sec(t):
    print("\n" + "=" * 72 + "\n" + t + "\n" + "=" * 72)


# ---------------------------------------------------------------- 12A TRL table
sec("12A  X-05 TRL table against thresholds")
trl = {"Imager (custom pushbroom, cooled FPA)": (4, 5, 6),
       "Propulsion module (1U green monoprop)": (6, 6, 7),
       "AOCS suite": (7, 8, 8),
       "EPS (wings, SADA, battery)": (8, 8, 9),
       "OBC, S-band, UHF beacon": (8, 9, 9)}
thr = {"NPR 7120.5F (TRL 6 by PDR)": ("PDR", 6),
       "ECSS-E-HB-11A (TRL 6 to enter Phase C)": ("PDR", 6),
       "GAO-20-48G (TRL 7 by PDR preferred)": ("PDR", 7)}
idx = {"SRR": 0, "PDR": 1, "CDR": 2}
gaps = {}
for t, (rv, lvl) in thr.items():
    g = [(u, v[idx[rv]]) for u, v in trl.items() if v[idx[rv]] < lvl]
    gaps[t] = g
    print(f"  {t}: units below at {rv}: " + ("; ".join(f"{u.split(' (')[0]} TRL {x}" for u, x in g) or "none"))
sys_min = {r: min(v[i] for v in trl.values()) for r, i in idx.items()}
print(f"  system minimum TRL: SRR {sys_min['SRR']}, PDR {sys_min['PDR']}, CDR {sys_min['CDR']}")
out["12A"] = dict(trl={u: dict(SRR=v[0], PDR=v[1], CDR=v[2]) for u, v in trl.items()},
                  gaps={t: [dict(unit=u, trl=x) for u, x in g] for t, g in gaps.items()}, sys_min=sys_min)

# ---------------------------------------------------------------- 12A schedule options (imager)
sec("12A  Imager options on the Chapter 11 network")
base, end0 = cpm(eosat_network())
held, end1 = cpm(eosat_network(imager_em_before_pdr=True))
for m in ("PDR", "CDR", "QR", "AR"):
    print(f"  {m}: baseline week {base[m]['EF']:.0f} ({week_to_date(base[m]['EF'])}),"
          f" PDR held for EM test week {held[m]['EF']:.0f} ({week_to_date(held[m]['EF'])}), slip {held[m]['EF']-base[m]['EF']:.0f} wk")
slip_ar = held["AR"]["EF"] - base["AR"]["EF"]
margin = 130.0 - base["AR"]["EF"]          # Chapter 11: required delivery week 130
print(f"  AR slip {slip_ar:.0f} weeks against schedule margin {margin:.0f} weeks -> delivery late by {slip_ar-margin:.0f} weeks")
# option C: delta-PDR for the imager at the end of the EM test (no slip on the bus path)
dpdr = base["D"]["EF"]
print(f"  option: bus PDR week {base['PDR']['EF']:.0f}, imager delta-PDR week {dpdr:.0f} ({week_to_date(dpdr)});"
      f" imager float to CDR {base['G']['TF']:.0f} weeks (zero: G is critical)")
out["12A_sched"] = dict(base={m: base[m]["EF"] for m in ("PDR", "CDR", "QR", "AR")},
                        held={m: held[m]["EF"] for m in ("PDR", "CDR", "QR", "AR")}, slip_ar=slip_ar,
                        margin=margin, late=slip_ar - margin, delta_pdr_wk=dpdr,
                        delta_pdr_date=str(week_to_date(dpdr)))

# ---------------------------------------------------------------- 12B propulsion TRA
sec("12B  TRA of the propulsion module (former module, as at PDR)")
mp = prop["propellant_mass_kg"]
isp_m = (prop["isp_bol_s"] + prop["isp_eol_s"]) / 2
I_tot = mp * isp_m * G0
dry = 1.15
wet = dry + mp
print(f"  required total impulse {mp} kg x {isp_m:.0f} s x g0 = {I_tot:.0f} N s = {I_tot/1000:.2f} kN s;"
      f" module wet {wet:.2f} kg in 1U")
# NASA SST-SOA 2026 Table 4-3, integrated monopropellant systems in about 1U (as listed; '>' = lower bound)
soa = [("NanoAvionics EPSS C1K", "IADN blend", 0.4, ">", 1.2, "1.3U", "F"),
       ("Busek BGT-X5 System", "ASCENT", 0.57, "=", 1.5, "1U", "D"),
       ("Moog monoprop module", "green or hydrazine", 0.5, "=", 1.0, "1U", "D"),
       ("Aerojet Rocketdyne MPS-130 (1U)", "ASCENT", 1.1, "=", 1.7, "1U", "D")]
for n, p_, it, q, w, env, pmi in soa:
    print(f"  {n:<32} {p_:<18} I {q}{it:4.2f} kN s  wet {w:.1f} kg  {env:<5} PMI {pmi}"
          f"  ratio EOSAT/listed {I_tot/1000/it:.2f}")
flight = [s for s in soa if s[6] == "F"]
print(f"  flight-demonstrated (PMI F) in the 1U class: {len(flight)}; EOSAT-1 needs {I_tot/1000/flight[0][2]:.2f}x its listed lower bound")
# implied specific total impulse
print(f"  impulse per wet kg: EOSAT-1 {I_tot/wet:.0f} N s/kg; EPSS C1K >{400/1.2:.0f}; BGT-X5 {570/1.5:.0f}; MPS-130 1U {1100/1.7:.0f}")
out["12B"] = dict(I_tot=I_tot, isp_mean=isp_m, wet=wet, soa=[dict(name=s[0], prop=s[1], I_kNs=s[2], bound=s[3],
                  wet=s[4], env=s[5], pmi=s[6]) for s in soa],
                  ratio_to_flight=I_tot / 1000 / flight[0][2],
                  ns_per_kg=dict(eosat=I_tot / wet, c1k=400 / 1.2, bgt=570 / 1.5, mps=1100 / 1.7))

# ---------------------------------------------------------------- 12C iodine thruster TRA
sec("12C  TRA of the iodine thruster after ECR-006")
ext = yaml.safe_load(open(HERE / "d2_extensions.yaml", encoding="utf-8"))
b3 = json.load(open(HERE / "baseline_results.json", encoding="utf-8"))["H3"]
io = ext["iodine"]
wet_i = ext["prop_unit_wet_mass_kg"]
I_use, starts, hours = b3["impulse_ns"], b3["starts"], b3["firing_h"]
I_rated = io["rated_impulse_ns"]
# evidence: ground qualification 120 h over 109 on-off cycles (RAFALSKYI-2021)
ev = {"ground qualification (Rafalskyi et al. 2021)": (io["qualified_h"], io["qualified_cycles"])}
print(f"  impulse used {I_use:.0f} N s of {I_rated} N s rated ({100*I_use/I_rated:.1f} %);"
      f" per wet kg used {I_use/wet_i:.0f} N s/kg, rated {I_rated/wet_i:.0f} N s/kg")
for k, (h, c) in ev.items():
    print(f"  {k}: {h} h, {c} cycles -> EOSAT-1 needs {hours/h:.1f} x the hours and {starts/c:.1f} x the cycles")
print(f"  life test 1.5 x {starts:.0f} = {1.5*starts:.0f} cycles; rated firing life {io['rated_firing_h']} h, used {100*hours/io['rated_firing_h']:.1f} %")
out["12C"] = dict(I_use=I_use, I_rated=I_rated, wet=wet_i, ns_per_kg_used=I_use / wet_i, ns_per_kg_rated=I_rated / wet_i,
                  starts=starts, hours=hours, life_test=1.5 * starts,
                  evidence={k: dict(h=h, cycles=c, x_h=hours / h, x_cycles=starts / c) for k, (h, c) in ev.items()})

# ---------------------------------------------------------------- problem answers
sec("Problem answers")
pa = {}
pa["I_bol"] = mp * prop["isp_bol_s"] * G0
pa["I_bol_ratio"] = pa["I_bol"] / I_tot
pa["P7_I"] = 0.5 * 215 * G0
n8 = eosat_network(imager_em_before_pdr=True)
n8["C"] = (20, n8["C"][1])
r8, _ = cpm(n8)
pa["P8_slip"] = r8["AR"]["EF"] - base["AR"]["EF"]
pa["P8_late"] = pa["P8_slip"] - margin
pa["P8_pdr_week"] = r8["PDR"]["EF"]
pa["P8_pdr_date"] = str(week_to_date(r8["PDR"]["EF"]))
for k, v in pa.items():
    print(f"  {k}: {v}")
out["problems"] = pa

ap = argparse.ArgumentParser()
ap.add_argument("--json")
a = ap.parse_args()
if a.json:
    json.dump(out, open(HERE / a.json, "w", encoding="utf-8"), indent=1, default=float)
print("\ndone")
