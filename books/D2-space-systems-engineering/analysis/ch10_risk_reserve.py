#!/usr/bin/env python3
"""Chapter 10 (Risk Management through the Lifecycle): every number the chapter computes.

  10A  X-09 register scores and bands (D1 Sec. 15.2 scales); waterfall plans for R-01 and R-04
       (EXTENSIONS_ch10 E10-2); the ECSS-M-ST-80C example index for the same cells.
  10B  Expected monetary value (EMV) of the cost-bearing risks against the cost reserve
       P80 - P50 from H4 (00_baseline_check.py, rerun); mitigation economics for R-04.
  10C  RIDM on the disposal approach: propulsive perigee lowering (baseline, prop.yaml),
       drag device sized to the same solar-minimum lifetime, natural decay. Lifetime scaling
       t ~ B (exact within prop.yaml's decay model, where da/dt = -rho v a / B and rho = rho(h)).
  Margin links: R-02 quantified (drag 1.5x design; drag area at the ram-face value 0.0827 m2).

Usage: python3 ch10_risk_reserve.py [--json ch10_results.json]
"""
import argparse
import datetime as dt
import json
import math
import pathlib
import subprocess
import sys

import numpy as np
import yaml

HERE = pathlib.Path(__file__).resolve().parent
ext = yaml.safe_load(open(HERE / "d2_extensions.yaml", encoding="utf-8"))
_pr = yaml.safe_load(open(HERE.parents[2] / "sim/configs/eosat1/subsystems/prop.yaml", encoding="utf-8"))
prop_wet = _pr["sc_dry_mass_kg"] + _pr["propellant_mass_kg"]
out = {"date": dt.date.today().isoformat()}
tmp = HERE / "_ch10_baseline.json"
subprocess.run([sys.executable, str(HERE / "00_baseline_check.py"), "--json", str(tmp)],
               check=True, stdout=subprocess.DEVNULL)
B = json.load(open(tmp, encoding="utf-8"))
tmp.unlink()


def sec(t):
    print("\n" + "=" * 72 + "\n" + t + "\n" + "=" * 72)


def band(s):
    return "critical" if s >= 16 else "high" if s >= 10 else "medium" if s >= 5 else "low"


# D1 Table 15.2.1 probability ranges -> midpoints used for expected values
P_MID = {1: 0.025, 2: 0.125, 3: 0.35, 4: 0.65, 5: 0.90}

# ---------------------------------------------------------------- 10A register
sec("10A  X-09 register at PDR")
reg = {"R-01": (5, 4, "Wet mass exceeds launch allocation"),
       "R-02": (3, 4, "dV reserve eroded by drag above design case"),
       "R-03": (3, 3, "Disposal lifetime > 5 yr under low solar activity"),
       "R-04": (3, 4, "Imager TRL 5 at PDR delays CDR"),
       "R-05": (2, 4, "Single-string magnetometer, gyros, propulsion"),
       "R-06": (2, 3, "Continuous imaging drains battery (operator error)"),
       "R-07": (2, 5, "Unverified on-board parameter change (Hitomi)")}
# ECSS-M-ST-80C Fig 5-5 example index: likelihood letter A..E (we map D1 level 1..5 to A..E
# for illustration only; ECSS's example letters are per-project frequencies, not probabilities)
ECSS = {"E": ["Low", "Medium", "High", "Very High", "Very High"],
        "D": ["Low", "Low", "Medium", "High", "Very High"],
        "C": ["Very Low", "Low", "Low", "Medium", "High"],
        "B": ["Very Low", "Very Low", "Low", "Low", "Medium"],
        "A": ["Very Low", "Very Low", "Very Low", "Very Low", "Low"]}
rows = []
for k, (l, c, t) in reg.items():
    s = l * c
    e = ECSS["ABCDE"[l - 1]][c - 1]
    rows.append(dict(id=k, L=l, C=c, score=s, band=band(s), ecss=e))
    print(f"  {k} L{l} C{c} = {s:2d} {band(s):<8}  ECSS-example cell {'ABCDE'[l-1]}{c}: {e:<9} {t}")
out["10A_register"] = rows
out["10A_counts"] = {b: sum(1 for r in rows if r["band"] == b) for b in ("critical", "high", "medium", "low")}

