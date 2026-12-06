#!/usr/bin/env python3
"""S5 Ch 12: rocket equation, total impulse and propellant comparisons for EOSAT-1.

Iodine baseline (key 'iodine', from prop.yaml): exhaust velocity, mass flow, capability, total impulse
of the load, firing time, small-dv forms, propellant per manoeuvre, iodine volume (density 4.933
g/cm3, RSC periodic table). The chemical results below are the FORMER monopropellant module, whose
values come from ch09_common.FORMER_MONOPROP (no retired prop.yaml key is read).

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
from ch09_common import G0, former_prop, iodine, blowdown_state, dump

prop = former_prop()
io = iodine()
RHO_I2 = 4933.0     # kg/m3, solid iodine (RSC periodic table, element 53)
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
# ---- iodine baseline
ci = io["ve"]
iod = {"m0": io["m0"], "md": io["m_dry"], "mp": io["m_p"], "prop_fraction": io["m_p"] / io["m0"],
       "mass_ratio": io["m0"] / io["m_dry"], "ve_m_s": ci, "mdot_mg_s": io["mdot"] * 1e6,
       "dv_full_m_s": ci * math.log(io["m0"] / io["m_dry"]),
       "I_load_Ns": io["m_p"] * ci, "t_fire_load_h": io["m_p"] * ci / io["F"] / 3600,
       "isp_implied_by_5500Ns_s": 5500.0 / (io["m_p"] * G0),
       "volume_cm3": io["m_p"] / RHO_I2 * 1e6,
       "jet_power_W": 0.5 * io["F"] * ci, "jet_eff_at_60W": 0.5 * io["F"] * ci / io["P"]}
iod["approx_err_pct"] = {"md": 100 * (ci * io["m_p"] / io["m_dry"] / iod["dv_full_m_s"] - 1),
                         "mmid": 100 * (ci * io["m_p"] / (io["m_dry"] + io["m_p"] / 2) / iod["dv_full_m_s"] - 1)}
for name, d in (("cam_29mm", 0.0294), ("raise_1km", 0.5518), ("disposal_arcs", 35.60), ("inc_005", 6.637),
                ("budget_65p76", 65.76)):
    iod[f"mp_{name}_g"] = 1e3 * io["m0"] * (1 - math.exp(-d / ci))
iod["volume_for_816Ns_cm3"] = 816.0 / ci / RHO_I2 * 1e6
iod["rho_isp_s_g_cm3"] = RHO_I2 / 1000 * io["isp"]
out["iodine"] = iod
# datasheet units on a 12.4 kg spacecraft (unit's own Isp; spacecraft wet mass 12.4 kg)
units = {"VACCO MiPS (max)": (250.0, 40.0), "Busek BGT-X5": (565.0, 222.5),
         "EOSAT-1 former module": (out["I_total_mean_Ns"], isp_m), "ENPULSION NANO R3": (5300.0, 2500.0),
         "ThrustMe NPT30-I2-1U (rated, at the EOSAT-1 design Isp)": (5500.0, io["isp"])}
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
        "R134a (cold gas)": (1210.0, 40.0), "Butane (cold/warm gas)": (580.0, 70.0),
        "Iodine (solid, gridded ion, EOSAT-1 design Isp)": (RHO_I2, io["isp"])}
out["rho_isp"] = {k: {"rho": r, "isp": i, "rho_isp_s_g_cm3": r / 1000 * i,
                      "volume_for_816Ns_L": 816.0 / (i * G0) / r * 1000} for k, (r, i) in dens.items()}
# EOSAT-1 mass flow at BOL and EOL
p, isp_b, f_b = blowdown_state(prop, mp)
p, isp_e, f_e = blowdown_state(prop, 0.0)
out["mdot_bol_g_s"] = 1e3 * f_b / (isp_b * G0)
out["mdot_eol_g_s"] = 1e3 * f_e / (isp_e * G0)
dump("ch12_rocket_eq", out)
print(json.dumps(out, indent=1))
