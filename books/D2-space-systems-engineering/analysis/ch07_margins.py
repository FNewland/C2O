#!/usr/bin/env python3
"""D2 Chapter 7 — technical budgets and margins through the lifecycle.

Worked examples 7A (mass budget SRR/PDR/CDR/AR), 7B (power), 7C (delta-V under two
policies), 7D (margin history), and section 7.6 (data, link, pointing in brief).
Reads sim/configs/eosat1, O1 numbers.json, analysis/d2_extensions.yaml and
analysis/ch06_results.json (the ECR replay); cross-checks every headline against
analysis/baseline_results.json (00_baseline_check.py).

Usage: python3 ch07_margins.py   (run ch06_change_impact.py first)
"""
import json
import sys as _sys
from pathlib import Path as _P
_sys.path.insert(0, str(_P(__file__).resolve().parent))
from _former_prop import FORMER_PROP, FORMER_ISP_MEAN_S, FORMER_DV_LINES, FORMER_CAP_BLOWDOWN  # noqa: E402
import math
import pathlib

import yaml

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CFG = ROOT / "sim" / "configs" / "eosat1"
O1N = ROOT / "books" / "O1-spacecraft-mission-operations" / "numbers.json"
G0 = 9.80665
MU = 398600.4418
RE = 6378.137