# CDR position (E10-1)
cdr = {"R-01": (2, 3), "R-02": (3, 4), "R-03": (3, 3), "R-04": (2, 3), "R-05": (2, 4),
       "R-06": (2, 3), "R-07": (2, 5)}
out["10A_cdr"] = {k: dict(L=l, C=c, score=l * c, band=band(l * c)) for k, (l, c) in cdr.items()}
tot_pdr = sum(r["score"] for r in rows)
tot_cdr = sum(l * c for l, c in cdr.values())
print(f"  sum of scores PDR {tot_pdr}, CDR {tot_cdr}")
out["10A_sum"] = dict(pdr=tot_pdr, cdr=tot_cdr)

# waterfalls (E10-2): (date, L, C, event)
wf = {"R-01": [("2024-03-18", 3, 4, "SRR: mass growth expected from prop module and imager"),
               ("2024-07-15", 5, 4, "PDR: MEV 14.95 kg against 12.00 kg"),
               ("2024-09-30", 4, 4, "RFD raised; launch provider consulted"),
               ("2025-02-03", 2, 3, "mission-specific allocation agreed"),
               ("2026-05-11", 1, 2, "AR: measured wet mass inside allocation")],
      "R-04": [("2024-03-18", 4, 4, "SRR: imager TRL 4"),
               ("2024-07-15", 3, 4, "PDR: TRL 5, EM in build"),
               ("2024-12-16", 2, 4, "EM thermal-vacuum and imaging test passed"),
               ("2025-03-17", 2, 3, "CDR: TRL 6, design frozen"),
               ("2026-01-19", 1, 3, "QR: PFM imager qualified")]}
for k, steps in wf.items():
    print(f"  waterfall {k}: " + " -> ".join(f"{d[:7]} {l}x{c}={l*c}" for d, l, c, _ in steps))
out["10A_waterfall"] = {k: [dict(date=d, L=l, C=c, score=l * c, event=e) for d, l, c, e in v]
                        for k, v in wf.items()}

# ---------------------------------------------------------------- 10B EMV vs reserve
sec("10B  Expected monetary value vs cost reserve")
H4, H5 = B["H4"], B["H5"]
reserve = H4["p80"] - H4["p50"]
reserve_pt = H4["p80"] - H4["total"]
burn = H5["bac"] / ext["evm"]["duration_months"]           # kCAD/month, Phase B-D average
launch = ext["bottom_up"]["launch"][0]
imp = {"R-01": dict(cost=0.15 * launch, months=0.0, basis="slot change to a larger-mass slot, +15 % of launch line"),
       "R-04": dict(cost=60.0 + 3 * burn, months=3.0, basis="EM re-spin 60 kCAD + 3-month slip at the Phase B-D burn rate")}
emv_pdr = {k: P_MID[reg[k][0]] * v["cost"] for k, v in imp.items()}
emv_cdr = {k: P_MID[cdr[k][0]] * v["cost"] for k, v in imp.items()}
print(f"  reserve P80-P50 = {reserve:.1f} kCAD (P80 - point estimate {reserve_pt:.1f}); burn rate {burn:.1f} kCAD/month")
for k, v in imp.items():
    print(f"  {k}: impact {v['cost']:.1f} kCAD ({v['basis']}); EMV PDR {emv_pdr[k]:.1f}, CDR {emv_cdr[k]:.1f}")
s_pdr, s_cdr = sum(emv_pdr.values()), sum(emv_cdr.values())
print(f"  total EMV PDR {s_pdr:.1f} kCAD = {s_pdr/reserve*100:.0f} % of reserve; CDR {s_cdr:.1f} kCAD = {s_cdr/reserve*100:.0f} %")
# R-04 mitigation economics: EM TVAC before PDR, 45 kCAD, L3 -> L2
mit_cost = 45.0
d_emv = (P_MID[3] - P_MID[2]) * imp["R-04"]["cost"]
d_slip = (P_MID[3] - P_MID[2]) * imp["R-04"]["months"]
print(f"  R-04 mitigation {mit_cost:.0f} kCAD buys dEMV {d_emv:.1f} kCAD (net {d_emv-mit_cost:+.1f}) and"
      f" expected slip reduction {d_slip:.2f} months")
