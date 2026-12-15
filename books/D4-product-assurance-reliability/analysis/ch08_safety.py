#!/usr/bin/env python3
"""D4 Chapter 8 -- stored energy, inhibits and battery numbers for the EOSAT-1 safety case.

  (a) battery: stored energy, capacity in Ah, per-cell energy (8S1P), short-circuit current bound
  (b) propellant tank: ullage, isothermal and adiabatic pneumatic energy at BOL and along an
      isothermal blowdown to the configured EOL pressure (extends NUMBERS.md H6)
  (c) inhibits: probability of inadvertent function with n independent inhibits, and the
      effect of a common-cause fraction; audit counts per hazardous function
  (d) RF timing: separation timer against CDS 2.4.4 (30 min) and 2.4.5 (45 min)

    python3 analysis/ch08_safety.py [--json]
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[3]
CFG = ROOT / "sim" / "configs" / "eosat1"
EPS = yaml.safe_load((CFG / "subsystems" / "eps.yaml").read_text())
PROP = yaml.safe_load((CFG / "subsystems" / "prop.yaml").read_text())
SIM = yaml.safe_load((CFG / "simulation.yaml").read_text())
TTC = yaml.safe_load((CFG / "subsystems" / "ttc.yaml").read_text())

# ------------------------------------------------------------------ (a) battery
cap_wh = float(EPS["battery"]["capacity_wh"])
v_nom = float(EPS["battery"]["voltage_nom"])
v_max = float(EPS["battery"]["soc_100_v"])
r_int = float(EPS["battery"]["internal_r_ohm"])
n_series = 8                                     # "BPX 8S-1P" (fdir.yaml comments)
E_bat_J = cap_wh * 3600
bat = dict(E_kJ=E_bat_J / 1e3, Ah=cap_wh / v_nom, Wh_per_cell=cap_wh / n_series,
           v_cell_nom=v_nom / n_series, v_cell_max=v_max / n_series,
           i_short_bound_A=v_max / r_int, p_short_bound_W=v_max ** 2 / r_int)
# time for the full electrical energy at the bound power (upper bound on rate, not a prediction)
bat["t_at_bound_s"] = E_bat_J / bat["p_short_bound_W"]

# ------------------------------------------------------------------ (b) tank
# Former LMP-103S blowdown tank, held constants (prop.yaml at commit 300f32c). The iodine thruster
# that replaced it on 2026-12-04 has no pressurised tank (iodine vapour <= 12.1 kPa at 113.7 C).
FORMER_TANK = {"tank_volume_cm3": 560.0, "propellant_mass_kg": 0.400, "propellant_density_kg_m3": 1240.0,
               "tank_pressure_bol_bar": 22.0, "tank_pressure_eol_bar": 9.33}
pa = 1.01325e5
V_tank = FORMER_TANK["tank_volume_cm3"] * 1e-6
m_p = FORMER_TANK["propellant_mass_kg"]; rho = FORMER_TANK["propellant_density_kg_m3"]
V0 = V_tank - m_p / rho
p0 = FORMER_TANK["tank_pressure_bol_bar"] * 1e5
p_eol = FORMER_TANK["tank_pressure_eol_bar"] * 1e5
gam = 1.4                                         # X7: nitrogen
pV = p0 * V0


def e_iso(p):        # isothermal expansion of the gas at p (gas amount fixed: pV = p0 V0)
    return pV * math.log(p / pa)


def e_adi(p, g=gam):
    return pV / (g - 1) * (1 - (pa / p) ** ((g - 1) / g))


tank = dict(V_ullage_cm3=V0 * 1e6, pV_J=pV, E_iso_BOL=e_iso(p0), E_adi_BOL=e_adi(p0),
            E_iso_EOL=e_iso(p_eol), E_adi_EOL=e_adi(p_eol), E_adi_BOL_He=e_adi(p0, 5 / 3),
            p_eol_check_bar=p0 * V0 / V_tank / 1e5, V_eol_cm3=V_tank * 1e6,
            ratio_bat_to_iso=E_bat_J / e_iso(p0))
# helium check problem: 2 L at 10 bar
pV2 = 10e5 * 2e-3
tank["prob_2L_10bar_iso"] = pV2 * math.log(10e5 / pa)
tank["prob_2L_10bar_adi_He"] = pV2 / (2 / 3) * (1 - (pa / 10e5) ** (0.4))
# curve for the figure
ps = np.linspace(p_eol, p0, 50)
tank["curve_bar"] = (ps / 1e5).tolist()
tank["curve_iso"] = [e_iso(p) for p in ps]
tank["curve_adi"] = [e_adi(p) for p in ps]
# limiting case: energy -> 0 at ambient
tank["limit_iso_at_pa"] = e_iso(pa)
tank["limit_adi_at_pa"] = e_adi(pa)

# ------------------------------------------------------------------ (c) inhibits
q = 1e-3                                          # [ASSUMPTION] probability that one inhibit fails closed
inh = {n: q ** n for n in (1, 2, 3)}
beta = 0.05                                       # [ASSUMPTION] common-cause fraction among like switches
# beta-factor on n like inhibits: P ~ (1-beta)^n q^n + beta q (dominant common term)
inh_ccf = {n: ((1 - beta) * q) ** n + beta * q for n in (2, 3)}
audit = {
    # Series inhibit chain (owner ruling 15 Dec 2026, V2 extension X2): three separation switches, SW-A and
    # SW-B in the positive line downstream of the battery/array junction, SW-C in the return; RBF in series.
    "S-band transmitter": dict(hw=["SW-A", "SW-B", "SW-C (return)", "ttc_tx line default OFF"],
                               sw=["bootloader start", "TX auto-off 300 s"], count_independent=3),
    "UHF beacon": dict(hw=["SW-A", "SW-B", "SW-C (return)"], sw=["beacon_tx_on default (true)"],
                       count_independent=3),
    "Deployables (wings, patches, UHF dipole, mag boom)": dict(hw=["SW-A", "SW-B", "SW-C (return)", "burn-wire enable switch (X8)"],
                                                              sw=["deploy commands not issued before timer"], count_independent=3),
    # Iodine thruster (2026-12-04): reservoir heater and PPU high-voltage enable are further barriers, but
    # S5-DR-14 has not yet shown them independent of the line switch, so three are counted.
    # Former module: latch valves A and B (parallel branches; S5 counted them as one) gave 5 listed.
    "Propulsion": dict(hw=["SW-A", "SW-B", "SW-C (return)", "prop line default OFF", "reservoir heater OFF (S5-DR-14)",
                           "PPU HV enable (S5-DR-14)"],
                       sw=["arm code 0xA5C3 within 300 s", "phase >= 6 interlock"], count_independent=3),
}
# ------------------------------------------------------------------ (d) timing
sep = float(SIM["phases"]["separation_timer_s"]) if "phases" in SIM else 1800.0
timing = dict(sep_timer_min=sep / 60, cds_deploy_min=30, cds_rf_min=45, rf_shortfall_min=45 - sep / 60,
              tx_hold_s=300)

res = dict(battery=bat, tank={k: v for k, v in tank.items() if not k.startswith("curve")}, inhibits=dict(q=q, independent=inh,
           beta=beta, with_ccf=inh_ccf, audit=audit), timing=timing)

if "--json" in sys.argv and __name__ == "__main__":
    print(json.dumps(res, indent=1, default=float))
    sys.exit(0)

print(f"(a) battery {bat['E_kJ']:.0f} kJ; {bat['Ah']:.2f} Ah at {v_nom} V; {bat['Wh_per_cell']:.1f} Wh/cell; "
      f"cell {bat['v_cell_nom']:.2f} V nom, {bat['v_cell_max']:.2f} V max; short bound {bat['i_short_bound_A']:.0f} A, "
      f"{bat['p_short_bound_W']:.0f} W; energy at that power in {bat['t_at_bound_s']:.0f} s")
print(f"(b) ullage {tank['V_ullage_cm3']:.1f} cm3; pV {pV:.1f} J; BOL iso {tank['E_iso_BOL']:.0f} J, adi {tank['E_adi_BOL']:.0f} J "
      f"(He {tank['E_adi_BOL_He']:.0f} J); EOL iso {tank['E_iso_EOL']:.0f} J, adi {tank['E_adi_EOL']:.0f} J; "
      f"EOL check {tank['p_eol_check_bar']:.2f} bar; battery/iso {tank['ratio_bat_to_iso']:.0f}; limits at pa {tank['limit_iso_at_pa']:.1e}, {tank['limit_adi_at_pa']:.1e}")
print(f"    2 L at 10 bar: iso {tank['prob_2L_10bar_iso']:.0f} J, adiabatic He {tank['prob_2L_10bar_adi_He']:.0f} J")
print(f"(c) q={q}: " + ", ".join(f"{n} inhibits {p:.0e}" for n, p in inh.items())
      + f"; with beta {beta}: " + ", ".join(f"{n}: {p:.2e}" for n, p in inh_ccf.items()))
for k, v in audit.items():
    print(f"    {k}: {v['count_independent']} independent hardware inhibits; software: {v['sw']}")
print(f"(d) separation timer {timing['sep_timer_min']:.0f} min vs CDS 30 min deployables / 45 min RF: RF shortfall {timing['rf_shortfall_min']:.0f} min")
print(f"P8.3 ratio to EOSAT-1 iso: {tank['prob_2L_10bar_iso']/tank['E_iso_BOL']:.2f}; pV 2 L 10 bar = {pV2:.0f} J")
