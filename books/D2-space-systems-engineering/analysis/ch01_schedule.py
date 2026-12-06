#!/usr/bin/env python3
"""D2 Chapter 1 numbers: EOSAT-1 project lifecycle (worked example 1A), the cost of a late
requirement change (worked example 1B) and the problem answers that need arithmetic.

Inputs
  analysis/d2_extensions.yaml  milestones (X-07, [ASSUMPTION]) and dV lines (prop.yaml copy)
  sim/configs/eosat1/orbit.yaml  t0_epoch (T0 must equal the X-07 launch date)
  sim/configs/eosat1/subsystems/prop.yaml  masses, Isp
  STECKLEIN-2004 relative cost-to-fix ranges (typed in below from the paper's abstract)

Usage:  python3 ch01_schedule.py [--json out.json]
Prints every number Chapter 1 quotes; NUMBERS_ch01.md records them with their checks.
"""
import argparse
import datetime as dt
import json
import math
import pathlib

import yaml

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CFG = ROOT / "sim" / "configs" / "eosat1"
G0 = 9.80665
DAYS_PER_MONTH = 365.25 / 12.0          # mean Gregorian month, 30.4375 d

ext = yaml.safe_load(open(HERE / "d2_extensions.yaml", encoding="utf-8"))
orbit = yaml.safe_load(open(CFG / "orbit.yaml", encoding="utf-8"))
prop = yaml.safe_load(open(CFG / "subsystems" / "prop.yaml", encoding="utf-8"))
import sys as _sys  # noqa: E402
_sys.path.insert(0, str(HERE))
from _former_prop import FORMER_PROP, FORMER_ISP_MEAN_S, FORMER_DV_LINES  # noqa: E402

ms = {k: (v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v)))
      for k, v in ext["milestones"].items()}
out = {}


def months(a, b):
    return (ms[b] - ms[a]).days / DAYS_PER_MONTH


def section(t):
    print("\n" + "=" * 78 + "\n" + t + "\n" + "=" * 78)


# ------------------------------------------------------------------ 1A lifecycle map
section("1A  EOSAT-1 lifecycle: review dates, intervals and phase durations (X-07)")
t0_cfg = str(orbit["t0_epoch"])[:10]
assert t0_cfg == ms["T0"].isoformat(), (t0_cfg, ms["T0"])
order = ["KO_phaseB", "SRR", "PDR", "CDR", "QR", "AR", "ORR", "FRR", "LRR", "T0",
         "CRR", "ELR", "MCR"]
for a, b in zip(order, order[1:]):
    assert ms[a] < ms[b], (a, b)
print(f"  T0 = orbit.yaml t0_epoch = {t0_cfg}  (asserted equal to X-07 launch date)")
rows = []
for a, b in zip(order, order[1:]):
    d = (ms[b] - ms[a]).days
    rows.append((a, b, d, d / DAYS_PER_MONTH))
    print(f"  {a:>9} {ms[a]} -> {b:<4} {ms[b]}: {d:4d} d = {d / DAYS_PER_MONTH:5.1f} months")
seg_sum = sum(r[2] for r in rows if order.index(r[1]) <= order.index("T0"))
total = (ms["T0"] - ms["KO_phaseB"]).days
assert seg_sum == total
print(f"  check: sum of intervals KO->T0 = {seg_sum} d = total {total} d")

# ECSS phases (ECSS-M-ST-10C 4.4.3): B from KO to PDR (SRR inside), C to CDR, D to ORR
# (QR, AR, ORR in D), E from ORR to ELR (FRR, LRR, launch, CRR, ELR in E), F to MCR.
phases = [("B", "KO_phaseB", "PDR"), ("C", "PDR", "CDR"), ("D", "CDR", "ORR"),
          ("E", "ORR", "ELR"), ("F", "ELR", "MCR")]
print("  ECSS phase durations (boundaries at the closing review):")
ph_out = {}
for p, a, b in phases:
    ph_out[p] = months(a, b)
    print(f"    Phase {p}: {ms[a]} -> {ms[b]}  {ph_out[p]:5.1f} months")
