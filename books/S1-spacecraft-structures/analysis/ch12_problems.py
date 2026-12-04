#!/usr/bin/env python3
"""S1 Ch. 12 -- answers to the end-of-chapter problems and small in-text numbers.
Reads the outputs of ch12_tank.py, ch12_mass_properties.py and ch12_thermoelastic.py (runs them first)."""
import json, math, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; OUT = HERE / "out"
for s in ("ch12_tank.py", "ch12_mass_properties.py", "ch12_thermoelastic.py"):
    subprocess.run([sys.executable, str(HERE / s)], check=True, capture_output=True)
T = json.loads((OUT / "ch12_tank.json").read_text())
MP = json.loads((OUT / "ch12_mass_properties.json").read_text())
TE = json.loads((OUT / "ch12_thermoelastic.json").read_text())
r = {}
r["P1"] = {"proof": 1.25 * 30, "burst": 1.5 * 30, "line_proof": 1.5 * 30, "line_burst": 4.0 * 30}
Vl, Vu = T["V_liq_cm3"], T["V_ull_cm3"]
p_gas = 22.0 * 313.15 / 293.15; Vu2 = Vu - Vl * 0.5e-3 * 20
r["P2"] = {"p_gas": p_gas, "V_ull": Vu2, "p": p_gas * Vu / Vu2}
dz = 0.60 * 0.240 / 12.40
r["P3"] = {"dz_mm": dz * 1e3, "z_new_mm": MP["cg_wet_mm"][2] + dz * 1e3, "use_Z": (MP["cg_wet_mm"][2] + dz * 1e3) / 70}
half = [m for m in MP["migration"] if abs(m["fraction"] - 0.5) < 1e-9][0]
r["P4"] = {"offset_mm": half["offset_mm"], "torque_mNm": 0.33 * half["offset_mm"]}
r["P5"] = {"H": 0.25 * 0.002 * 120, "auth": MP["hz_authority_Nms"]}
r["P6"] = {"offset_mm": 50 * math.tan(math.radians(0.3)), "offset_05deg_mm": 50 * math.tan(math.radians(0.5))}
ifov = TE["ifov_urad"] * 1e-6
r["P7"] = {"dT_ti": ifov * 0.08 / (8.6e-6 * 0.04), "dT_al40": ifov * 0.08 / (23.6e-6 * 0.04)}
r["P7"]["ratio"] = r["P7"]["dT_ti"] / r["P7"]["dT_al40"]
r["P8"] = {"t_mm": 1e3 * 0.015 * math.sqrt(6 * 0.0513 * T["burst_bar"] * 1e5 / 950e6)}
# in-text: zero crossing of z_G, slosh bound, balance-mass shift
mig = MP["migration"]
for a, b in zip(mig, mig[1:]):
    if a["cg_mm"][2] * b["cg_mm"][2] <= 0:
        f0 = a["fraction"] + (b["fraction"] - a["fraction"]) * (-a["cg_mm"][2]) / (b["cg_mm"][2] - a["cg_mm"][2])
r["z_zero_fraction"] = f0
# liquid CG travel in a 90 mm tank: liquid fraction phi occupies phi of the length; travel (1-phi) a/2
best = max((0.4 * p * 0.090 * (1 - p) / 2 / (12.0 + 0.4 * p), p) for p in [i / 100 for i in range(1, 100)])
r["slosh_max_mm"] = best[0] * 1e3; r["slosh_at_fraction"] = best[1]
r["balance_015kg_shift_mm"] = 1e3 * 0.15 * (0.090 - MP["cg_wet_mm"][1] / 1e3) / (12.40 + 0.15)
OUT.joinpath("ch12_problems.json").write_text(json.dumps(r, indent=2))
print(json.dumps(r, indent=1))