# check: EMV by Monte Carlo
rng = np.random.default_rng(20261201)
N = 200000
mc = sum((rng.random(N) < P_MID[reg[k][0]]) * imp[k]["cost"] for k in imp)
p80_risk = float(np.percentile(mc, 80))
print(f"  check: MC mean of discrete-risk cost {mc.mean():.1f} kCAD; its P80 {p80_risk:.1f}; P(both occur) {P_MID[5]*P_MID[3]:.3f}")
out["10B"] = dict(reserve=reserve, reserve_vs_point=reserve_pt, burn=burn, impacts=imp, emv_pdr=emv_pdr,
                  emv_cdr=emv_cdr, total_pdr=s_pdr, total_cdr=s_cdr, pct_pdr=s_pdr / reserve * 100,
                  pct_cdr=s_cdr / reserve * 100, mit_cost=mit_cost, mit_demv=d_emv,
                  mit_net=d_emv - mit_cost, mit_dslip=d_slip, mc_mean=float(mc.mean()), mc_p80=p80_risk)
# mass reduction that would avoid the RFD at PDR
phB = [p for p in B["H1"]["phases"] if p["phase"] == "B"][0]
cut = phB["wet"] - ext["cds_6u_typical_max_kg"]
print(f"  avoiding the RFD at PDR would need {cut:.2f} kg off the MEV wet mass ({cut/12.0*100:.0f} % of dry mass)")
out["10B"]["mass_cut_needed"] = cut

# ---------------------------------------------------------------- margin links (R-02)
sec("R-02 quantified: dV margin under drag excursions (EOSAT-1 rule)")
dv = ext["dv_lines"]
det = sum(dv["calculated"].values()) + sum(dv["orbit_maintenance"].values())
fac = (1 + ext["eosat_policy"]["phase_c_margin_pct"] / 100) * (1 + ext["eosat_policy"]["ops_reserve_pct"] / 100)
cap = B["H3"]["capability"]
drag = dv["orbit_maintenance"]["drag_makeup_2yr"]
res = {}
for name, f in (("design", 1.0), ("ram_face_area", 0.0827 / 0.07), ("drag_1p5x", 1.5)):
    d2 = det + drag * (f - 1)
    req = d2 * fac
    res[name] = dict(factor=f, det=d2, req=req, margin=cap - req)
    print(f"  {name:<14} drag x{f:.3f}: deterministic {d2:.2f}, required {req:.2f}, margin {cap-req:+.2f} m/s")
# iodine thruster (ECR-006): drag erodes the start reserve first. Starts available 848 (the count the
# 1272-cycle life test qualifies at 1.5x), disposal reserve 500, other active manoeuvres 78.
c07 = json.load(open(HERE / "ch07_results.json", encoding="utf-8"))["7C"]
st_avail, st_res = c07["starts"], ext["iodine"]["reserve"]["starts"]
st_drag = c07["starts_line"]["drag_makeup_2yr"]
st_other = sum(v for k, v in c07["starts_line"].items() if k not in ("drag_makeup_2yr", "disposal_513_to_390"))
for name, r in res.items():
    r["starts_margin"] = st_avail - st_res - st_other - st_drag * r["factor"]
    print(f"  {name:<14} start margin over the 500-start reserve: {r['starts_margin']:+.0f}")
k_st = (st_avail - st_res - st_other) / st_drag
print(f"  start reserve reached at drag x{k_st:.2f}")
out["R02"] = res
out["R02_k_starts"] = k_st

# ---------------------------------------------------------------- 10C RIDM disposal
sec("10C  RIDM: disposal alternatives")
B0, m0, cd = 77.9, 12.0, 2.2
A0 = m0 / (cd * B0)
nat_mean, nat_min, nat_f70 = 5.0, 14.2, 33.0          # prop.yaml natural decay from 513 km
burn_mean, burn_min, burn_f70 = 1.5, 4.2, 7.2          # prop.yaml after the 34.3 m/s burn
dev_mass = 0.30                                         # [ASSUMPTION E10-3] drag device mass
B_t = B0 * burn_min / nat_min
A_t = (m0 + dev_mass) / (cd * B_t)
dev_area = A_t - A0
a2 = dict(mean=nat_mean * B_t / B0, min=nat_min * B_t / B0, f70=nat_f70 * B_t / B0)
det_no_disp = det - dv["calculated"]["disposal_513_to_390"]
m_a2 = cap - det_no_disp * fac
m_a1 = cap - det * fac
print(f"  A0 check: {A0:.4f} m2 (prop.yaml 0.07); target B {B_t:.2f} kg/m2 -> total area {A_t:.3f} m2,"
      f" device adds {dev_area:.3f} m2 ({A_t/A0:.2f}x)")
