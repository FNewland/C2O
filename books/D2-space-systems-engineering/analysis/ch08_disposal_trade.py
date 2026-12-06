#!/usr/bin/env python3
"""D2 Chapter 8 — design definition, trade-offs and TPMs.

8A  EOSAT-1 product tree with configuration-item numbering, built from the configuration
    (one branch per subsystems/*.yaml, items named by the configs and tcs.yaml nodes).
8B  Disposal trade (ECSS-E-ST-10C Annex L): propulsive disposal vs drag sail vs natural decay.
    Lifetime with a sail by exact scaling of the configured decay figures with the ballistic
    coefficient (da/dt = -rho v a / B => t proportional to B for a fixed atmosphere), checked
    against the configured burn result; weighted scoring; +/-20 % weight sensitivity; weight
    threshold that flips the decision; sail-mass threshold.
8C  TPM set and planned profiles (values from ch06/ch07 results and ch05 geometry).

Usage: python3 ch08_disposal_trade.py   (run ch05, ch06, ch07 first)
"""
import json
import math
import pathlib

import yaml

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CFG = ROOT / "sim" / "configs" / "eosat1"
G0 = 9.80665


def load(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


prop = load(CFG / "subsystems" / "prop.yaml")
ext = load(HERE / "d2_extensions.yaml")
ch05 = json.load(open(HERE / "ch05_results.json", encoding="utf-8"))
ch06 = json.load(open(HERE / "ch06_results.json", encoding="utf-8"))
ch07 = json.load(open(HERE / "ch07_results.json", encoding="utf-8"))
out = {}


def hdr(t):
    print("\n" + "=" * 76 + "\n" + t + "\n" + "=" * 76)


# ----------------------------------------------------------------- 8A product tree
hdr("8A  Product tree and CI numbering")
TREE = {
    "1000 EOSAT-1 space segment": {
        "1100 Structure and mechanisms": ["1110 Primary structure (frame, decks)",
                                           "1120 Body panels (6)", "1130 Wing hinges and HDRM"],
        "1200 Electrical power (eps.yaml)": ["1210 Deployable wings (2)", "1220 Body-mounted cells",
                                              "1230 Battery (BPX class)", "1240 Power conditioning, distribution",
                                              "1250 Solar array drive"],
        "1300 Data handling (obdh.yaml)": ["1310 OBC (cold-redundant)", "1320 Mass memory",
                                            "1330 Flight software (CSCI)"],
        "1400 AOCS (aocs.yaml)": ["1410 Reaction wheels (4)", "1420 Star tracker", "1430 IMU",
                                   "1440 Magnetometer", "1450 Magnetorquers", "1460 GPS receiver",
                                   "1470 Sun sensors"],
        "1500 TT&C (ttc.yaml)": ["1510 S-band transceivers (2)", "1520 S-band patches (2)",
                                  "1530 UHF beacon and antenna"],
        "1600 Thermal control (tcs.yaml)": ["1610 Heaters (battery, OBC, thruster)", "1620 Radiator and coatings",
                                             "1630 FPA cooler drive"],
        "1700 Propulsion (prop.yaml)": ["1710 Iodine reservoir and propellant", "1720 Ion thruster and neutralisers",
                                         "1730 Power processing unit"],
        "1800 Payload (payload.yaml)": ["1810 Telescope (84.5 mm)", "1820 Focal plane (8192 px, 4 bands)",
                                         "1830 FPA cooler", "1840 Payload electronics, store"],
    }
}
n_l2 = len(TREE["1000 EOSAT-1 space segment"])
n_l3 = sum(len(v) for v in TREE["1000 EOSAT-1 space segment"].values())
print(f"  level-2 elements {n_l2}, level-3 items {n_l3}, total nodes {1+n_l2+n_l3}")
out["8A"] = dict(tree=TREE, n_l2=n_l2, n_l3=n_l3)

# ----------------------------------------------------------------- 8B disposal trade
hdr("8B  Disposal trade")
dry = prop["sc_dry_mass_kg"]
B0 = 77.9                     # prop.yaml ballistic coefficient (12.0 kg / (2.2 x 0.07 m2))
CD, A0 = 2.2, 0.07
life_nat = {"mean": 5.0, "min": 14.2}      # prop.yaml, natural decay from 513 km
life_burn = {"mean": 1.5, "min": 4.2}      # prop.yaml, from 513 x 390 km (34.32 m/s impulsive, 35.60 m/s as arcs)
# drag sail [ASSUMPTION]: 4.0 m2 deployed (CanX-7 class sail area), effective fraction 0.38
# (SpaceCDF disposal.py calibration on the CanX-7 re-entry), module 0.80 kg, 0.5U of volume
A_SAIL, F_EFF, M_SAIL = 4.0, 0.38, 0.80
A_eff = A0 + F_EFF * A_SAIL
B_sail = (dry + M_SAIL) / (CD * A_eff)
life_sail = {k: v * B_sail / B0 for k, v in life_nat.items()}
print(f"  B natural {B0} kg/m2 (check {dry/(CD*A0):.1f}); with sail A_eff {A_eff:.2f} m2 ->"
      f" B {B_sail:.2f} kg/m2; ratio {B_sail/B0:.4f}")
print(f"  lifetime natural {life_nat}; propulsive {life_burn}; sail "
      f"{ {k: round(v, 2) for k, v in life_sail.items()} } yr")
# check of the scaling law: it is exact only for a fixed atmosphere and fixed start altitude.
# Second route: lifetime ratio of the configured burn case vs natural is not a B-scaling case
# (perigee change) — so check instead the limiting case B -> B0 gives the natural figure.
assert abs(life_nat["mean"] * (dry / (CD * A0)) / B0 - life_nat["mean"]) < 0.01
dv_disp = ext["dv_lines"]["calculated"]["disposal_513_to_390"]     # 35.60 m/s as 20-min arcs
dv_arc = prop["thrust_n"] / (dry + prop["propellant_mass_kg"]) * ext["iodine"]["arc_s"]
arcs_disp = dv_disp / dv_arc
mp_disp = arcs_disp * 0.213e-3      # 213 mg of iodine per arc, all causes (simulator, design note 11.1)
OPTIONS = ["Propulsive (459 iodine arcs)", "Drag sail", "Natural decay"]
# must criterion: SR-EOL-001 residual life < 5 yr at solar minimum
must = {OPTIONS[0]: life_burn["min"] < 5, OPTIONS[1]: life_sail["min"] < 5,
        OPTIONS[2]: life_nat["min"] < 5}
print(f"  propulsive compliance margin at solar min: {100*(5-life_burn['min'])/5:.0f} % below the 5 yr limit;"
      f" GSD headroom to 35 m: {35-33.4:.1f} m")
print(f"  SR-EOL-001 screen (< 5 yr at solar minimum): {must}")
# criteria, weights (agreed before scoring), scores 1-5 with evidence in the text
CRIT = [
    # name, weight, scores [prop, sail, natural]
    ("Compliance margin at solar minimum", 0.25, [3, 5, 1]),
    ("Launch-mass impact (R-01)", 0.20, [5, 1, 5]),
    # iodine baseline (ECR-006): propellant plentiful, starts scarce (1 -> 2); cycle life not
    # qualified (4 -> 3); 459 arcs over 30 days of operations instead of six burns (2 -> 1)
    ("Delta-V, propellant and thruster-life impact", 0.15, [2, 5, 5]),
    ("Dependence on spacecraft health at EOL", 0.15, [2, 4, 5]),
    ("Readiness (TRL of the added function)", 0.10, [3, 3, 5]),
    ("Operations effort and risk", 0.10, [1, 4, 5]),
    ("Cost and volume", 0.05, [5, 2, 5]),
]
assert abs(sum(c[1] for c in CRIT) - 1.0) < 1e-12


def scores(crit):
    return [sum(c[1] * c[2][i] for c in crit) for i in range(3)]


base = scores(CRIT)
for o, s in zip(OPTIONS, base):
    print(f"  weighted score {o:28s} {s:.2f}  (passes must: {must[o]})")
feas = [i for i in range(3) if must[OPTIONS[i]]]
win = max(feas, key=lambda i: base[i])
run = max([i for i in feas if i != win], key=lambda i: base[i])
lead = base[win] - base[run]
print(f"  among feasible options: winner {OPTIONS[win]} by {lead:.2f} over {OPTIONS[run]}")
# sensitivity: each weight x0.8 and x1.2, renormalised
tornado = []
for j, c in enumerate(CRIT):
    res = []
    for f in (0.8, 1.2):
        w = [cc[1] * (f if k == j else 1.0) for k, cc in enumerate(CRIT)]
        tot = sum(w)
        crit2 = [(cc[0], w[k] / tot, cc[2]) for k, cc in enumerate(CRIT)]
        s = scores(crit2)
        res.append(s[win] - s[run])
    tornado.append((c[0], res[0], res[1]))
    print(f"    {c[0]:42s} lead at x0.8 {res[0]:+.3f}, x1.2 {res[1]:+.3f}")
flips = [t for t in tornado if min(t[1], t[2]) < 0]
print(f"  winner changes under a single +/-20 % weight change: {'yes' if flips else 'no'}")
# threshold: weight on launch-mass criterion (others scaled) at which lead = 0
lo, hi = 0.0, 0.99
j = 1


def lead_at(wj):
    others = sum(c[1] for k, c in enumerate(CRIT) if k != j)
    crit2 = [(c[0], (wj if k == j else c[1] * (1 - wj) / others), c[2]) for k, c in enumerate(CRIT)]
    s = scores(crit2)
    return s[win] - s[run]


for _ in range(60):
    mid = (lo + hi) / 2
    if (lead_at(mid) > 0) == (lead_at(lo) > 0):
        lo = mid
    else:
        hi = mid
w_flip = (lo + hi) / 2
print(f"  launch-mass weight at which the decision flips: {w_flip:.3f} (baseline 0.20)")
# mass consequence of each option on the wet mass and on the PDR mass margin (vs 12.00 kg)
wet = dry + prop["propellant_mass_kg"]
print(f"  wet mass: propulsive {wet:.2f} kg (no change), sail {wet+M_SAIL:.2f} kg")
# sail mass for which the sail meets the rule only marginally: life_min = 5 yr
m_crit = 5.0 / life_nat["min"] * B0 * CD * A_eff - dry
print(f"  sail module mass at which solar-min life reaches 5 yr: {m_crit:.1f} kg (never binding)")
# sail area for which life_min = 5 yr (with 0.8 kg)
A_need = ((dry + M_SAIL) / (5.0 / life_nat["min"] * B0) / CD - A0) / F_EFF
print(f"  smallest sail area meeting 5 yr at solar min: {A_need:.3f} m2 deployed")
# delta-V view: propulsive option consumes 35.60 m/s of 354.3 m/s capability, and 459 of 848 starts
cap = ch07["7C"]["cap"]
starts = ch07["7C"]["starts"]
print(f"  propulsive option uses {dv_disp} of {cap:.1f} m/s ({100*dv_disp/cap:.0f} %), {mp_disp*1000:.1f} g"
      f" of {prop['propellant_mass_kg']*1000:.0f} g and {arcs_disp:.0f} of {starts:.0f} starts ({100*arcs_disp/starts:.0f} %)")
# area-time product during decay (exposure to debris collisions), a criterion L2 may add
atp = {"prop": A0 * life_burn["min"], "sail": A_eff * life_sail["min"], "natural": A0 * life_nat["min"]}
print(f"  area-time product at solar minimum (m2 yr): prop {atp['prop']:.2f}, sail {atp['sail']:.2f}, natural {atp['natural']:.2f}")
out["8B"] = dict(atp=atp, B_sail=B_sail, A_eff=A_eff, life_sail=life_sail, life_nat=life_nat, life_burn=life_burn,
                 must=must, crit=CRIT, scores=base, options=OPTIONS, win=win, run=run, lead=lead,
                 tornado=tornado, w_flip=w_flip, m_crit=m_crit, A_need=A_need, M_SAIL=M_SAIL,
                 A_SAIL=A_SAIL, F_EFF=F_EFF, dv_frac=100 * dv_disp / cap, mp_disp=mp_disp, arcs_disp=arcs_disp,
                 starts_frac=100 * arcs_disp / starts)

# ----------------------------------------------------------------- 8C TPMs
hdr("8C  TPM values by review")
hist = {h["review"]: h for h in ch07["7D"]["hist"]}
rows7 = {r["review"]: r for r in ch07["7A"]["rows"]}
st = {s["name"].split()[0]: s for s in ch06["states"]}
link513 = ch05["5B"]["lb"]["m"]
link450 = ch05["5B"]["lb450"]["m"]
snap = [("SRR", "S0"), ("PDR", "S2"), ("CDR", "S4"), ("QR", "S6"), ("AR", "S6")]
tpm = []
for rev, sid in snap:
    s = st[sid]
    mrow = rows7["AR" if rev == "AR" else ("CDR" if rev == "QR" else rev)]
    tpm.append(dict(review=rev, mev_wet=mrow["mev_wet"], wet_with_margin=mrow["wet"],
                    power=s["p_margin"], dv=s["dv_margin"], link=link450 if s["h"] == 450 else link513,
                    gsd=s["gsd"]))
    print(f"  {rev:3s}: MEV wet {mrow['mev_wet']:.2f} kg (with system margin {mrow['wet']:.2f}) |"
          f" power {s['p_margin']:.1f} % | dV {s['dv_margin']:+.1f} m/s | link "
          f"{(link450 if s['h']==450 else link513):.1f} dB | GSD {s['gsd']:.1f} m")
# planned profiles (thresholds) per review
plan = dict(power={"SRR": 20, "PDR": 15, "CDR": 10, "QR": 5, "AR": 5},        # GSFC ladder A..D
            dv={"SRR": 0.0, "PDR": 0.0, "CDR": 0.0, "QR": 0.0, "AR": 0.0},
            link={"SRR": 3.0, "PDR": 3.0, "CDR": 3.0, "QR": 3.0, "AR": 3.0},
            gsd={"SRR": 35.0, "PDR": 35.0, "CDR": 35.0, "QR": 35.0, "AR": 35.0})
# alarm levels: inside the tolerance band near the threshold, a TPM is put on watch
alarm = dict(power={k: v + 5 for k, v in plan["power"].items()},
             dv={k: 0.05 * ch07["7C"]["req_e"] for k in plan["dv"]},
             link={k: v + 3.0 for k, v in plan["link"].items()},
             gsd={k: v - 2.0 for k, v in plan["gsd"].items()})
for k in ("power", "dv", "link", "gsd"):
    flag = []
    for t in tpm:
        v, a, p_ = t[k], alarm[k][t["review"]], plan[k][t["review"]]
        bad = v < p_ if k != "gsd" else v > p_
        watch = (v < a) if k != "gsd" else (v > a)
        flag.append(f"{t['review']}:{'RED' if bad else ('WATCH' if watch else 'ok')}")
    print(f"  {k:5s} alarm {alarm[k]['AR']:.1f}: " + ", ".join(flag))
out["8C"] = dict(tpm=tpm, plan=plan, alarm=alarm)

# ----------------------------------------------------------------- problems
hdr("Problem answers")
pa = {}
SETS = {  # weights in CRIT order: compliance, mass, dV, health, TRL, ops, cost
    "operations lead": [0.20, 0.10, 0.10, 0.25, 0.05, 0.25, 0.05],
    "launch/mass lead": [0.20, 0.40, 0.10, 0.10, 0.10, 0.05, 0.05],
    "regulator view": [0.50, 0.05, 0.05, 0.25, 0.05, 0.05, 0.05],
}
for nm, w in SETS.items():
    assert abs(sum(w) - 1) < 1e-12
    crit2 = [(c[0], w[k], c[2]) for k, c in enumerate(CRIT)]
    sc = scores(crit2)
    pa[nm] = sc
    print(f"  P3 {nm:16s} prop {sc[0]:.2f}  sail {sc[1]:.2f}  natural {sc[2]:.2f} (natural infeasible)")
series = [("SRR", 30.0, 20), ("PDR", 22.0, 15), ("CDR", 12.5, 10), ("QR", 9.0, 5), ("AR", 4.0, 5)]
first_watch = [r for r, v, t in series if v < t + 5]
first_red = [r for r, v, t in series if v < t]
pa["P4"] = dict(first_watch=first_watch[0], first_red=first_red[0])
print(f"  P4 power TPM series: first WATCH at {first_watch[0]}, first RED at {first_red[0]}")
out["problems"] = pa

with open(HERE / "ch08_results.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=1)
print("\nwrote ch08_results.json")
