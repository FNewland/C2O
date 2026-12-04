#!/usr/bin/env python3
"""D2 worked example 2B: allocating the EOSAT-1 nominal-imaging power load to units.

Runs the simulator's sim/tools/power_budget.py as a separate process (GPL tool, never
imported) for the nominal_imaging profile at the worst-generation beta day, takes the
orbit-average load per power line, assigns each line an ESA SRE-PA maturity category
(X-03 logic: catalogue units A, integrated suites C, the custom imager D), and computes:

  MEV per line, the ESA-rule required generation (MEV x 1.20 system margin), the margin
  against the EOL generation 45.1 W, and the unallocated reserve the system engineer holds.

Usage: python3 ch02_power_allocation.py
"""
import json
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
tool = ROOT / "sim" / "tools" / "power_budget.py"
res = subprocess.run([sys.executable, str(tool), "--profile", "nominal_imaging", "--report", "json"],
                     capture_output=True, text=True, timeout=600)
data = json.loads(res.stdout)
tag = next(iter(data["results"]))           # worst-beta case first
run = data["results"][tag][0]
lines = {k: v for k, v in run["line_avg_w"].items() if v > 0.01}
gen = run["gen_avg_w"]
load = run["load_avg_w"]
print(f"power_budget.py exit status {res.returncode}; case: {tag}")
print(f"EOL generation {gen:.1f} W; nominal_imaging load {load:.1f} W; lines > 0.01 W: {len(lines)}")

CAT = {"aocs_wheels": "C", "fpa_cooler": "D", "obc": "A", "payload": "D", "ttc_rx": "A", "ttc_tx": "A"}
MAT = {"A": 5, "B": 5, "C": 10, "D": 20}         # ESA SRE-PA/2011.097 maturity margins, %
NAME = {"aocs_wheels": "AOCS suite (NOMINAL mode)", "fpa_cooler": "FPA cooler (duty-cycled)",
        "obc": "On-board computer", "payload": "Imager (imaging 25 % + standby)",
        "ttc_rx": "S-band receiver", "ttc_tx": "S-band transmitter (pass duty)"}
rows = []
for k, w in sorted(lines.items(), key=lambda kv: -kv[1]):
    c = CAT[k]
    mev = w * (1 + MAT[c] / 100)
    rows.append((k, w, c, mev))
cbe = sum(r[1] for r in rows)
mev_sum = sum(r[3] for r in rows)
print("\n| line | CBE W | cat | maturity % | MEV W |")
for k, w, c, m in rows:
    print(f"| {NAME[k]} | {w:.2f} | {c} | {MAT[c]} | {m:.2f} |")
print(f"| sum | {cbe:.2f} |  | {100 * (mev_sum / cbe - 1):.1f} (weighted) | {mev_sum:.2f} |")
small = sum(v for v in run["line_avg_w"].values() if v <= 0.01)
print(f"heater lines below 0.01 W omitted: {small:.4f} W; line sum {cbe + small:.3f} W vs tool load {load:.3f} W"
      f" (difference {cbe + small - load:+.3f} W, the tool's own averaging)")
req = mev_sum * 1.20
print(f"\nESA rule: required EOL generation = MEV x 1.20 = {req:.1f} W vs {gen:.1f} W -> "
      f"{'meets' if gen >= req else 'FAILS'}; excess {gen - req:.1f} W")
g1, l1 = round(gen, 1), round(load, 1)
print(f"margin against capability: (gen - MEV)/gen = {100 * (gen - mev_sum) / gen:.1f} %;"
      f" (gen - CBE)/gen with the reported {g1} / {l1} W = {100 * (g1 - l1) / g1:.1f} % (NUMBERS.md 2.3)")
sys_reserve = gen / 1.20 - mev_sum
print(f"allocation ceiling gen/1.20 = {gen / 1.20:.1f} W; unallocated reserve held by the system engineer"
      f" = {sys_reserve:.1f} W")
# allocations: each line gets MEV plus a pro-rata share of half the reserve (the other half held)
print("\nunit allocations (MEV + pro-rata half of the reserve):")
for k, w, c, m in rows:
    print(f"  {NAME[k]:<34} {m + 0.5 * sys_reserve * m / mev_sum:6.2f} W")
alloc_sum = sum(m + 0.5 * sys_reserve * m / mev_sum for _, _, _, m in rows)
print(f"  sum of allocations {alloc_sum:.1f} W; held by system {0.5 * sys_reserve:.1f} W;"
      f" check {alloc_sum + 0.5 * sys_reserve:.1f} = {gen / 1.20:.1f} W")
# checks
assert abs(cbe + small - load) < 0.05
print(f"check: sum of lines {cbe + small:.2f} W ~ tool load {load:.2f} W; tool margin ratio {run['margin_ratio']:.2f}")
print(f"check (limiting case): all lines category A -> MEV {cbe * 1.05:.1f} W; all D -> {cbe * 1.20:.1f} W;"
      f" weighted {mev_sum:.1f} W lies between")
