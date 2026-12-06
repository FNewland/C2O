#!/usr/bin/env python3
"""D2 Chapter 6 — configuration management: impact of the five real EOSAT-1 configuration
rulings (EOSAT1_EXTENSIONS.md X-10), replayed as engineering change requests in the order
D2 dates them (analysis/EXTENSIONS_ch06.md), plus the status-accounting audit (6B), the
request for deviation on the launch mass (6C) and a baseline manifest of the configuration (6D).

Every "before" value is taken from the comment in the configuration file that records the
ruling; every "after" value is the live key. Budgets recomputed after each change:
  delta-V required (EOSAT-1 rule: +5 % Phase C, +10 % ops reserve) and margin,
  orbit-average nominal-imaging load and margin against EOL capability,
  imager GSD and swath, image dump time, natural decay lifetime (from prop.yaml figures).

Usage: python3 ch06_change_impact.py     (stdlib + PyYAML)
"""
import hashlib
import json
import math
import pathlib
import re

import yaml

HERE = pathlib.Path(__file__).resolve().parent
import sys as _sys  # noqa: E402
_sys.path.insert(0, str(HERE))
from _former_prop import (FORMER_PROP, FORMER_ISP_MEAN_S, FORMER_DV_LINES,  # noqa: E402
                          FORMER_MODULE_DRY_KG)
ROOT = HERE.parents[2]
CFG = ROOT / "sim" / "configs" / "eosat1"
O1N = ROOT / "books" / "O1-spacecraft-mission-operations" / "numbers.json"
G0 = 9.80665
MU = 398600.4418
RE = 6378.137