def load(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


ext = load(HERE / "d2_extensions.yaml")
tcs = load(CFG / "subsystems" / "tcs.yaml")
prop = load(CFG / "subsystems" / "prop.yaml")
eps = load(CFG / "subsystems" / "eps.yaml")
aocs = load(CFG / "subsystems" / "aocs.yaml")
pay = load(CFG / "subsystems" / "payload.yaml")
ttc = load(CFG / "subsystems" / "ttc.yaml")
o1 = json.load(open(O1N, encoding="utf-8"))
base = json.load(open(HERE / "baseline_results.json", encoding="utf-8"))
ch06 = json.load(open(HERE / "ch06_results.json", encoding="utf-8"))
out = {}


def hdr(t):
    print("\n" + "=" * 76 + "\n" + t + "\n" + "=" * 76)


# ----------------------------------------------------------------- 7A mass
hdr("7A  Mass budget by review (ECSS-E-ST-10C Annex I layout)")
nodes = {n["name"]: n for n in tcs["network"]["nodes"]}
cbe = {
    "structure": nodes["structure"]["mass_kg"],
    "panels": sum(nodes[k]["mass_kg"] for k in ("panel_px", "panel_mx", "panel_py", "panel_my",
                                                 "panel_pz", "panel_mz")),
    "wings": nodes["wing_py"]["mass_kg"] + nodes["wing_my"]["mass_kg"],
    "obc": nodes["obc"]["mass_kg"],
    "battery": 0.6,
    "ttc": nodes["ttc"]["mass_kg"],
    "payload": nodes["payload"]["mass_kg"],
    "aocs": nodes["aocs"]["mass_kg"],
    "prop": ext["prop_unit_wet_mass_kg"] - prop["propellant_mass_kg"],   # iodine unit, 1.2 kg wet
}
dry = prop["sc_dry_mass_kg"]
mp = prop["propellant_mass_kg"]
cbe["unallocated"] = dry - sum(cbe.values())
cats = {it["node"]: it["cat"] for it in ext["mass_items"]}
cats["unallocated"] = ext["unallocated_category"]
mat = ext["maturity_margin_pct"]
sysm = ext["system_margin_pct"]
resid = ext["propellant_residual_pct"] / 100
ALLOC = ext["cds_6u_typical_max_kg"]
REVIEWS = [("SRR", "A", 0), ("PDR", "B", 0), ("CDR", "C", 1), ("AR", "D", None)]
rows = []
item_table = {}
for rev, ph, idx in REVIEWS:
    if idx is None:
        mev_items = dict(cbe)                       # measured: CBE = measured, no maturity margin
    else:
        mev_items = {k: v * (1 + mat[cats[k][idx]] / 100) for k, v in cbe.items()}
    item_table[rev] = mev_items
    mev = sum(mev_items.values())
    sys_kg = mev * sysm[ph] / 100
    dry_tot = mev + sys_kg
    prop_tot = mp * (1 + resid)
    wet = dry_tot + prop_tot
    marg = ALLOC - wet
    rows.append(dict(review=rev, phase=ph, cbe=dry, mev=mev, mat_kg=mev - dry, sys_pct=sysm[ph],
                     sys_kg=sys_kg, dry_tot=dry_tot, prop=prop_tot, wet=wet, margin_kg=marg,
                     margin_pct=100 * marg / ALLOC, mev_wet=mev + prop_tot,
                     need=wet, allowance_pct=100 * (dry_tot / dry - 1)))
    print(f"  {rev:3s} (Phase {ph}): CBE {dry:.2f}  maturity +{mev-dry:.3f}  MEV {mev:.3f}  "
          f"system {sysm[ph]:2d}% +{sys_kg:.3f}  dry {dry_tot:.3f}  prop {prop_tot:.3f}  wet {wet:.3f}"
          f"  margin vs {ALLOC} kg {marg:+.3f} kg ({100*marg/ALLOC:+.1f} %)")
for r, b in zip(rows, base["H1"]["phases"]):
    assert abs(r["wet"] - b["wet"]) < 1e-9, "disagrees with 00_baseline_check.py"
print("  check: wet masses equal 00_baseline_check.py H1 for all four phases")
# per-item table SRR/CDR
for k in cbe:
    print(f"    {k:12s} CBE {cbe[k]:.3f}  cat {cats[k][0]}/{cats[k][1]}  "
          f"MEV(A/B) {item_table['PDR'][k]:.3f}  MEV(C) {item_table['CDR'][k]:.3f}")
# limiting cases
allA = dry * 1.05 * 1.20 + mp * (1 + resid)
allD = dry * 1.20 * 1.20 + mp * (1 + resid)
print(f"  limiting cases Phase A: all-A {allA:.3f} kg, all-D {allD:.3f} kg (EOSAT-1 {rows[0]['wet']:.3f})")
# allocation that gives +10 % at CDR (margin defined against allocation)
alloc10 = rows[2]["wet"] / 0.90
print(f"  allocation for +10 % margin at CDR: {alloc10:.2f} kg")
# all-C case at PDR (problem 1)
allC_pdr = dry * 1.10 * 1.10 + mp * (1 + resid)
print(f"  all-C at PDR: wet {allC_pdr:.3f} kg, margin vs 12.00 {100*(ALLOC-allC_pdr)/ALLOC:+.1f} %")
# compound envelope per phase: (1+m)(1+s)-1 for categories A..D
env = {}
for ph in ("A", "B", "C", "D"):
    env[ph] = {c: 100 * ((1 + mat[c] / 100) * (1 + sysm[ph] / 100) - 1) for c in ("A", "C", "D")}
    print(f"  compound allowance Phase {ph}: cat A {env[ph]['A']:.1f} %, C {env[ph]['C']:.1f} %,"
          f" D {env[ph]['D']:.1f} %; EOSAT-1 mix {rows[['A','B','C','D'].index(ph)]['allowance_pct']:.1f} %")
print(f"  EOSAT-1 mix minus all-C at PDR: {rows[1]['wet']-allC_pdr:.3f} kg")
out["7A"] = dict(rows=rows, cbe=cbe, cats=cats, item_table=item_table, allA=allA, allD=allD,
                 alloc10=alloc10, allC_pdr=allC_pdr, env=env)

# ----------------------------------------------------------------- 7B power
hdr("7B  Power budget at EOL")
prof = {}
for r in o1["rows"]:
    if r["group"] == "Power profiles" and str(r["value"]).startswith("gen"):
        v = r["value"].replace("gen ", "").replace("load ", "").replace("margin ", "").split(" / ")
        prof[r["name"]] = [float(x) for x in v]
W = "worst-beta (day 345, β=-31.2°)"
X = "max-eclipse (day 95, β=-20.8°)"
gen, ld = prof[f"nominal_imaging — {W}"][:2]
m_cap = 100 * (gen - ld) / gen
m_load = 100 * (gen - ld) / ld
print(f"  nominal imaging worst beta: gen {gen} W, load {ld} W -> {m_cap:.1f} % of capability,"
      f" {m_load:.1f} % over load (ratio {gen/ld:.2f})")
gsfc = ext["gsfc_power_margin_pct"]
for ph, t in gsfc.items():
    print(f"    GSFC {ph:4s} > {t} %: {'met' if m_cap > t else 'NOT met'}")
esa_req = ld * 1.10 * 1.20
print(f"  ESA rule: load x 1.10 x 1.20 = {esa_req:.1f} W required vs {gen} W")
gx, lx = prof[f"nominal_imaging — {X}"][:2]
mx = 100 * (gx - lx) / gx
print(f"  max-eclipse beta: gen {gx} W, load {lx} W -> {mx:.1f} %")
gc, lc = prof[f"imaging_continuous — {W}"][:2]
mc = 100 * (gc - lc) / gc
print(f"  continuous imaging worst beta: gen {gc}, load {lc} -> {mc:.1f} %")
gn, ln = prof[f"nominal — {W}"][:2]
duty110 = (gen / 1.10 - ln) / (lc - ln)
duty100 = (gen - ln) / (lc - ln)
print(f"  sustainable imaging duty (linear between nominal {ln} W and continuous {lc} W):"
      f" {100*duty110:.1f} % at ratio 1.10, {100*duty100:.1f} % break-even (O1 log: 77.9 %)")
# analytic lower bound: wings only
al = eps["array_losses"]
K_bol = 1361 * eps["cell_efficiency"] * al["inherent_degradation"] * \
    (1 + al["temp_coeff_per_c"] * (al["array_temp_sunlit_c"] - al["temp_ref_c"])) * 0.97 * \
    al["harness_efficiency"]
age = 1 - al["annual_degradation"] * al["design_life_years"]
K_eol = K_bol * age
A_w = eps["solar_panels"]["wing_py_area_m2"] + eps["solar_panels"]["wing_my_area_m2"]
ecl = 0.351
gw = K_eol * A_w * math.cos(math.radians(31.2)) * (1 - ecl)
print(f"  K BOL {K_bol:.1f} W/m2, ageing {age:.4f}, K EOL {K_eol:.1f} W/m2; wings-only lower bound"
      f" {gw:.1f} W (body cells and Earth-facing geometry supply the rest of {gen} W)")
sp = eps["solar_panels"]
body_area = sum(sp[k] for k in ("px_area_m2", "mx_area_m2", "py_area_m2", "my_area_m2", "pz_area_m2", "mz_area_m2"))
print(f"  body-cell area {body_area:.3f} m2; generation not from wings {gen-gw:.1f} W")
out["7B"] = dict(body_area=body_area, gen=gen, load=ld, m_cap=m_cap, m_load=m_load, esa_req=esa_req, gx=gx, lx=lx, mx=mx,
                 gc=gc, lc=lc, mc=mc, ln=ln, duty110=duty110, duty100=duty100, K_bol=K_bol,
                 K_eol=K_eol, gw=gw, gsfc=gsfc)

# ----------------------------------------------------------------- 7C delta-V
hdr("7C  Delta-V under two policies, and the life budget of the iodine thruster")
isp_m = prop["isp_s"]
cap = isp_m * G0 * math.log((dry + mp) / dry)
calc = sum(ext["dv_lines"]["calculated"].values())
maint = sum(ext["dv_lines"]["orbit_maintenance"].values())
det = calc + maint
pol = ext["eosat_policy"]
fac = (1 + pol["phase_c_margin_pct"] / 100) * (1 + pol["ops_reserve_pct"] / 100)
req_e = det * fac
req_esa = calc * 1.05 + maint * 2.0
print(f"  capability: {cap:.1f} m/s (Isp {isp_m:.0f} s, {mp*1000:.0f} g iodine)")
print(f"  lines: calculated {calc:.2f} + maintenance {maint:.2f} = {det:.2f} m/s")
print(f"  EOSAT-1 rule: {req_e:.2f} m/s -> margin {cap-req_e:+.1f} m/s ({100*(cap-req_e)/req_e:+.0f} %)")
print(f"  ESA SRE-PA rule: {calc:.2f}x1.05 + {maint:.2f}x2 = {calc*1.05:.2f} + {maint*2:.2f} = {req_esa:.2f}"
      f" m/s -> margin {cap-req_esa:+.1f} m/s")
# residual: prop.yaml carries 19 g unusable (5 %), more than ESA's 2 %
res_kg = prop["residual_propellant_kg"]
cap_res = isp_m * G0 * math.log((dry + mp) / (dry + res_kg))
print(f"  with the prop.yaml residual of {res_kg*1000:.0f} g unusable ({100*res_kg/mp:.0f} % of the load): capability {cap_res:.1f} m/s")
mp_need = dry * (math.exp(req_e / (isp_m * G0)) - 1)
print(f"  propellant needed for {req_e:.2f} m/s at {isp_m:.0f} s: {mp_need*1000:.1f} g (load {mp*1000:.0f} g)")
drag = ext["dv_lines"]["orbit_maintenance"]["drag_makeup_2yr"]
det15 = det + 0.5 * drag
req15 = det15 * fac
print(f"  drag at 1.5x design: deterministic {det15:.2f}, required {req15:.2f} -> margin {cap-req15:+.1f} m/s")
f0 = 1 + (cap / fac - det) / drag
print(f"  drag factor for zero dV margin (EOSAT-1 rule): {f0:.1f} x design case")
# life budget (design note 5): one start per 20-min arc, constant thrust
io = ext["iodine"]
F = prop["thrust_n"]
m0 = dry + mp
dv_arc = F / m0 * io["arc_s"]
starts = req_e / dv_arc
hours = m0 * req_e / F / 3600
imp = m0 * req_e
L = dict(ext["dv_lines"]["calculated"]); L.update(ext["dv_lines"]["orbit_maintenance"])
st_line = {k: (io["cam_events"] if k == "cam_6_events" else v / dv_arc) for k, v in L.items()}
h_line = {k: m0 * v / F / 3600 for k, v in L.items()}
for k in L:
    print(f"    {k:22s} {L[k]:6.2f} m/s  {st_line[k]:6.1f} starts  {h_line[k]:6.1f} h")
print(f"  starts for the budget {starts:.0f} = {starts/io['qualified_cycles']:.1f} x the {io['qualified_cycles']} qualified;"
      f" life test 1.5 x = {1.5*starts:.0f} cycles")
print(f"  firing time {hours:.0f} h = {100*hours/io['rated_firing_h']:.1f} % of {io['rated_firing_h']} h"
      f" ({hours/io['qualified_h']:.1f} x the {io['qualified_h']} h qualified); impulse {imp:.0f} N s ="
      f" {100*imp/io['rated_impulse_ns']:.1f} % of {io['rated_impulse_ns']} N s")
pw = io["power_arc_profile"]
print(f"  power with one arc per orbit (simulator, note 11.1): {pw['gen_w']} / {pw['load_w']} W = {pw['gen_w']/pw['load_w']:.2f}"
      f" against {io['power_ratio_required']}; margin over the criterion {100*(pw['gen_w']/pw['load_w']/io['power_ratio_required']-1):.1f} %")
# drag factor at which the starts budget, with the 500-start disposal reserve, reaches the life-test-backed 848
st_other = sum(v for k, v in st_line.items() if k not in ("drag_makeup_2yr", "disposal_513_to_390"))
k_starts = (starts - io["reserve"]["starts"] - st_other) / st_line["drag_makeup_2yr"]
print(f"  starts: {st_line['drag_makeup_2yr']:.0f} drag make-up + {st_other:.0f} other active + {io['reserve']['starts']} reserve"
      f" against {starts:.0f} -> drag factor {k_starts:.2f} x design before the reserve is touched")
# disposal reserve policy (prop.yaml): 35.60 x 1.10 rounded up to 40 m/s, 170 h and 500 starts
res = L["disposal_513_to_390"] * 1.10
print(f"  disposal reserve policy: {L['disposal_513_to_390']} x 1.10 = {res:.1f} m/s -> 40 m/s;"
      f" disposal arcs {st_line['disposal_513_to_390']:.0f} x 1.1 = {1.1*st_line['disposal_513_to_390']:.0f} starts against the 500 reserved (S5-DR-15)")
# former module, for comparison (Chapter 3, D2-DR-02 as raised at PDR)
mpf = FORMER_PROP["propellant_mass_kg"]
capf = FORMER_ISP_MEAN_S * G0 * math.log((dry + mpf) / dry)
cf = sum(FORMER_DV_LINES["calculated"].values()); mf = sum(FORMER_DV_LINES["orbit_maintenance"].values())
reqf, reqf_esa = (cf + mf) * fac, cf * 1.05 + mf * 2.0
cap_bol = FORMER_PROP["isp_bol_s"] * G0 * math.log((dry + mpf) / dry)
cap_eol = FORMER_PROP["isp_eol_s"] * G0 * math.log((dry + mpf) / dry)
f0f = 1 + (capf / fac - (cf + mf)) / FORMER_DV_LINES["orbit_maintenance"]["drag_makeup_2yr"]
print(f"  former module: capability {capf:.1f} m/s (BOL {cap_bol:.1f}, EOL {cap_eol:.1f}, blowdown {FORMER_CAP_BLOWDOWN});"
      f" EOSAT-1 rule {reqf:.1f} -> {capf-reqf:+.1f}; ESA {reqf_esa:.1f} -> {capf-reqf_esa:+.1f} m/s; zero margin at {f0f:.2f} x drag")
assert abs(round(capf, 1) - 66.9) < 1e-9 and abs(round(reqf_esa, 1) - 74.0) < 1e-9
out["7C"] = dict(cap=cap, calc=calc, maint=maint, det=det, req_e=req_e, req_esa=req_esa, cap_res=cap_res,
                 mp_need=mp_need, req15=req15, f0=f0, res=res, dv_arc=dv_arc, starts=starts, hours=hours,
                 impulse=imp, starts_line=st_line, hours_line=h_line, k_starts=k_starts,
                 power_ratio=pw["gen_w"] / pw["load_w"],
                 former=dict(cap=capf, req_e=reqf, req_esa=reqf_esa, cap_bol=cap_bol, cap_eol=cap_eol,
                             cap_blow=FORMER_CAP_BLOWDOWN, f0=f0f))

# ----------------------------------------------------------------- 7.6 data, link, pointing
hdr("7.6  Data, link and pointing in brief")
img_b = pay["image_size_mb"] * 1048576 * 8
t1 = img_b / 128000
mean_pass = 7.5 * 60                 # O1 log mean pass 7.5 min
for n in (1, 2):
    print(f"  {n} image(s) at 128 kbit/s: {n*t1:.1f} s = {100*n*t1/mean_pass:.0f} % of a {mean_pass:.0f} s mean pass")
cap_img = pay["total_storage_mb"] / pay["image_size_mb"]
print(f"  store {pay['total_storage_mb']:.0f} MB / {pay['image_size_mb']} MB = {cap_img:.0f} raw images")
# ESA memory margin 50 %: images that may be planned
print(f"  ESA 50 % memory margin: plan at most {cap_img/1.5:.0f} images in store")
link5 = 26.0     # ch05 / link_budget_ladder.py
print(f"  link margin 5 deg HIGH Troll {link5} dB vs 3 dB requirement: {link5-3.0:.1f} dB above")
h = 513.0
sig = 0.020      # aocs NOMINAL pointing sigma (deg), TOOL_MAP / aocs.yaml
disp = h * 1e3 * math.tan(math.radians(sig))
gsd = h * 1e3 * pay["pixel_pitch_um"] * 1e-6 / (pay["focal_length_mm"] * 1e-3)
print(f"  pointing 0.020 deg (1 sigma) -> {disp:.0f} m on ground = {disp/gsd:.1f} pixels; 3 sigma {3*disp:.0f} m;"
      f" swath fraction {100*3*disp/273.5e3:.2f} %")
out["7.6"] = dict(t1=t1, mean_pass=mean_pass, cap_img=cap_img, link5=link5, disp=disp, gsd=gsd,
                  frac2=100 * 2 * t1 / mean_pass, frac1=100 * t1 / mean_pass)

# ----------------------------------------------------------------- 7D history
hdr("7D  Margin history SRR -> AR")
st = {s["name"].split()[0]: s for s in ch06["states"]}
# review snapshots: SRR = S0, PDR = S2 (ECR-001/002 approved before PDR), CDR = S4 (ECR-003 and
# DCR-004 closed in the CDR pack; ECR-005 raised at CDR), QR/AR = S6 (ECR-005 and ECR-006 both
# approved between CDR and QR, so S5 is never the state at a review)
snap = [("SRR", "S0", 0), ("PDR", "S2", 1), ("CDR", "S4", 2), ("QR", "S6", 2), ("AR", "S6", 3)]
hist = []
for rev, sid, mi in snap:
    s = st[sid]
    hist.append(dict(review=rev, state=sid, mass_margin=rows[mi]["margin_pct"],
                     power_margin=s["p_margin"], dv_margin=s["dv_margin"],
                     dv_margin_pct=s["dv_margin_pct"]))
    print(f"  {rev:3s} ({sid}): mass {rows[mi]['margin_pct']:+6.1f} % vs 12.00 kg | power {s['p_margin']:5.1f} %"
          f" | dV {s['dv_margin']:+5.1f} m/s ({s['dv_margin_pct']:+6.1f} %)")
print(f"  between CDR and QR: S5 (ECR-005) {st['S5']['dv_margin']:+.1f} m/s from {st['S5']['date']} to {st['S6']['date']}")
out["7D"] = dict(hist=hist)

# ----------------------------------------------------------------- problems
hdr("Problem answers")
pa = {}
pa["P4"] = dict(cap_res=cap_res, margin=cap_res - req_e)
print(f"  P4 residual: capability {cap_res:.1f} m/s, margin {cap_res-req_e:+.1f} m/s")
pa["P6"] = dict(t2=2 * t1, max_pass=9.5 * 60)
print(f"  P6 two images {2*t1:.1f} s vs max pass {9.5*60:.0f} s (above 10 deg the HIGH rung is allowed only part of it)")
import statistics
mo = [0, 4, 8, 12]
pm = [30.0, 27.0, 24.5, 21.0]
n = len(mo); mx = sum(mo) / n; my = sum(pm) / n
slope = sum((a - mx) * (b - my) for a, b in zip(mo, pm)) / sum((a - mx) ** 2 for a in mo)
icpt = my - slope * mx
m14 = icpt + slope * 14
t10 = (10 - icpt) / slope
pa["P8"] = dict(slope=slope, icpt=icpt, m14=m14, t10=t10)
print(f"  P8 burn rate {slope:.3f} %/month, intercept {icpt:.2f} %, month 14 -> {m14:.1f} %, reaches 10 % at month {t10:.1f}")
out["problems"] = pa

with open(HERE / "ch07_results.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=1)
print("\nwrote ch07_results.json")
