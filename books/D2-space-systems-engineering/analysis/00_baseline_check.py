#!/usr/bin/env python3
"""D2 baseline check: the headline numbers Space Systems Engineering Through the Lifecycle rests on.

Reads the frozen EOSAT-1 configuration (sim/configs/eosat1), O1's numbers.json (power profiles
produced by sim/tools/power_budget.py) and D2's proposed extensions (analysis/d2_extensions.yaml),
then computes, each with an independent check:

  H1  mass budget through the phases (CBE -> MEV -> + system margin) against the CDS 6U
      typical maximum, and the allocation each phase would need to close;
  H2  power margin at EOL against the GSFC-STD-1000 phase thresholds and the ESA rule;
  H3  delta-V margin under EOSAT-1's own rule and under ESA's assessment-study philosophy,
      and the iodine thruster's life margins (impulse, firing time, starts, power per arc);
  H4  cost: D1's illustrative mass CERs vs the D2 bottom-up baseline, and a Monte Carlo
      S-curve (P50/P70/P80) with an analytic moment check;
  H5  an EVM status (CPI, SPI, EAC, TCPI) with algebraic cross-checks;
  H6  schedule durations between reviews, back-planned to T0.

Usage:  python3 00_baseline_check.py [--json out.json]
Stdlib + numpy + PyYAML only. Licence: CC BY 4.0 (text) / MIT (code), as the series.
"""
import argparse
import sys as _sys
from pathlib import Path as _P
_sys.path.insert(0, str(_P(__file__).resolve().parent))
import datetime as dt
import json
import math
import pathlib
import sys

import numpy as np
import yaml

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]                      # .../c2o
CFG = ROOT / "sim" / "configs" / "eosat1"
O1_NUMBERS = ROOT / "books" / "O1-spacecraft-mission-operations" / "numbers.json"
G0 = 9.80665
MU = 398600.4418        # km^3/s^2
RE = 6378.137           # km