def load(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


prop = load(CFG / "subsystems" / "prop.yaml")
eps = load(CFG / "subsystems" / "eps.yaml")
pay = load(CFG / "subsystems" / "payload.yaml")
tcs = load(CFG / "subsystems" / "tcs.yaml")
ext = load(HERE / "d2_extensions.yaml")
o1 = json.load(open(O1N, encoding="utf-8"))
out = {}


def hdr(t):
    print("\n" + "=" * 76 + "\n" + t + "\n" + "=" * 76)


# ---------------------------------------------------------------- shared models
# States S0-S5 were decided while EOSAT-1 carried the LMP-103S module: they run on its values
# (_former_prop.py). S6 is ECR-006, the iodine thruster of prop.yaml (live).
dry, mp_former = prop["sc_dry_mass_kg"], FORMER_PROP["propellant_mass_kg"]
isp = FORMER_ISP_MEAN_S
cap = isp * G0 * math.log((dry + mp_former) / dry)
mp = prop["propellant_mass_kg"]
cap_i = prop["isp_s"] * G0 * math.log((dry + mp) / dry)
pol = ext["eosat_policy"]


def required(det):
    """EOSAT-1 rule from prop.yaml: +5 % Phase C margin then +10 % ops reserve."""
    return det * (1 + pol["phase_c_margin_pct"] / 100) * (1 + pol["ops_reserve_pct"] / 100)


def vis_viva_dv(h1, hp):
    r1, rp = RE + h1, RE + hp
    return 1000 * (math.sqrt(MU / r1) - math.sqrt(MU * (2 / r1 - 2 / (r1 + rp))))


def gsd_swath(h_km, npx, pitch_um, f_mm):
    gsd = h_km * 1e3 * pitch_um * 1e-6 / (f_mm * 1e-3)
    sw = 2 * h_km * (npx * pitch_um * 1e-3 / 2) / f_mm
    return gsd, sw


# power: as-built generation at worst beta and nominal-imaging load (O1 numbers.json)
prof = {}
for r in o1["rows"]:
    if r["group"] == "Power profiles" and str(r["value"]).startswith("gen"):
        v = r["value"].replace("gen ", "").replace("load ", "").replace("margin ", "").split(" / ")
        prof[r["name"].split(" — ")[0] + "|" + r["name"].split("(")[1][:7]] = [float(x) for x in v]
gen, load_now = prof["nominal_imaging|day 345"][0], prof["nominal_imaging|day 345"][1]
period_s = 94.49 * 60                       # O1 log, orbital period
cooler_on_s = 1600.0 - 300.0                # power_budget.py nominal_imaging: 300 < t_orb < 1600 s
cooler_duty = cooler_on_s / period_s

# ---------------------------------------------------------------- the five changes
hdr("Replay of the five configuration rulings as ECRs")
dv = FORMER_DV_LINES
det_other = dv["calculated"]["sma_ltan_biasing"] + dv["calculated"]["cam_6_events"] + \
    dv["calculated"]["commissioning_cal"] + dv["orbit_maintenance"]["eccentricity_control"]
drag_513 = dv["orbit_maintenance"]["drag_makeup_2yr"]
drag_450 = 42.6                              # prop.yaml: "was 42.6 m/s, computed at 450 km"
disp = dv["calculated"]["disposal_513_to_390"]
# check of the 513 km drag line from the prop.yaml inputs
rho, v, B = 6.45e-13, 7605.0, 77.9
aD = rho * v ** 2 / (2 * B)
drag_check = 2 * 2 * aD / v * 0 + aD * 2 * 365.25 * 86400   # m/s over 2 years
print(f"  drag check: a_D = {aD:.3e} m/s2 -> {drag_check:.1f} m/s over 2 yr (config 15.1)")
v513 = math.sqrt(MU / (RE + 513)) * 1000
print(f"  circular speed at 513 km {v513:.0f} m/s (config uses 7605)")
disp_check = vis_viva_dv(513, 390)
print(f"  disposal vis-viva 513 -> 390 km perigee: {disp_check:.2f} m/s (config 34.3)")
B_check = dry / (2.2 * 0.07)
print(f"  ballistic coefficient check m/(Cd A) = 12.0/(2.2 x 0.07) = {B_check:.1f} kg/m2")

OBC_OLD, OBC_NEW = 15.0, eps["obc_power_w"]
COOL_OLD, COOL_NEW = 10.0, eps["fpa_cooler_power_w"]
d_obc = OBC_NEW - OBC_OLD
d_cool = (COOL_NEW - COOL_OLD) * cooler_duty
print(f"  cooler duty in nominal_imaging {cooler_on_s:.0f}/{period_s:.0f} s = {cooler_duty:.4f};"
      f" 5 W under-billing = {5*cooler_duty:.2f} W orbit average")

# imager: old 5000 px x 20 urad IFOV (payload.yaml ruling note), image 800 MB (defect #82)
gsd_old, sw_old = 20e-6 * 450e3, 20e-6 * 5000 * 450.0
gsd_450, sw_450 = gsd_swath(450.0, pay["pixels_across_track"], pay["pixel_pitch_um"], pay["focal_length_mm"])
gsd_513, sw_513 = gsd_swath(513.0, pay["pixels_across_track"], pay["pixel_pitch_um"], pay["focal_length_mm"])
img_old_s = 800e6 * 8 / 128000
img_new_s = pay["image_size_mb"] * 1048576 * 8 / 128000

states = []


def state(name, date, h, disposal, obc, cooler, imager, iodine=False):
    drag = drag_450 if h == 450 else drag_513
    det = drag + det_other + (disp if disposal else 0.0)
    c = cap
    if iodine:                               # ECR-006: low-thrust lines of prop.yaml, Isp 1165 s
        det = sum(ext["dv_lines"]["calculated"].values()) + sum(ext["dv_lines"]["orbit_maintenance"].values())
        c = cap_i
    req = required(det)
    load_w = load_now + (obc - OBC_NEW) + (cooler - COOL_NEW) * cooler_duty
    pm = 100 * (gen - load_w) / gen
    if imager == "old":
        gsd, sw, tdump = gsd_old, sw_old, img_old_s
    else:
        gsd, sw = (gsd_450, sw_450) if h == 450 else (gsd_513, sw_513)
        tdump = img_new_s
    life = (1.7, 4.8) if h == 450 else ((1.5, 4.2) if disposal else (5.0, 14.2))
    s = dict(name=name, date=date, h=h, det=det, req=req, cap=c, dv_margin=c - req,
             dv_margin_pct=100 * (c - req) / req, load=load_w, p_margin=pm, gsd=gsd, swath=sw,
             tdump=tdump, life_mean=life[0], life_min=life[1], eol_ok=life[1] < 5.0)
    states.append(s)
    print(f"  {name:34s} {date}  h {h} km  dV req {req:5.2f} margin {c-req:+6.1f} m/s"
          f" ({s['dv_margin_pct']:+5.1f} %) | load {load_w:5.2f} W margin {pm:4.1f} %"
          f" | GSD {gsd:4.1f} m swath {sw:5.1f} km | dump {tdump:8.1f} s | life {life[0]}/{life[1]} yr")
    return s


print(f"  capability (mean Isp {isp} s) {cap:.2f} m/s; generation {gen} W (worst beta, EOL)")
state("S0 SRR functional baseline", "2024-03-18", 450, False, OBC_OLD, COOL_OLD, "old")
state("S1 after ECR-001 imager re-rule", "2024-05-06", 450, False, OBC_OLD, COOL_OLD, "new")
state("S2 after ECR-002 orbit 450->513", "2024-06-24", 513, False, OBC_OLD, COOL_OLD, "new")
state("S3 after ECR-003 OBC 15->6 W", "2024-09-09", 513, False, OBC_NEW, COOL_OLD, "new")
state("S4 after DCR-004 cooler 10->15 W", "2025-02-24", 513, False, OBC_NEW, COOL_NEW, "new")
state("S5 after ECR-005 disposal burn", "2025-04-28", 513, True, OBC_NEW, COOL_NEW, "new")
state("S6 after ECR-006 iodine thruster", "2025-06-23", 513, True, OBC_NEW, COOL_NEW, "new", iodine=True)
# checks: S5 reproduces the former module's H3 (64.1 / +2.8 m/s); S6 the live H3 and H2
s5f = states[5]
assert abs(s5f["req"] - 64.1) < 0.05 and abs(s5f["dv_margin"] - 2.8) < 0.05
fin = states[-1]
base = json.load(open(HERE / "baseline_results.json", encoding="utf-8"))
assert abs(fin["req"] - base["H3"]["req_eosat"]) < 1e-9 and abs(fin["cap"] - base["H3"]["capability"]) < 1e-9
assert abs(fin["load"] - load_now) < 1e-9
assert abs(fin["p_margin"] - 41.2) < 0.05
print(f"  check: S5 reproduces the former H3 (64.1 m/s req, +2.8 m/s); S6 the live H3"
      f" ({fin['req']:.2f} m/s req, {fin['dv_margin']:+.1f} m/s) and H2 (41.2 %)")
# check of the ECR-003 line: the 9 W reduction is the always-on line, so the margin change is 9/gen
print(f"  check: ECR-003 margin change {states[3]['p_margin']-states[2]['p_margin']:.1f} points"
      f" = 9 W / {gen} W x 100 = {900/gen:.1f}")
print(f"  DCR-004 margin change {states[4]['p_margin']-states[3]['p_margin']:.2f} points;"
      f" ECR-002 drag removed {drag_450-drag_513:.1f} m/s; dV margin ratio S2/S1 {states[2]['dv_margin']/states[1]['dv_margin']:.2f}")
out["states"] = states
out["inputs"] = dict(cap=cap, gen=gen, cooler_duty=cooler_duty, drag_check=drag_check,
                     disp_check=disp_check, B_check=B_check, d_cool=d_cool, img_old_s=img_old_s,
                     img_new_s=img_new_s, gsd_old=gsd_old, sw_old=sw_old)

# delta-V impact of ECR-005 alone and of the missed coupling
hdr("Impact analysis of ECR-002 and ECR-005")
s2, s5 = states[2], states[5]
print(f"  ECR-002 alone: dV margin {states[1]['dv_margin']:+.1f} -> {s2['dv_margin']:+.1f} m/s;"
      f" natural life at solar min 4.8 -> 14.2 yr (SR-EOL-001 < 5 yr now violated)")
print(f"  ECR-005: +{disp} m/s deterministic -> required +{s5['req']-s2['req']:.1f} m/s;"
      f" margin {s2['dv_margin']:+.1f} -> {s5['dv_margin']:+.1f} m/s")
# propellant split of the former module (prop.yaml blowdown model): active 0.145, disposal 0.211, left 0.044 kg
pr = dict(active=0.145, disposal=0.211, left=0.044)
print(f"  former propellant (blowdown model): active {pr['active']} + disposal {pr['disposal']}"
      f" + left {pr['left']} = {sum(pr.values()):.3f} kg (load {mp_former})")
assert abs(sum(pr.values()) - mp_former) < 1e-9
out["prop_split"] = pr
# ECR-006: iodine per 20-min arc, all causes, 213 mg (simulator, design note 11.1); starts per line
s6 = states[6]
F = prop["thrust_n"]
dv_arc = F / (dry + mp) * ext["iodine"]["arc_s"]
L = ext["dv_lines"]
act = sum(L["calculated"].values()) + sum(L["orbit_maintenance"].values()) - L["calculated"]["disposal_513_to_390"]
arcs_act = act / dv_arc
arcs_disp = L["calculated"]["disposal_513_to_390"] / dv_arc
g_arc = 0.213
pri = dict(active=arcs_act * g_arc / 1000, disposal=arcs_disp * g_arc / 1000,
           residual=prop["residual_propellant_kg"])
pri["left"] = mp - sum(pri.values())
print(f"  ECR-006: dV required {s5f['req']:.2f} -> {s6['req']:.2f} m/s (arc losses), capability {cap:.1f} -> {cap_i:.1f} m/s,"
      f" margin {s5f['dv_margin']:+.1f} -> {s6['dv_margin']:+.1f} m/s")
print(f"  iodine at 213 mg per arc: active {arcs_act:.0f} arcs {1000*pri['active']:.1f} g + disposal {arcs_disp:.0f} arcs"
      f" {1000*pri['disposal']:.1f} g + residual {1000*pri['residual']:.0f} g -> left {1000*pri['left']:.1f} g of {1000*mp:.0f} g")
out["prop_split_iodine"] = dict(pri, arcs_active=arcs_act, arcs_disposal=arcs_disp, g_per_arc=g_arc)

# ---------------------------------------------------------------- 6B status accounting
hdr("6B  Status-accounting audit of the mass baseline")
nodes = {n["name"]: n for n in tcs["network"]["nodes"]}
m = {k: nodes[k]["mass_kg"] for k in ("structure", "obc", "ttc", "payload", "aocs")}
m["panels"] = sum(nodes[k]["mass_kg"] for k in ("panel_px", "panel_mx", "panel_py", "panel_my",
                                                 "panel_pz", "panel_mz"))
m["wings"] = nodes["wing_py"]["mass_kg"] + nodes["wing_my"]["mass_kg"]
m["battery"] = (nodes["battery"]["capacitance_j_per_k"] - 0.1 * 896) / 900 + 0.1  # 0.5 kg cells + 0.1 kg Al
m["prop"] = ext["prop_unit_wet_mass_kg"] - mp        # iodine unit: 1.2 kg wet less 0.378 kg iodine
m_prop_tcs = (nodes["prop"]["capacitance_j_per_k"] + nodes["thruster"]["capacitance_j_per_k"] - mp * 145) / 896
tot = sum(m.values())
gap = dry - tot
gap_former = gap + m["prop"] - FORMER_MODULE_DRY_KG
print(f"  propulsion unit {m['prop']:.3f} kg (tcs.yaml capacitances give {m_prop_tcs:.3f} kg);"
      f" former module {FORMER_MODULE_DRY_KG:.3f} kg -> former gap {gap_former:.3f} kg")
for k, val in m.items():
    print(f"  {k:10s} {val:6.3f} kg")
print(f"  sum {tot:.3f} kg vs dry {dry} kg -> unallocated {gap:.3f} kg ({100*gap/dry:.1f} %)")
# independent check: the tcs.yaml structure comment claims structure is the remainder
print(f"  check: a structure node equal to the remainder would be {nodes['structure']['mass_kg']+gap:.2f} kg")
out["6B"] = dict(nodes=m, sum=tot, gap=gap, gap_pct=100 * gap / dry, gap_former=gap_former,
                 prop_tcs=m_prop_tcs, saving=FORMER_MODULE_DRY_KG - m["prop"],
                 structure_if_remainder=nodes["structure"]["mass_kg"] + gap)

# ---------------------------------------------------------------- 6C RFD
hdr("6C  Request for deviation on SR-MASS-001")
wet = dry + mp
print(f"  wet {wet:.2f} kg vs SR-MASS-001 12.00 kg: excess {wet-12.0:.2f} kg ({100*(wet-12.0)/12.0:.1f} %)")
out["6C"] = dict(wet=wet, excess=wet - 12.0, pct=100 * (wet - 12.0) / 12.0)

# ---------------------------------------------------------------- 6D manifest
hdr("6D  Baseline manifest of the configuration (status-accounting record)")
files = sorted([*(CFG / "subsystems").glob("*.yaml"), CFG / "orbit.yaml", CFG / "mission.yaml",
                CFG / "simulation.yaml"])
h = hashlib.sha256()
rulings = 0
for p in files:
    data = p.read_bytes()
    h.update(p.name.encode() + b"\0" + hashlib.sha256(data).digest())
    rulings += len(re.findall(rb"(?i)\bruling", data))
all_yaml = list(CFG.rglob("*.yaml"))
digest = h.hexdigest()
print(f"  {len(files)} controlled files (subsystems/*.yaml + orbit, mission, simulation);"
      f" digest {digest[:12]}; {len(all_yaml)} YAML files in the whole tree;"
      f" {rulings} occurrences of 'ruling' in the controlled files")
out["6D"] = dict(nfiles=len(files), digest=digest, nyaml=len(all_yaml), rulings=rulings)

# ----------------------------------------------------------------- problems
hdr("Problem answers")
pa = {}
# P2: imager +0.2 kg at CDR: payload category C (10 %) at CDR, system 5 %
cdr_wet = base["H1"]["phases"][2]["wet"]            # 00_baseline_check.py H1 Phase C
d_wet = 0.2 * 1.10 * 1.05
pa["P2"] = dict(d_wet=d_wet, wet=cdr_wet + d_wet, margin_pct=100 * (12.0 - cdr_wet - d_wet) / 12.0)
print(f"  P2 +0.2 kg imager at CDR: wet +{d_wet:.3f} kg -> {cdr_wet+d_wet:.3f} kg; margin vs 12.00 "
      f"{pa['P2']['margin_pct']:+.1f} % (was {100*(12.0-cdr_wet)/12.0:+.1f} %)")
meas = dict(structure=3.31, panels=1.52, wings=2.12, obc=0.36, battery=0.59, ttc=0.31, payload=1.14,
            aocs=0.93, prop=0.84, itemised_former_unallocated=0.52)
tot_meas = sum(meas.values())
weighed = 11.74
pa["P7"] = dict(sum=tot_meas, weighed=weighed, residual=weighed - tot_meas)
print(f"  P7 measured items sum {tot_meas:.2f} kg vs weighed dry {weighed} kg -> unexplained {weighed-tot_meas:.2f} kg")
out["problems"] = pa

with open(HERE / "ch06_results.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=1, default=str)
print("\nwrote ch06_results.json")
