#!/usr/bin/env python3
"""S1 Ch. 14 WE 14.4 -- numbers for the structural handover sheet to AIT, launch and operations.

Reads ch12_mass_properties.json, ch08_dynamics.json (WE 8.4 deployed wing), aocs.yaml (wheel torque, mode bandwidth),
geometry.yaml.  Computes the wing-root moment under the largest body angular acceleration the wheels can produce about Z,
its static hinge deflection, and the decay time of the deployed-wing mode.
Writes analysis/out/ch14_handover.json.
"""
from __future__ import annotations
import json, math, subprocess, sys
from pathlib import Path
import yaml
HERE = Path(__file__).resolve().parent; OUT = HERE / "out"; CFG = HERE.parents[2] / "sim/configs/eosat1"
subprocess.run([sys.executable, str(HERE / "ch12_mass_properties.py")], check=True, capture_output=True)
mp = json.loads((OUT / "ch12_mass_properties.json").read_text())
c8 = json.loads((OUT / "ch08_dynamics.json").read_text())
aocs = yaml.safe_load(open(CFG / "subsystems/aocs.yaml")); geom = yaml.safe_load(open(CFG / "geometry.yaml"))
b = geom["bus"]["size_m"][1]; pw = geom["wings"][0]["panel_size_m"][0]
m_w = 1.07; r0, r1 = b / 2, b / 2 + 2 * pw; mp_line = m_w / (r1 - r0)
tz = mp["tz_authority_mNm"] / 1e3
Izz_dep = mp["I_dry_deployed"][2][2]
alpha = tz / Izz_dep
F = lambda y: y**3 / 3 - r0 * y**2 / 2
M_root = mp_line * alpha * (F(r1) - F(r0))
k_h = c8["WE8.4"]["k_hinge"]
theta = M_root / k_h
f_w = c8["WE8.4"]["f"][0]; f_aocs = c8["WE8.4"]["aocs_fn_Hz"]
zeta = 0.01                                     # ASSUMPTION: structural damping of the deployed wing
tau = 1 / (zeta * 2 * math.pi * f_w)
res = {"alpha_max_z_rad_s2": alpha, "M_root_Nm": M_root, "k_hinge_Nm_rad": k_h, "theta_static_mrad": theta * 1e3,
       "f_wing_deployed_Hz": f_w, "f_aocs_Hz": f_aocs, "separation_decades": math.log10(f_w / f_aocs),
       "zeta_assumed": zeta, "tau_s": tau, "settle_3tau_s": 3 * tau, "Izz_deployed": Izz_dep}
OUT.joinpath("ch14_handover.json").write_text(json.dumps(res, indent=2))
print(json.dumps(res, indent=1))
