#!/usr/bin/env python3
"""D4 Chapter 15 -- nonconformances, critical items and records: the numbers.

1. EOSAT-1 critical-item list (CIL): the critical items of the Chapter 5 FMECA
   (imported from analysis/ch05_fmeca.py so the two chapters cannot diverge) plus the CIL
   candidates other chapters raise (harness trip coordination, limited-life items), each with
   a close-out route and the review at which it is planned to close; burn-down counts.
2. Limited-life demand on the battery: charge/discharge cycles over the design life, and the
   depth of discharge from O1's power log.
3. Lessons-learned survey statistics (NASA OIG IG-12-012): Wilson 95 % intervals.
4. Battery-heater thermostat NCR arithmetic (tcs.yaml history).
Run:  python3 analysis/ch15_ncr_cil.py [--json]
"""
from __future__ import annotations
import contextlib, io, json, math, sys
from pathlib import Path
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CFG = ROOT / "sim" / "configs" / "eosat1"
sys.dont_write_bytecode = True  # no __pycache__ outside the volume (review 2026-12-03)
sys.path.insert(0, str(HERE))
with contextlib.redirect_stdout(io.StringIO()):
    import ch05_fmeca as fm                                    # noqa: E402

eps = yaml.safe_load((CFG / "subsystems" / "eps.yaml").read_text(encoding="utf-8"))
tcs = yaml.safe_load((CFG / "subsystems" / "tcs.yaml").read_text(encoding="utf-8"))

# ---- 1. CIL
REVIEWS = ["PDR", "CDR", "QR", "AR"]
# close-out route per Chapter 5 critical item: (route, review at which closed)  [ASSUMPTION: plan]
ROUTE = {
    "EPS-01": ("cell screening and pack acceptance test", "QR"),
    "EPS-02": ("cell screening and pack acceptance test; retention rationale (single string)", "QR"),
    "EPS-03": ("limited-life analysis with supplier cycle data; operations margin", "AR"),
    "EPS-04": ("safety verification (Ch. 8): protection test, thermal test", "QR"),
    "TCS-01": ("FDIR heater-off test on the flatsat and in TVAC", "QR"),
    "TCS-02": ("heater continuity and TVAC cold-case test", "QR"),
    "EPS-05": ("retention rationale (single string, supplier heritage)", "AR"),
    "EPS-07": ("design change: fault protection on non-switchable lines", "CDR"),
    "EPS-08": ("deployment tests on the PFM", "QR"),
    "TTC-04": ("deployment tests on the PFM; retention rationale", "QR"),
    "AOCS-01": ("retention rationale (single string) or second magnetometer (Ch. 16)", "AR"),
    "AOCS-02": ("deployment tests on the PFM", "QR"),
    "AOCS-04": ("retention rationale (single unit, three axes)", "AR"),
    "PLD-01": ("retention rationale (payload single string)", "AR"),
    "PLD-02": ("FDIR payload-off test; TVAC", "QR"),
    "PROP-01": ("iodine-loss measurement in the thermal-vacuum test with the reservoir hot and cooling (with S5)", "QR"),
    "PROP-02": ("thermostat and FDIR test of heater-off at reservoir hot; over-temperature limit below the melting point (with S2, S5)", "QR"),
}
EXTRA = [  # CIL candidates raised outside the Chapter 5 FMECA
    dict(id="HAR-01", item="PDM harness", why="Payload overcurrent trip above derated wire current (Ch. 13)",
         route="design change: trip lowered and verified on the EM", closes="CDR", basis="derating"),
    dict(id="LL-01", item="Battery (8S1P)", why="Limited-life item: cycle demand over 3 years",
         route="limited-life analysis against supplier cycle data", closes="AR", basis="limited life"),
    dict(id="LL-02", item="Reaction wheels", why="Limited-life item: bearing wear over 26 298 h",
         route="limited-life analysis; 3-of-4 retention rationale", closes="AR", basis="limited life"),
]
cil = []
for t in fm.crit:
    r, c = ROUTE[t["id"]]
    basis = "SPF" if t["spf"] else ("catastrophic" if t["sev"] == 1 else "CN >= 6")
    cil.append(dict(id=t["id"], item=t["item"], why=t["mode"], sev=t["sev"], route=r, closes=c, basis=basis))