pre_launch_E = months("ORR", "T0")
print(f"    of which Phase E before launch (ORR -> T0): {pre_launch_E:.1f} months;"
      f" T0 -> CRR {(ms['CRR'] - ms['T0']).days} d; T0 -> ELR {(ms['ELR'] - ms['T0']).days / 365.25:.2f} yr")
ko_t0 = total / DAYS_PER_MONTH
print(f"  KO -> T0 = {ko_t0:.1f} months; SRR -> T0 = {months('SRR', 'T0'):.1f} months")
dev_share = {p: 100 * ph_out[p] / sum(ph_out[q] for q in "BCD") for p in "BCD"}
print("  share of B+C+D development time: " +
      ", ".join(f"{p} {dev_share[p]:.0f} %" for p in "BCD"))
out["1A"] = dict(intervals=[(a, b, d, round(m, 2)) for a, b, d, m in rows],
                 phases=ph_out, ko_t0_months=ko_t0, dev_share=dev_share,
                 srr_t0=months("SRR", "T0"))

# ------------------------------------------------------------------ problem 1.4: 9-month CDR slip
section("Problem 1.4  CDR slips 9 months (all later reviews keep their spacing)")
slip_days = round(9 * DAYS_PER_MONTH)
cdr_new = ms["CDR"] + dt.timedelta(days=slip_days)
float_cdr_qr = (ms["QR"] - ms["CDR"]).days
print(f"  9 months = {slip_days} d; new CDR {cdr_new}")
new = {k: (ms[k] + dt.timedelta(days=slip_days) if order.index(k) >= order.index("CDR") else ms[k])
       for k in order}
print(f"  rigid shift: QR {new['QR']}, AR {new['AR']}, ORR {new['ORR']}, T0 {new['T0']}")
# If T0 is fixed by the rideshare slot, the CDR->ORR span must shrink by the slip
cdr_orr = (ms["ORR"] - ms["CDR"]).days
print(f"  with T0 fixed: CDR->ORR span {cdr_orr} d ({cdr_orr / DAYS_PER_MONTH:.1f} mo) must fall to"
      f" {cdr_orr - slip_days} d ({(cdr_orr - slip_days) / DAYS_PER_MONTH:.1f} mo),"
      f" a {100 * slip_days / cdr_orr:.0f} % compression of Phase D")
out["P1.4"] = dict(slip_days=slip_days, cdr_new=str(cdr_new), t0_rigid=str(new["T0"]),
                   phaseD_compression_pct=100 * slip_days / cdr_orr,
                   cdr_orr_days=cdr_orr)

# ------------------------------------------------------------------ 1B cost of a late change
section("1B  Cost of the disposal-burn requirement change by phase (STECKLEIN-2004 factors)")
# Relative cost to fix a requirements error, requirements phase = 1 (Stecklein et al. 2004,
# abstract): design 3-8, build 7-16, integration & test 21-78, operations 29 to >1500.
factors = {"Requirements (Phase A / SRR)": (1, 1), "Design (Phase B/C)": (3, 8),
           "Build (Phase C/D)": (7, 16), "Integration and test (Phase D)": (21, 78),
           "Operations (Phase E)": (29, 1500)}
base_pw = 3.0   # [ASSUMPTION] person-weeks to add the disposal requirement and close it at SRR
print(f"  base effort at SRR [ASSUMPTION]: {base_pw:.0f} person-weeks")
cost_rows = {}
for ph, (lo, hi) in factors.items():
    cost_rows[ph] = (lo * base_pw, hi * base_pw)
    print(f"    {ph:<34} x{lo:>4}-{hi:<5} -> {lo * base_pw:6.0f} - {hi * base_pw:6.0f} person-weeks")
