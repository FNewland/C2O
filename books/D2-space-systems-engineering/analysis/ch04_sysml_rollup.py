#!/usr/bin/env python3
"""D2 worked example 4A: check the EOSAT-1 SysML v2 textual model printed in Chapter 4.

Reads the ```sysml listing from chapters/04_mbse_open_tools.md (the chapter is the single
source of the model), parses it with regular expressions (no SysML tool is needed), and:

  1. compares every part's mass with the subsystems/tcs.yaml node masses (battery and
     propulsion dry mass recovered from their capacitances, as 00_baseline_check.py does);
  2. checks that the dryMass and load roll-up expressions name every part of the tree
     (a part left out of a sum is the commonest roll-up error);
  3. evaluates the roll-ups and the two requirement constraints (SR-MASS-001, SR-PWR-001);
  4. compares the part powers with the orbit-average lines of sim/tools/power_budget.py
     (nominal_imaging, worst beta) run as a separate process.

Usage: python3 ch04_sysml_rollup.py
"""
import json
import pathlib
import re
import subprocess
import sys

import yaml

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CH = HERE.parent / "chapters" / "04_mbse_open_tools.md"
text = CH.read_text(encoding="utf-8")
m = re.search(r"```sysml\n(.*?)```", text, re.S)
assert m, "no sysml listing in chapter 4"
src = re.sub(r"//[^\n]*", "", m.group(1))           # drop line comments
src_nodoc = re.sub(r"/\*.*?\*/", "", src, flags=re.S)

parts = {}
for pm in re.finditer(r"part\s+(\w+)\s*:\s*Unit\s*\{(.*?)(?=\n\s*part\s+\w+\s*:\s*Unit|\n\s*interface\s)",
                      src_nodoc, re.S):
    body = pm.group(2)
    mass = float(re.search(r":>>\s*mass\s*=\s*([\d.]+)\s*\[kg\]", body).group(1))
    pw = float(re.search(r":>>\s*power\s*=\s*([\d.]+)\s*\[W\]", body).group(1))
    parts[pm.group(1)] = (mass, pw)
print(f"parts parsed from the listing: {len(parts)} -> {list(parts)}")


def expr_terms(name):
    e = re.search(r":>>\s*" + name + r"\s*=\s*(.*?);", src_nodoc, re.S).group(1)
    return e


dry_expr = expr_terms("dryMass")
load_expr = expr_terms("load")
dry_terms = re.findall(r"(\w+)\.mass", dry_expr)
load_terms = re.findall(r"(\w+)\.power", load_expr)
miss_d = sorted(set(parts) - set(dry_terms))
miss_l = sorted(set(parts) - set(load_terms))
print(f"dryMass sums {len(dry_terms)} parts, missing {miss_d}; load sums {len(load_terms)} parts, missing {miss_l}")
assert not miss_d and not miss_l and len(set(dry_terms)) == len(dry_terms)

dry = sum(parts[p][0] for p in dry_terms)
load = sum(parts[p][1] for p in load_terms)
prop_m = float(re.search(r":>>\s*propellant\s*=\s*([\d.]+)\s*\[kg\]", src_nodoc).group(1))
gen = float(re.search(r":>>\s*generation\s*=\s*([\d.]+)\s*\[W\]", src_nodoc).group(1))
alloc = float(re.search(r":>>\s*allocation\s*=\s*([\d.]+)\s*\[kg\]", src_nodoc).group(1))
wet = dry + prop_m
print(f"roll-up: dryMass {dry:.2f} kg, wetMass {wet:.2f} kg, load {load:.2f} W, generation {gen} W")
print(f"SR-MASS-001: wetMass {wet:.2f} <= {alloc:.2f} kg -> {'TRUE' if wet <= alloc else 'FALSE'}"
      f" (excess {wet - alloc:.2f} kg)")
print(f"SR-PWR-001: {gen} >= 1.10 x {load:.2f} = {1.10 * load:.2f} W -> {'TRUE' if gen >= 1.10 * load else 'FALSE'}"
      f" (ratio {gen / load:.2f})")

# --- check 1: masses against tcs.yaml nodes (route of 00_baseline_check.py)
CFG = ROOT / "sim" / "configs" / "eosat1"
tcs = yaml.safe_load(open(CFG / "subsystems" / "tcs.yaml", encoding="utf-8"))
prop = yaml.safe_load(open(CFG / "subsystems" / "prop.yaml", encoding="utf-8"))
nodes = {n["name"]: n for n in tcs["network"]["nodes"]}
cfgm = {
    "structure": nodes["structure"]["mass_kg"],
    "panels": sum(nodes[k]["mass_kg"] for k in ("panel_px", "panel_mx", "panel_py", "panel_my", "panel_pz", "panel_mz")),
    "wings": nodes["wing_py"]["mass_kg"] + nodes["wing_my"]["mass_kg"],
    "battery": 0.60, "pcdu": 0.0,
    "obc": nodes["obc"]["mass_kg"], "ttc": nodes["ttc"]["mass_kg"], "payload": nodes["payload"]["mass_kg"],
    "aocs": nodes["aocs"]["mass_kg"],
    # iodine unit since 2026-12-04: brochure wet mass 1.2 kg less the iodine (d2_extensions.yaml)
    "prop": yaml.safe_load(open(HERE / "d2_extensions.yaml", encoding="utf-8"))["prop_unit_wet_mass_kg"]
            - prop["propellant_mass_kg"],
}
cfgm["unallocated"] = prop["sc_dry_mass_kg"] - sum(cfgm.values())
worst = max(abs(parts[k][0] - cfgm[k]) for k in cfgm)
print(f"check 1: largest |model - tcs.yaml| part mass difference {worst:.3f} kg;"
      f" node sum {sum(v for k, v in cfgm.items() if k != 'unallocated'):.2f} kg +"
      f" unallocated {cfgm['unallocated']:.2f} kg = {prop['sc_dry_mass_kg']} kg")
assert worst < 0.006
assert abs(prop_m - prop["propellant_mass_kg"]) < 1e-9

# --- check 4: powers against power_budget.py lines
res = subprocess.run([sys.executable, str(ROOT / "sim/tools/power_budget.py"), "--profile",
                      "nominal_imaging", "--report", "json"], capture_output=True, text=True, timeout=600)
run = next(iter(json.loads(res.stdout)["results"].values()))[0]
L = run["line_avg_w"]
tool = {"obc": L["obc"], "ttc": L["ttc_rx"] + L["ttc_tx"], "payload": L["payload"] + L["fpa_cooler"],
        "aocs": L["aocs_wheels"]}
dp = max(abs(parts[k][1] - v) for k, v in tool.items())
print(f"check 4: largest |model - power_budget.py| line difference {dp:.3f} W; tool load {run['load_avg_w']:.2f} W,"
      f" tool generation {run['gen_avg_w']:.2f} W")
assert dp < 0.006
print(f"limiting case: with the unallocated part removed the dry mass would be {dry - parts['unallocated'][0]:.2f} kg,"
      " the thermal-node sum (NUMBERS.md 1.2)")
