#!/usr/bin/env python3
"""Chapter 9 (Technical Reviews from SRR to End of Life): every number the chapter computes.

  9A  EOSAT-1 PDR data pack: margins H1-H3 at PDR (from 00_baseline_check.py, rerun here),
      the requirement-status teaching data set at PDR (EXTENSIONS_ch09 E9-1), the top risks
      (X-09), and the D1 Table 16.5.2 scorecard -> board outcome.
  9B  QR / AR: NCR log teaching data set (E9-3) and the VCD closure status read from
      analysis/ch13_results.json (Chapter 13's 30-requirement sample).
  9C  CRR timing against O1 Table 12.2 (LEOP 1-3 d, commissioning 2-4 weeks).
  RID model (E9-2): RID counts, dispositions and the exponential closure curve, checked by
      Monte Carlo; review intervals from the X-07 milestones; review-depth ratios (Genesis).

Usage: python3 ch09_reviews.py [--json ch09_results.json]
Stdlib + numpy + PyYAML. Code MIT, text CC BY 4.0.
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
out = {"date": dt.date.today().isoformat()}

# ---------------------------------------------------------------- baseline numbers (rerun)
tmp = HERE / "_ch09_baseline.json"
subprocess.run([sys.executable, str(HERE / "00_baseline_check.py"), "--json", str(tmp)],
               check=True, stdout=subprocess.DEVNULL)
B = json.load(open(tmp, encoding="utf-8"))
tmp.unlink()


def sec(t):
    print("\n" + "=" * 72 + "\n" + t + "\n" + "=" * 72)


# ---------------------------------------------------------------- milestones / intervals
sec("Review intervals (X-07 milestones)")
ms = {k: dt.date.fromisoformat(str(v)) for k, v in ext["milestones"].items()}
order = ["KO_phaseB", "SRR", "PDR", "CDR", "QR", "AR", "ORR", "FRR", "LRR", "T0", "CRR", "ELR", "MCR"]
iv = {}
for a, b in zip(order[:-1], order[1:]):
    d = (ms[b] - ms[a]).days
    iv[f"{a}->{b}"] = d
    print(f"  {a:>9} -> {b:<4} {d:4d} d = {d/7:5.1f} wk = {d/30.44:4.1f} months")
out["intervals_days"] = iv
crr_days = (ms["CRR"] - ms["T0"]).days
print(f"  CRR at T0 + {crr_days} d")

# ---------------------------------------------------------------- 9A margins at PDR
sec("9A  PDR margins (H1-H3)")
phB = [p for p in B["H1"]["phases"] if p["phase"] == "B"][0]
mass = dict(wet_pdr=phB["wet"], margin_pct=phB["margin_pct"], need=phB["need"],
            cds=ext["cds_6u_typical_max_kg"])
H2, H3 = B["H2"], B["H3"]
pwr_margin = H2["margin_vs_capability_pct"]
gsfc_B = ext["gsfc_power_margin_pct"]["B"]
dv_cap, dv_req_e, dv_req_esa = H3["capability"], H3["req_eosat"], H3["req_esa"]
dv_m_e, dv_m_esa = dv_cap - dv_req_e, dv_cap - dv_req_esa
print(f"  mass: PDR wet {mass['wet_pdr']:.2f} kg vs CDS {mass['cds']:.2f} kg -> {mass['margin_pct']:.1f} %")
print(f"  power: {pwr_margin:.1f} % vs GSFC Phase B {gsfc_B} %  -> {'pass' if pwr_margin >= gsfc_B else 'fail'}")
print(f"  dV: cap {dv_cap:.1f}; EOSAT rule req {dv_req_e:.1f} -> {dv_m_e:+.1f} m/s ({dv_m_e/dv_req_e*100:+.1f} %);"
      f" ESA rule req {dv_req_esa:.1f} -> {dv_m_esa:+.1f} m/s")
out["9A_margins"] = dict(mass=mass, power_pct=pwr_margin, gsfc_B=gsfc_B, dv_cap=dv_cap,
                         dv_req_eosat=dv_req_e, dv_margin_eosat=dv_m_e,
                         dv_margin_eosat_pct=dv_m_e / dv_req_e * 100,
                         dv_req_esa=dv_req_esa, dv_margin_esa=dv_m_esa)

# ---------------------------------------------------------------- 9A requirement status (E9-1)
sec("9A  Requirement status at PDR (E9-1 teaching data set)")
req = dict(MR=10, SR=50, SSR=100, IR=25, OR=20)          # X-04 seed set sizes
n_req = sum(req.values())
# [ASSUMPTION E9-1] status at PDR
alloc_missing = 6          # SR without a child allocation (all in the payload and thermal areas)
method_missing = 9         # requirements without a verification method
tbd, tbc = 11, 7           # open TBD / TBC at PDR
sr_alloc = (req["SR"] - alloc_missing) / req["SR"] * 100
meth = (n_req - method_missing) / n_req * 100
print(f"  requirements {n_req}; SR allocated {sr_alloc:.0f} %; with method {meth:.1f} %; TBD {tbd}, TBC {tbc}"
      f" ({(tbd+tbc)/n_req*100:.1f} % of the set)")
out["9A_req"] = dict(n=n_req, by_level=req, sr_alloc_pct=sr_alloc, method_pct=meth, tbd=tbd, tbc=tbc,
                     tbx_pct=(tbd + tbc) / n_req * 100)

# ---------------------------------------------------------------- 9A risks (X-09)
risks = {"R-01": (5, 4), "R-02": (3, 4), "R-03": (3, 3), "R-04": (3, 4), "R-05": (2, 4),
         "R-06": (2, 3), "R-07": (2, 5)}


def band(s):
    return "C" if s >= 16 else "H" if s >= 10 else "M" if s >= 5 else "L"


top = sorted(risks.items(), key=lambda kv: -kv[1][0] * kv[1][1])
print("  risks:", ", ".join(f"{k} {l}x{c}={l*c}{band(l*c)}" for k, (l, c) in top))
n_crit = sum(1 for l, c in risks.values() if band(l * c) == "C")
n_high = sum(1 for l, c in risks.values() if band(l * c) == "H")
out["9A_risks"] = dict(n_critical=n_crit, n_high=n_high)

# ---------------------------------------------------------------- 9A scorecard (D1 §16.5.2)
sec("9A  PDR scorecard against D1 Table 16.5.2")
# (id, criterion, priority, status, evidence)  status: P pass, F fail, PA partial
score = [
    (1, "All requirements allocated", "must", "PA", f"SR allocated {sr_alloc:.0f} %"),
    (2, "Preliminary design complete", "must", "P", "DDF issue 1, all subsystems"),
    (3, "Budgets close with Phase B margin", "must", "F",
     f"mass {mass['margin_pct']:.1f} %; power {pwr_margin:.1f} %; dV {dv_m_e:+.1f} m/s"),
    (4, "Equipment selected (BOM)", "must", "P", "BOM with TRL (X-05)"),
    (5, "Interfaces defined (N2, ICDs)", "must", "P", "ICD set issue 1 (Ch 5)"),
    (6, "Verification matrix with methods", "must", "PA", f"{meth:.1f} % with method"),
    (7, "No critical risk unmitigated", "must", "P", "R-01 critical, RFD raised"),
    (8, "Test plan outline", "should", "P", "AIT plan outline"),
    (9, "Software architecture", "should", "P", "SW architecture doc"),
    (10, "Bottom-up cost updated", "must", "P", "X-06 bottom-up"),
]
must_fail = [s for s in score if s[2] == "must" and s[3] == "F"]
must_part = [s for s in score if s[2] == "must" and s[3] == "PA"]
outcome = "NO GO" if len(must_fail) > 1 else ("GO WITH ACTIONS" if must_fail or must_part else "GO")
for s in score:
    print(f"  {s[0]:2d} {s[1]:<38} {s[2]:<6} {s[3]:<2} {s[4]}")
print(f"  must-pass failed: {len(must_fail)}, partial: {len(must_part)} -> {outcome}")
out["9A_score"] = dict(must_fail=len(must_fail), must_partial=len(must_part), outcome=outcome)

# ---------------------------------------------------------------- RID model (E9-2)
sec("RIDs at PDR (E9-2 teaching data set) and closure model")
rid = dict(raised=64, withdrawn=5, rejected=4)             # [ASSUMPTION E9-2]
rid["valid"] = rid["raised"] - rid["withdrawn"] - rid["rejected"]
rid["major"] = 8
rid["minor"] = rid["valid"] - rid["major"]
rid["closed_at_collocation"] = 21                           # closed at collocation with no action
rid["with_action"] = rid["valid"] - rid["closed_at_collocation"]
rid["to_board"] = 3                                         # majors left for the review authority
tau_minor, tau_major = 6.0, 14.0                            # weeks, mean closure time [ASSUMPTION]
pdr_cdr_wk = (ms["CDR"] - ms["PDR"]).days / 7
# open actions only: closed-at-collocation RIDs close at t = 0
n_act_major = rid["major"]
n_act_minor = rid["with_action"] - n_act_major


def open_at(t):
    return n_act_minor * math.exp(-t / tau_minor) + n_act_major * math.exp(-t / tau_major)


o_cdr = open_at(pdr_cdr_wk)
t90 = None
for w in np.arange(0, 60, 0.01):
    if open_at(w) <= 0.1 * rid["with_action"]:
        t90 = float(w)
        break
# Monte Carlo check of the expected count open at CDR
rng = np.random.default_rng(20261201)
N = 20000
mc = ((rng.exponential(tau_minor, (N, n_act_minor)) > pdr_cdr_wk).sum(1)
      + (rng.exponential(tau_major, (N, n_act_major)) > pdr_cdr_wk).sum(1))
print(f"  raised {rid['raised']}, valid {rid['valid']} (major {rid['major']}, minor {rid['minor']});"
      f" closed at collocation {rid['closed_at_collocation']}; with action {rid['with_action']}; to board {rid['to_board']}")
print(f"  PDR->CDR {pdr_cdr_wk:.1f} weeks; expected open actions at CDR {o_cdr:.2f} (MC mean {mc.mean():.2f});"
      f" 90 % of actions closed after {t90:.1f} weeks")
p_any_major_open = 1 - (1 - math.exp(-pdr_cdr_wk / tau_major)) ** n_act_major
print(f"  P(at least one major action still open at CDR) = {p_any_major_open:.3f}"
      f" (MC {((rng.exponential(tau_major,(N,n_act_major))>pdr_cdr_wk).any(1)).mean():.3f})")
out["rid"] = dict(**rid, tau_minor=tau_minor, tau_major=tau_major, pdr_cdr_wk=pdr_cdr_wk,
                  open_at_cdr=o_cdr, open_at_cdr_mc=float(mc.mean()), t90_wk=t90,
                  p_major_open_cdr=p_any_major_open)

# ---------------------------------------------------------------- review depth
sec("Review depth: Genesis CDR and a sizing rule")
gen_charts, gen_min = 148, 4 * 60
print(f"  Genesis SRC-AU CDR: {gen_charts} charts in {gen_min} min = {gen_min/gen_charts:.2f} min per chart")
# EOSAT-1 PDR pack sizing [ASSUMPTION E9-4]
pages, min_per_page, reviewers, days = 820, 6, 6, 15
hours = pages * min_per_page / 60
print(f"  EOSAT-1 PDR pack {pages} pages x {min_per_page} min/page = {hours:.0f} reviewer-hours;"
      f" {reviewers} reviewers -> {hours/reviewers:.1f} h each over {days} working days")
# coverage if every page is read by two reviewers
hours2 = 2 * hours
print(f"  double reading: {hours2:.0f} h -> {hours2/reviewers:.1f} h per reviewer, {hours2/reviewers/days:.1f} h/day")
out["depth"] = dict(gen_min_per_chart=gen_min / gen_charts, pages=pages, min_per_page=min_per_page,
                    reviewers=reviewers, days=days, hours=hours, hours_double=hours2,
                    h_per_reviewer=hours / reviewers, h_per_reviewer_double=hours2 / reviewers,
                    h_per_day_double=hours2 / reviewers / days)

# ---------------------------------------------------------------- 9B NCRs and VCD at QR/AR
sec("9B  QR/AR: NCR log (E9-3) and VCD status (Chapter 13)")
ncr = dict(raised=27, major=5, minor=22, major_closed_qr=2, minor_closed_qr=14,
           major_closed_ar=3, minor_closed_ar=18)                    # [ASSUMPTION E9-3]
ncr_open_qr = ncr["raised"] - ncr["major_closed_qr"] - ncr["minor_closed_qr"]
ncr_open_ar = ncr["raised"] - ncr["major_closed_ar"] - ncr["minor_closed_ar"]
print(f"  NCRs raised {ncr['raised']} ({ncr['major']} major); open at QR {ncr_open_qr}"
      f" (major {ncr['major']-ncr['major_closed_qr']}); open at AR {ncr_open_ar} (major {ncr['major']-ncr['major_closed_ar']})")
vcd = None
p13 = HERE / "ch13_results.json"
if p13.exists():
    v = json.load(open(p13, encoding="utf-8"))["vcd"]
    vcd = dict(n=v["n"], planned_qr=v["planned_cum"]["QR"], closed_qr=v["achieved_cum_to_AR"]["QR"],
               planned_ar=v["planned_cum"]["AR"], closed_ar=v["achieved_cum_to_AR"]["AR"],
               open_ncr=v["open_ncr_ids"], open_iov=v["open_iov_ids"], status_ar=v["status_at_AR"])
    print(f"  VCD sample {vcd['n']}: QR closed {vcd['closed_qr']}/{vcd['planned_qr']} planned;"
          f" AR closed {vcd['closed_ar']}/{vcd['planned_ar']} planned; open-NCR {len(vcd['open_ncr'])}, IOV {len(vcd['open_iov'])}")
out["9B"] = dict(ncr=ncr, ncr_open_qr=ncr_open_qr, ncr_open_ar=ncr_open_ar, vcd=vcd)

# ---------------------------------------------------------------- 9C CRR timing
sec("9C  CRR timing vs O1 Table 12.2")
leop = (1, 3)
comm_days = (14, 28)
earliest, latest = leop[0] + comm_days[0], leop[1] + comm_days[1]
print(f"  LEOP + commissioning = {earliest}-{latest} d; CRR planned at T0+{crr_days} d;"
      f" slack in the worst case {crr_days-latest:+d} d")
out["9C"] = dict(crr_days=crr_days, earliest=earliest, latest=latest, slack_worst=crr_days - latest)

# ---------------------------------------------------------------- problem answers
sec("Problem answers")
pa = {}
pa["p_single_major_open"] = math.exp(-pdr_cdr_wk / tau_major)
pa["P2_hours"] = 2 * 1400 * 6 / 60
pa["P2_days"] = pa["P2_hours"] / (5 * 2.5)
pa["P3_open"] = 34 * math.exp(-44 / 5) + 6 * math.exp(-44 / 12)
pa["P3_pmaj"] = 1 - (1 - math.exp(-44 / 12)) ** 6
pa["P5_margin_pct"] = (14.95 - B["H1"]["phases"][2]["wet"]) / 14.95 * 100
pa["P7_hours"] = 3 * 300 * 6 / 60
# P8 (iodine baseline): ELR with 260 m/s and 290 of the 848 life-test-backed starts used [problem data];
# reserve 40 m/s / 500 starts (prop.yaml); disposal 35.60 m/s as 459 arcs
pa["P8"] = dict(dv_over_policy=260 - 40, dv_over_burn=round(260 - 35.60, 2), starts_left=848 - 290,
                starts_over_reserve=848 - 290 - 500, starts_over_burn=848 - 290 - 459)
for k, v in pa.items():
    print(f"  {k}: {v}")
out["problems"] = pa

ap = argparse.ArgumentParser()
ap.add_argument("--json")
a = ap.parse_args()
if a.json:
    json.dump(out, open(HERE / a.json, "w", encoding="utf-8"), indent=1, default=float)
print("\ndone")