# EOSAT-1 detail: the change consumed dV margin instead of hardware. The change was decided while
# the LMP-103S module was the baseline, so this part runs on the former values (_former_prop.py).
m_dry, m_p = prop["sc_dry_mass_kg"], FORMER_PROP["propellant_mass_kg"]
cap = FORMER_ISP_MEAN_S * G0 * math.log((m_dry + m_p) / m_dry)
calc = sum(FORMER_DV_LINES["calculated"].values())
maint = sum(FORMER_DV_LINES["orbit_maintenance"].values())
disp = FORMER_DV_LINES["calculated"]["disposal_513_to_390"]
pol = ext["eosat_policy"]
f = (1 + pol["phase_c_margin_pct"] / 100) * (1 + pol["ops_reserve_pct"] / 100)
req_before = (calc + maint - disp) * f
req_after = (calc + maint) * f
print(f"  former module: dV capability {cap:.1f} m/s; required before change {req_before:.1f} m/s"
      f" (margin {cap - req_before:+.1f}); after {req_after:.1f} m/s (margin {cap - req_after:+.1f})")
print(f"  disposal line {disp} m/s with margins = {disp * f:.1f} m/s of the"
      f" {cap - req_before:.1f} m/s margin ({100 * disp * f / (cap - req_before):.0f} % consumed)")
# check: identity margin_before - margin_after = disp*f
assert abs((cap - req_before) - (cap - req_after) - disp * f) < 1e-9
# Hardware alternative if the margin had not existed: extra propellant for 34.3*f m/s
dv_needed = req_after
mp_needed = m_dry * (math.exp(dv_needed / (FORMER_ISP_MEAN_S * G0)) - 1)
print(f"  propellant needed for {dv_needed:.1f} m/s at 208 s with 12.0 kg dry: {mp_needed:.3f} kg"
      f" (loaded {m_p:.3f} kg)")
# The same line on the live iodine baseline (prop.yaml since 2026-12-04): dV is plentiful,
# starts are not (one 20-min arc per start).
mp_i = prop["propellant_mass_kg"]
cap_i = prop["isp_s"] * G0 * math.log((m_dry + mp_i) / m_dry)
calc_i = sum(ext["dv_lines"]["calculated"].values())
maint_i = sum(ext["dv_lines"]["orbit_maintenance"].values())
disp_i = ext["dv_lines"]["calculated"]["disposal_513_to_390"]
rb_i, ra_i = (calc_i + maint_i - disp_i) * f, (calc_i + maint_i) * f
dv_arc = prop["thrust_n"] / (m_dry + mp_i) * ext["iodine"]["arc_s"]
st_disp, st_all = disp_i / dv_arc, ra_i / dv_arc
print(f"  iodine baseline: capability {cap_i:.1f} m/s; required without disposal {rb_i:.2f}, with {ra_i:.2f} m/s;"
      f" disposal with margins {disp_i*f:.1f} m/s = {100*disp_i*f/(cap_i-rb_i):.1f} % of the margin it found;"
      f" disposal arcs {st_disp:.0f} of {st_all:.0f} starts ({100*st_disp/st_all:.0f} %)")
out["1B"] = dict(base_pw=base_pw, cost_rows=cost_rows, cap=cap, req_before=req_before,
                 req_after=req_after, margin_before=cap - req_before, margin_after=cap - req_after,
                 disp_with_margins=disp * f, mp_needed=mp_needed,
                 iodine=dict(cap=cap_i, req_before=rb_i, req_after=ra_i, disp_with_margins=disp_i * f,
                             share_pct=100 * disp_i * f / (cap_i - rb_i), starts_disposal=st_disp,
                             starts_total=st_all))

# ------------------------------------------------------------------ problem 1.3: three late changes
section("Problem 1.3  Three late changes, base effort 1 person-week each at SRR")
cases = [("A: interface connector change found at PDR (design)", 3, 8),
         ("B: harness length error found at integration", 21, 78),
         ("C: ground-station frequency error found in commissioning", 29, 1500)]
for name, lo, hi in cases:
    print(f"  {name}: {lo}-{hi} person-weeks (geometric mean {math.sqrt(lo * hi):.0f})")
out["P1.3"] = [(n, lo, hi, math.sqrt(lo * hi)) for n, lo, hi in cases]

ap = argparse.ArgumentParser()
ap.add_argument("--json")
a = ap.parse_args()
if a.json:
    json.dump(out, open(a.json, "w"), indent=1, default=str)
