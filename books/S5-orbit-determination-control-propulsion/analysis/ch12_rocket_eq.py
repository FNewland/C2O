#!/usr/bin/env python3
"""S5 Ch 12: rocket equation, total impulse and propellant comparisons for EOSAT-1.

Capability at BOL, mean and EOL Isp (H2a); total impulse and firing time (H2c, blowdown); small-dv
forms of the rocket equation and their error; propellant for representative manoeuvres; the Delta-v
a 12.4 kg spacecraft would get from the total impulse of the datasheet units of SOURCES section E;
density-specific impulse (LMP-103S density from prop.yaml, checked against the ECAPS density-impulse).
Run: python3 -I ch12_rocket_eq.py
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ch09_common import G0, prop_cfg, blowdown_state, dump

prop = prop_cfg()
md, mp = prop["sc_dry_mass_kg"], prop["propellant_mass_kg"]
m0 = md + mp
out = {"m0": m0, "md": md, "mp": mp, "prop_fraction": mp / m0, "mass_ratio": m0 / md}
for k, isp in (("bol", prop["isp_bol_s"]), ("mean", 0.5 * (prop["isp_bol_s"] + prop["isp_eol_s"])),
               ("eol", prop["isp_eol_s"])):
    out[f"dv_{k}"] = isp * G0 * math.log(m0 / md)
isp_m = 0.5 * (prop["isp_bol_s"] + prop["isp_eol_s"])
out["I_total_mean_Ns"] = mp * isp_m * G0
# blowdown firing time and total impulse
m_p, t, I = mp, 0.0, 0.0
while m_p > 1e-7:
    p, isp, f = blowdown_state(prop, m_p)
    mdot = f / (isp * G0)
    dm = min(1e-6, m_p)
    t += dm / mdot; I += dm * isp * G0; m_p -= dm
out["t_fire_blowdown_s"] = t
out["I_total_blowdown_Ns"] = I
out["F_mean_N"] = I / t
# small-dv forms
c = isp_m * G0
dv = out["dv_mean"]
out["approx_mp_over_md"] = c * mp / md
out["approx_mp_over_mmid"] = c * mp / (md + mp / 2)
out["approx_err_pct"] = {"md": 100 * (out["approx_mp_over_md"] / dv - 1),
                         "mmid": 100 * (out["approx_mp_over_mmid"] / dv - 1)}
# propellant per manoeuvre at mean Isp starting from full
for name, d in (("cam_29mm", 0.0294), ("raise_1km", 0.5518), ("disposal", 34.32), ("inc_005", 6.637)):
    out[f"mp_{name}_g"] = 1e3 * m0 * (1 - math.exp(-d / c))
# datasheet units on a 12.4 kg spacecraft (unit's own Isp; spacecraft wet mass 12.4 kg)
units = {"VACCO MiPS (max)": (250.0, 40.0), "Busek BGT-X5": (565.0, 222.5),
         "EOSAT-1 module": (out["I_total_mean_Ns"], isp_m), "ENPULSION NANO R3": (5300.0, 2500.0)}
out["units_dv"] = {}
for k, (Itot, isp) in units.items():
    mpu = Itot / (isp * G0)
    out["units_dv"][k] = {"I_Ns": Itot, "isp_s": isp, "mp_kg": mpu,
                          "dv_m_s": isp * G0 * math.log(12.4 / (12.4 - mpu)), "dv_I_over_m": Itot / 12.4}
# density-specific impulse
rho = prop["propellant_density_kg_m3"]
out["rho_isp_lmp_Ns_per_L"] = {"low": 2000 * rho / 1000, "high": 2270 * rho / 1000,
                               "ecaps": [2480, 2815]}
dens = {"LMP-103S": (rho, 220.0), "Water (resistojet, illustrative Isp)": (998.0, 150.0),
        "R134a (cold gas)": (1210.0, 40.0), "Butane (cold/warm gas)": (580.0, 70.0)}
out["rho_isp"] = {k: {"rho": r, "isp": i, "rho_isp_s_g_cm3": r / 1000 * i,
                      "volume_for_816Ns_L": 816.0 / (i * G0) / r * 1000} for k, (r, i) in dens.items()}
# EOSAT-1 mass flow at BOL and EOL
p, isp_b, f_b = blowdown_state(prop, mp)
p, isp_e, f_e = blowdown_state(prop, 0.0)
out["mdot_bol_g_s"] = 1e3 * f_b / (isp_b * G0)
out["mdot_eol_g_s"] = 1e3 * f_e / (isp_e * G0)
dump("ch12_rocket_eq", out)
print(json.dumps(out, indent=1))