cil += [dict(e, sev=None) for e in EXTRA]
missing = [t["id"] for t in fm.crit if t["id"] not in ROUTE]
open_at = {}
for k, rv in enumerate(REVIEWS):
    closed_by = set(REVIEWS[1:k + 1])          # nothing closes at PDR (preliminary CIL)
    open_at[rv] = sum(1 for x in cil if x["closes"] not in closed_by)
n_spf = sum(1 for t in fm.crit if t["spf"])
n_cat = sum(1 for t in fm.crit if t["sev"] == 1)

# ---- 2. limited life: battery cycles
REV_PER_DAY = 15.24             # O1 NUMBER_LOG: TLE mean motion (orbit.yaml)
life_y = float(eps["array_losses"]["design_life_years"])
cycles = REV_PER_DAY * 365.25 * life_y
MIN_SOC_PCT = 85.3              # O1 NUMBER_LOG, nominal profile, max-eclipse case (EOL)
dod_pct = 100.0 - MIN_SOC_PCT
wheel_hours = life_y * 365.25 * 24

# ---- 3. OIG survey: Wilson intervals
def wilson(k, n, z=1.959964):
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return p, c - h, c + h
oig_use = wilson(16, 28); oig_contrib = wilson(12, 28)

# ---- 4. thermostat NCR
htr = next(h for h in tcs["heaters"] if h["name"] == "battery")
old_on = 1.0; gap_old = 9.0                       # tcs.yaml comment: "ON +1 C sat 9 C below"
coldest_old_model = old_on + gap_old              # coldest reachable battery temperature, old model
fdir_cold = 1.0                                   # fdir.yaml: tcs.temp_battery < 1 -> heater_auto
margin_fdir_below_on = htr["on_temp_c"] - fdir_cold

# ---- problem answers
cycles_5y = REV_PER_DAY * 365.25 * 5
def burndown(items):
    res = {}
    for k, rv in enumerate(REVIEWS):
        cb = set(REVIEWS[1:k + 1]); res[rv] = sum(1 for x in items if x["closes"] not in cb)
    return res
alt = [dict(x, closes="CDR") if x["id"] == "AOCS-01" else x for x in cil]
open_at_mag = burndown(alt)

out = dict(cycles_5y=cycles_5y, open_at_mag=open_at_mag, cil_n=len(cil), cil_ch05=len(fm.crit), cil_extra=len(EXTRA), spf=n_spf, catastrophic=n_cat,
           open_at=open_at, missing_routes=missing, cycles=cycles, dod_pct=dod_pct, wheel_hours=wheel_hours,
           oig_use=oig_use, oig_contrib=oig_contrib, htr_on=htr["on_temp_c"], htr_off=htr["off_temp_c"],
           htr_w=htr["power_w"], coldest_old_model=coldest_old_model, fdir_margin_below_on=margin_fdir_below_on,
           cil=cil)

def main():
    if "--json" in sys.argv:
        print(json.dumps(out, indent=1)); return
    print(f"CIL: {len(cil)} items ({len(fm.crit)} from Ch 5 FMECA, {len(EXTRA)} added); SPF {n_spf}; catastrophic {n_cat}")
    for x in cil:
        print(f"  {x['id']:8s} {x['basis']:13s} closes {x['closes']:4s} {x['item']} -- {x['why']}")
    print(f"open at each review: {open_at}; routes missing: {missing or 'none'}")
    print(f"battery cycles over {life_y} y: {cycles:.0f}; DoD {dod_pct:.1f} %; wheel hours {wheel_hours:.0f}")
    print("OIG LLIS use 16/28 = {:.2f} [{:.2f}, {:.2f}]; contribute 12/28 = {:.2f} [{:.2f}, {:.2f}]".format(*oig_use, *oig_contrib))
    print(f"problems: cycles in 5 y {cycles_5y:.0f}; burn-down with second magnetometer at CDR {open_at_mag}")
    print(f"battery heater ON {htr['on_temp_c']} / OFF {htr['off_temp_c']} C, {htr['power_w']} W; old ON +1 C vs coldest reachable {coldest_old_model} C; FDIR cold rule {margin_fdir_below_on} K below ON")


if __name__ == "__main__":
    main()