print(f"  A1 propulsive: life {burn_mean}/{burn_min}/{burn_f70} yr (mean/min/F70 bound); dV margin {m_a1:+.1f} m/s; mass +0")
print(f"  A2 drag device: life {a2['mean']:.1f}/{a2['min']:.1f}/{a2['f70']:.1f} yr; dV margin {m_a2:+.1f} m/s;"
      f" mass +{dev_mass} kg -> wet {12.4+dev_mass:.2f} kg")
print(f"  A3 natural: life {nat_mean}/{nat_min}/{nat_f70} yr; dV margin {m_a2:+.1f} m/s")
# check t ~ B: the ratio of prop.yaml's own mean/min values for burn vs natural is not B-related
# (different starting orbit), so check with the model's limiting form instead: dt/dB = t/B
print(f"  check: lifetime ratio A2/A3 = {a2['min']/nat_min:.3f} = B ratio {B_t/B0:.3f}")
out["10C"] = dict(A0=A0, B_target=B_t, A_total=A_t, dev_area=dev_area, dev_mass=dev_mass,
                  A1=dict(mean=burn_mean, min=burn_min, f70=burn_f70, dv_margin=m_a1),
                  A2=dict(**a2, dv_margin=m_a2, wet=prop_wet + dev_mass),
                  A3=dict(mean=nat_mean, min=nat_min, f70=nat_f70, dv_margin=m_a2))
# ram-face area effect on disposal lifetime (helps)
f = 0.07 / 0.0827
print(f"  ram-face area: lifetimes x{f:.3f}: natural min {nat_min*f:.1f} yr, after burn min {burn_min*f:.2f} yr")
out["10C"]["ramface_factor"] = f

# ---------------------------------------------------------------- problem answers
sec("Problem answers")
pa = {}
sum_imp = sum(v["cost"] for v in imp.values())
pa["limit_certain"] = sum_imp
pa["limit_remote"] = 0.025 * sum_imp
pa["reserve_proposal"] = H4["p80"] + s_pdr
pa["P1_scores"] = {k: (l * c, band(l * c)) for k, (l, c) in
                   {"a": (4, 3), "b": (2, 5), "c": (1, 4), "d": (3, 2), "e": (5, 2)}.items()}
# P2: trigger on drag make-up rate where the EOSAT-1-rule margin reaches zero
rate0 = drag / 2.0
extra = (cap - det * fac) / fac          # extra deterministic dV that uses up the margin
pa["P2_rate_design"] = rate0
pa["P2_extra_dv"] = extra
pa["P2_rate_trigger"] = rate0 + extra / 2.0
pa["P2_ratio"] = pa["P2_rate_trigger"] / rate0
pa["P2_rate_trigger_starts"] = rate0 * k_st          # drag make-up rate at which the start reserve is reached
pa["P3_impact"] = 60 + 3 * 50
pa["P3_emv"] = P_MID[3] * pa["P3_impact"]
pa["P4_emv_r08"] = P_MID[2] * 40
pa["P4_total"] = s_pdr + pa["P4_emv_r08"]
pa["P4_pct"] = pa["P4_total"] / reserve * 100
At5 = (m0 + 0.5) / (cd * B_t)
pa["P5_area"] = At5
pa["P5_dev_area"] = At5 - A0
pa["P5_wet"] = prop_wet + 0.5
for k, v in pa.items():
    print(f"  {k}: {v}")
out["problems"] = pa

ap = argparse.ArgumentParser()
ap.add_argument("--json")
a = ap.parse_args()
if a.json:
    json.dump(out, open(HERE / a.json, "w", encoding="utf-8"), indent=1, default=float)
print("\ndone")