def load(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


def section(title):
    print("\n" + "=" * 78 + "\n" + title + "\n" + "=" * 78)


# --------------------------------------------------------------------------- inputs
ext = load(HERE / "d2_extensions.yaml")
tcs = load(CFG / "subsystems" / "tcs.yaml")
prop = load(CFG / "subsystems" / "prop.yaml")
aocs = load(CFG / "subsystems" / "aocs.yaml")
eps = load(CFG / "subsystems" / "eps.yaml")
orbit = load(CFG / "orbit.yaml")
o1 = json.load(open(O1_NUMBERS, encoding="utf-8"))
out = {"meta": {"o1_numbers_commit": o1["meta"]["commit_short"],
                "date": dt.date.today().isoformat()}}

# --------------------------------------------------------------------------- H1 mass
section("H1  Mass budget through the lifecycle (CDS Rev 14.1 6U typical maximum)")
nodes = {n["name"]: n for n in tcs["network"]["nodes"]}
m = {}
m["structure"] = nodes["structure"]["mass_kg"]
m["panels"] = sum(nodes[k]["mass_kg"] for k in
                  ("panel_px", "panel_mx", "panel_py", "panel_my", "panel_pz", "panel_mz"))
m["wings"] = nodes["wing_py"]["mass_kg"] + nodes["wing_my"]["mass_kg"]
m["obc"] = nodes["obc"]["mass_kg"]
# battery node is given as a capacitance: 0.5 kg x 900 + 0.1 kg Al x 896 (tcs.yaml comment)
m["battery"] = 0.6
assert abs(0.5 * 900 + 0.1 * 896 - nodes["battery"]["capacitance_j_per_k"]) < 1.0
m["ttc"] = nodes["ttc"]["mass_kg"]
m["payload"] = nodes["payload"]["mass_kg"]
m["aocs"] = nodes["aocs"]["mass_kg"]
# iodine unit (since 2026-12-04): dry = brochure wet mass 1.2 kg - prop.yaml iodine load
m_prop = prop["propellant_mass_kg"]
m["prop"] = ext["prop_unit_wet_mass_kg"] - m_prop
# check: tcs.yaml body node 600 J/K = m x 896, reservoir 200 J/K = iodine x 145 + rest x 896
m_tcs = nodes["prop"]["capacitance_j_per_k"] / 896.0 + \
    (nodes["thruster"]["capacitance_j_per_k"] - m_prop * 145.0) / 896.0
assert abs(m_tcs - m["prop"]) < 0.02
print(f"  propulsion unit dry {m['prop']:.3f} kg (1.2 kg wet - {m_prop} kg iodine);"
      f" check from tcs.yaml capacitances {m_tcs:.3f} kg")
dry_cfg = prop["sc_dry_mass_kg"]
assert dry_cfg == aocs["mass_properties"]["mass_kg"]
sum_nodes = sum(m.values())
unalloc = dry_cfg - sum_nodes
print(f"  node masses (kg): " + ", ".join(f"{k} {v:.3f}" for k, v in m.items()))
print(f"  sum of nodes {sum_nodes:.3f} kg; dry mass (prop.yaml/aocs.yaml) {dry_cfg:.2f} kg;"
      f" unallocated {unalloc:.3f} kg ({100*unalloc/dry_cfg:.1f} %)")

mat = ext["maturity_margin_pct"]
sysm = ext["system_margin_pct"]
alloc = ext["cds_6u_typical_max_kg"]
resid = ext["propellant_residual_pct"] / 100.0
items = [(it["node"], m[it["node"]], it["cat"]) for it in ext["mass_items"]]
items.append(("unallocated", unalloc, ext["unallocated_category"]))

def mev(phase_idx):
    return sum(mass * (1 + mat[cats[phase_idx]] / 100.0) for _, mass, cats in items)

phase_rows = []
for ph, idx in (("A", 0), ("B", 0), ("C", 1), ("D", None)):
    mev_dry = dry_cfg if idx is None else mev(idx)        # Phase D: masses measured
    sys_pct = sysm[ph]
    dry_with_sys = mev_dry * (1 + sys_pct / 100.0)
    wet = dry_with_sys + m_prop * (1 + resid)
    margin_kg = alloc - wet
    margin_pct = 100.0 * margin_kg / alloc
    need = wet   # allocation needed for zero margin
    phase_rows.append(dict(phase=ph, mev_dry=mev_dry, sys_pct=sys_pct, dry_sys=dry_with_sys,
                           wet=wet, margin_kg=margin_kg, margin_pct=margin_pct, need=need))
    print(f"  Phase {ph}: MEV dry {mev_dry:6.3f} kg, +{sys_pct:>2d} % system -> {dry_with_sys:6.3f} kg,"
          f" wet {wet:6.3f} kg; vs {alloc:.2f} kg: margin {margin_kg:+.3f} kg ({margin_pct:+.1f} %)")
equip_allow = 100 * (mev(0) / dry_cfg - 1)
print(f"  equipment maturity allowance over CBE (Phase A/B categories): {equip_allow:.1f} %")
# independent check 1: limiting case - all items cat A, system 0 -> wet = 1.05*dry + prop*1.02
lim = 1.05 * dry_cfg + m_prop * (1 + resid)
print(f"  check: all-A, 0 % system limiting case wet = {lim:.3f} kg (hand: 1.05x12.0+{m_prop*(1+resid):.4f} = {1.05*12+m_prop*(1+resid):.3f})")
# independent check 2: simple wet vs CDS without any margin
print(f"  check: bare wet mass (config) {dry_cfg + m_prop:.2f} kg exceeds {alloc:.2f} kg by "
      f"{dry_cfg + m_prop - alloc:.2f} kg before any margin")
out["H1"] = dict(nodes=m, sum_nodes=sum_nodes, unallocated=unalloc, phases=phase_rows,
                 equipment_allowance_pct=equip_allow)

# --------------------------------------------------------------------------- H2 power
section("H2  Power margin at EOL (sim/tools/power_budget.py results via O1 numbers.json)")
prof = {}
for r in o1["rows"]:
    if r["group"] == "Power profiles" and isinstance(r["value"], str) and r["value"].startswith("gen"):
        parts = r["value"].replace("gen ", "").replace("load ", "").replace("margin ", "").split(" / ")
        prof[r["name"]] = tuple(float(x) for x in parts)
key = "nominal_imaging — worst-beta (day 345, β=-31.2°)"
gen, load_w, marg = prof[key]
m_cap = 100 * (gen - load_w) / gen          # margin against EOL capability
m_load = 100 * (gen - load_w) / load_w      # margin over predicted load
print(f"  design case {key}: gen {gen} W, load {load_w} W")
print(f"  margin vs capability {m_cap:.1f} %; margin over load {m_load:.1f} %")
for ph, thr in ext["gsfc_power_margin_pct"].items():
    print(f"    GSFC phase {ph:>4}: threshold {thr:>2d} % -> {'meets' if m_cap > thr else 'FAILS'}")
esa_req = load_w * (1 + ext["esa_power_mean_maturity_pct"] / 100) * (1 + ext["esa_power_system_margin_pct"] / 100)
print(f"  ESA rule: required EOL generation {esa_req:.1f} W (load x1.10 x1.20) vs {gen} W -> "
      f"{'meets' if gen >= esa_req else 'FAILS'}")
cont = prof["imaging_continuous — worst-beta (day 345, β=-31.2°)"]
print(f"  continuous imaging (worst beta): gen {cont[0]} / load {cont[1]} -> {100*(cont[0]-cont[1])/cont[0]:+.1f} % (does not close)")
# independent check: analytic generation estimate from the eps.yaml loss stack
al = eps["array_losses"]
K_bol = 1361 * eps["cell_efficiency"] * al["inherent_degradation"] * \
        (1 + al["temp_coeff_per_c"] * (al["array_temp_sunlit_c"] - al["temp_ref_c"])) * 0.97 * al["harness_efficiency"]
age = 1 - al["annual_degradation"] * al["design_life_years"]
K_eol = K_bol * age
sp = eps["solar_panels"]
wing_area = sp["wing_py_area_m2"] + sp["wing_my_area_m2"]
beta = math.radians(31.2)
ecl = 0.351           # O1 number log, eclipse fraction at the worst-beta day is near the minimum
# SADA tracks in-plane angle; out-of-plane loss cos(beta). Body cells ignored (lower bound).
gen_wings = K_eol * wing_area * math.cos(beta) * (1 - ecl)
print(f"  check: K_BOL {K_bol:.1f} W/m2 (eps.yaml comment 292), K_EOL {K_eol:.1f} W/m2 (comment 267.9);"
      f" tracked wings alone, orbit average = {gen_wings:.1f} W (lower bound; tool 45.1 W incl. body cells)")
out["H2"] = dict(gen=gen, load=load_w, margin_vs_capability_pct=m_cap, margin_over_load_pct=m_load,
                 esa_required_gen=esa_req, K_bol=K_bol, K_eol=K_eol, wings_only_estimate=gen_wings)

# --------------------------------------------------------------------------- H3 delta-V
section("H3  Delta-V budget against two margin policies, and the thruster's life margins")
m_dry = prop["sc_dry_mass_kg"]
isp = prop["isp_s"]
cap = isp * G0 * math.log((m_dry + m_prop) / m_dry)
calc = sum(ext["dv_lines"]["calculated"].values())
maint = sum(ext["dv_lines"]["orbit_maintenance"].values())
det = calc + maint
pol = ext["eosat_policy"]
c_marg = det * pol["phase_c_margin_pct"] / 100
ops = (det + c_marg) * pol["ops_reserve_pct"] / 100
req_eosat = det + c_marg + ops
req_esa = calc * 1.05 + maint * 2.0
print(f"  capability (Isp {isp} s, rocket eq.) {cap:.1f} m/s")
print(f"  deterministic {det:.2f} m/s (calculated {calc:.2f} + maintenance {maint:.2f})")
print(f"  EOSAT-1 rule (+5 % Phase C, +10 % ops): required {req_eosat:.2f} m/s -> margin {cap-req_eosat:+.1f} m/s ({100*(cap-req_eosat)/req_eosat:+.0f} %)")
print(f"  ESA SRE-PA rule (5 % calculated, 100 % maintenance): required {req_esa:.2f} m/s -> margin {cap-req_esa:+.1f} m/s")
# independent checks: disposal dV from vis-viva; prop.yaml TOTAL REQUIRED 65.76 m/s
r1, rp = RE + 513.0, RE + 390.0
dv_disp = 1000 * (math.sqrt(MU / r1) - math.sqrt(MU * (2 / r1 - 2 / (r1 + rp))))
print(f"  check: disposal dV by vis-viva {dv_disp:.2f} m/s impulsive (prop.yaml 34.32; /0.964 = {dv_disp/0.964:.2f} as arcs);"
      f" EOSAT-1 rule total equals prop.yaml TOTAL REQUIRED 65.76 m/s: {abs(req_eosat-65.76) < 0.01}")
assert abs(req_eosat - 65.76) < 0.01
# life margins of the iodine thruster: total impulse, firing time, starts (note §5)
io = ext["iodine"]
F = prop["thrust_n"]
m0 = m_dry + m_prop
dv_arc = F / m0 * io["arc_s"]
I_used = m0 * req_eosat
t_fire_h = I_used / F / 3600
starts = req_eosat / dv_arc
print(f"  one {io['arc_s']} s arc: {1000*dv_arc:.2f} mm/s; budget {req_eosat:.2f} m/s -> {I_used:.0f} N s"
      f" ({100*I_used/io['rated_impulse_ns']:.1f} % of {io['rated_impulse_ns']} N s), {t_fire_h:.0f} h"
      f" ({100*t_fire_h/io['rated_firing_h']:.1f} % of {io['rated_firing_h']} h), {starts:.0f} starts"
      f" ({starts/io['qualified_cycles']:.1f} x the {io['qualified_cycles']} qualified)")
pw = io["power_arc_profile"]
print(f"  power, one arc per orbit (note §11.1, sim): gen {pw['gen_w']} W / load {pw['load_w']} W ="
      f" {pw['gen_w']/pw['load_w']:.2f} against {io['power_ratio_required']}")
# check: impulse by the rocket equation's own route, m0 * (1 - exp(-dv/ve)) * ve
ve = isp * G0
I_chk = m0 * (1 - math.exp(-req_eosat / ve)) * ve
print(f"  check: propellant for the budget {1000*m0*(1-math.exp(-req_eosat/ve)):.1f} g; impulse from it {I_chk:.0f} N s"
      f" (constant-mass value {I_used:.0f} N s, {100*(I_used/I_chk-1):.2f} % higher)")
out["H3"] = dict(capability=cap, deterministic=det, req_eosat=req_eosat, req_esa=req_esa,
                 dv_disposal_check=dv_disp, isp=isp, dv_arc=dv_arc, impulse_ns=I_used,
                 firing_h=t_fire_h, starts=starts, power_ratio=pw["gen_w"] / pw["load_w"])

# --------------------------------------------------------------------------- H4 cost
section("H4  Cost: D1 illustrative CERs vs D2 bottom-up; Monte Carlo S-curve")
cer_total = 0.0
for grp, (a, b) in ext["d1_cer"].items():
    M = sum(m[n] for n in ext["cer_mass_groups"][grp])
    c = a * M ** b
    cer_total += c
    print(f"  CER {grp:<9} M = {M:5.2f} kg -> {c:7.0f} kCAD")
bu = ext["bottom_up"]
hw_keys = ["structure", "eps", "obdh", "aocs", "ttc", "thermal", "harness", "payload", "propulsion"]
hw = sum(bu[k][0] for k in hw_keys)
cer_hw_cmp = sum(bu[k][0] for k in ("structure", "eps", "obdh", "aocs", "ttc", "payload", "propulsion"))
total_bu = sum(v[0] for v in bu.values())
print(f"  CER hardware sum {cer_total:.0f} kCAD vs bottom-up same lines {cer_hw_cmp:.0f} kCAD -> ratio {cer_total/cer_hw_cmp:.1f}")
print(f"  bottom-up hardware {hw:.0f} kCAD; total (incl. launch, ground, ops) {total_bu:.0f} kCAD")

rng = np.random.default_rng(ext["mc_seed"])
N = ext["mc_draws"]
tot = np.zeros(N)
mean_sum, var_sum = 0.0, 0.0
for k, (est, dist, s, _) in bu.items():
    sd = s * est
    if dist == "normal":
        x = rng.normal(est, sd, N); mu_k = est
    elif dist == "lognormal":     # median at estimate, std = s*est
        # solve sd^2 = est^2 * (e^{q} - 1) e^{q},  q = sigma_ln^2
        q = math.log((1 + math.sqrt(1 + 4 * s * s)) / 2)
        sl = math.sqrt(q)
        x = est * np.exp(rng.normal(0, sl, N)); mu_k = est * math.exp(q / 2)
        sd = est * math.sqrt((math.exp(q) - 1) * math.exp(q))
    elif dist == "triangular":
        h = s * math.sqrt(6) * est
        x = rng.triangular(est - h, est, est + h, N); mu_k = est
    elif dist == "uniform":
        h = s * math.sqrt(3) * est
        x = rng.uniform(est - h, est + h, N); mu_k = est
    tot += x
    mean_sum += mu_k
    var_sum += sd * sd
p50, p70, p80 = np.percentile(tot, [50, 70, 80])
pt = float((tot <= total_bu).mean() * 100)
sig = math.sqrt(var_sum)
print(f"  Monte Carlo ({N} draws, independent elements): P50 {p50:.0f}, P70 {p70:.0f}, P80 {p80:.0f} kCAD;"
      f" point estimate {total_bu:.0f} at P{pt:.0f}; P80/P50 = {p80/p50:.3f}")
print(f"  check (moments, normal approx.): mean {mean_sum:.0f}, sigma {sig:.0f} -> P50~{mean_sum:.0f},"
      f" P80~{mean_sum + 0.8416*sig:.0f} kCAD")
out["H4"] = dict(cer_total=cer_total, bu_same_lines=cer_hw_cmp, cer_ratio=cer_total / cer_hw_cmp,
                 hw=hw, total=total_bu, p50=float(p50), p70=float(p70), p80=float(p80),
                 point_percentile=pt, mom_mean=mean_sum, mom_sigma=sig)

# --------------------------------------------------------------------------- H5 EVM
section("H5  Earned value status (teaching data set)")
e = ext["evm"]
bac = sum(bu[k][0] for k in e["bac_lines"])
pv, ev, ac = bac * e["pv_frac"], bac * e["ev_frac"], bac * e["ac_frac"]
cpi, spi = ev / ac, ev / pv
eac1 = bac / cpi
eac2 = ac + (bac - ev)
eac3 = ac + (bac - ev) / (cpi * spi)
tcpi = (bac - ev) / (bac - ac)
print(f"  BAC {bac:.0f} kCAD; month {e['status_month']}: PV {pv:.0f}, EV {ev:.0f}, AC {ac:.0f}")
print(f"  CV {ev-ac:+.0f}, SV {ev-pv:+.0f}; CPI {cpi:.3f}, SPI {spi:.3f}")
print(f"  EAC = BAC/CPI {eac1:.0f}; AC+(BAC-EV) {eac2:.0f}; AC+(BAC-EV)/(CPI*SPI) {eac3:.0f}; TCPI(BAC) {tcpi:.3f}")
# check: BAC/CPI == AC + (BAC-EV)/CPI identically
chk = ac + (bac - ev) / cpi
print(f"  check: AC + (BAC-EV)/CPI = {chk:.0f} (must equal BAC/CPI); time-based EAC(t) = {e['duration_months']}/SPI = {e['duration_months']/spi:.1f} months")
out["H5"] = dict(bac=bac, pv=pv, ev=ev, ac=ac, cpi=cpi, spi=spi, eac_cpi=eac1, eac_budget=eac2,
                 eac_composite=eac3, tcpi=tcpi, eac_months=e["duration_months"] / spi)

# --------------------------------------------------------------------------- H6 schedule
section("H6  Review schedule back-planned to T0 (orbit.yaml t0_epoch)")
ms = {k: (v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))) for k, v in ext["milestones"].items()}
t0_cfg = dt.date.fromisoformat(orbit["t0_epoch"][:10])
assert ms["T0"] == t0_cfg, "T0 must equal orbit.yaml t0_epoch"
keys = list(ms)
prev = None
for k in keys:
    if prev:
        assert ms[k] >= ms[prev], f"{k} before {prev}"
        print(f"  {prev:>9} -> {k:<4} {(ms[k]-ms[prev]).days:4d} d  ({(ms[k]-ms[prev]).days/30.44:4.1f} months)")
    prev = k
bd = (ms["T0"] - ms["KO_phaseB"]).days / 30.44
print(f"  Phase B kick-off to T0: {bd:.1f} months; T0 to ELR: {(ms['ELR']-ms['T0']).days/365.25:.2f} years")
out["H6"] = dict(kickoff_to_t0_months=bd, t0_to_elr_years=(ms["ELR"] - ms["T0"]).days / 365.25)

ap = argparse.ArgumentParser()
ap.add_argument("--json")
args = ap.parse_args()
if args.json:
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, default=float)
print("\ndone")
