#!/usr/bin/env python3
"""Appendix A - constants and conversion factors used in S8, computed rather than typed."""
import json, math
from pathlib import Path
k = 1.380649e-23; c = 299_792_458.0; T0 = 290.0; Z0 = 376.730313
out = {
 "k_dBW_per_K_Hz": 10*math.log10(k),
 "kT0_dBW_per_Hz": 10*math.log10(k*T0),
 "kT0_dBm_per_Hz": 10*math.log10(k*T0)+30,
 "fspl_const_MHz_km": 20*math.log10(4*math.pi*1e6*1e3/c),
 "fspl_const_GHz_km": 20*math.log10(4*math.pi*1e9*1e3/c),
 "fspl_const_Hz_m": 20*math.log10(4*math.pi/c),
 "Z0_ohm": Z0,
 "E_dBuV_m_from_S_dBW_m2": 10*math.log10(Z0) + 120,        # E(dBuV/m) = S(dBW/m2) + this
 "dBm_to_dBuV_50ohm": 10*math.log10(50) + 90,              # V(dBuV) = P(dBm) + this
 "Ae_const_dB": -10*math.log10(4*math.pi),                 # Ae = G lambda^2 / 4 pi
 "isotropic_area_2200MHz_dBm2": 10*math.log10((c/2200e6)**2/(4*math.pi)),
 "mismatch_loss_vswr_1p5_db": -10*math.log10(1-(0.5/2.5)**2),
 "mismatch_loss_vswr_2_db": -10*math.log10(1-(1/3)**2),
 "return_loss_vswr_1p5_db": -20*math.log10(0.5/2.5),
 "uniform_hemisphere_dbi": 10*math.log10(2),
 "halfwave_dipole_dbi": 10*math.log10(1.64),
}
out["NF_to_Te_K"] = {nf: 290*(10**(nf/10)-1) for nf in (0.5, 1.0, 1.5, 2.0, 3.0, 3.5, 5.0, 6.0)}
out["vswr_table"] = {v: dict(gamma=(v-1)/(v+1), RL=-20*math.log10((v-1)/(v+1)), ML=-10*math.log10(1-((v-1)/(v+1))**2)) for v in (1.1, 1.2, 1.5, 2.0, 3.0)}
out["k_dBm_per_K_Hz"] = 10*math.log10(k)+30
out["dBuA_to_dBuV_50ohm"] = 20*math.log10(50)
print(json.dumps(out, indent=1)); Path(__file__).with_suffix(".json").write_text(json.dumps(out, indent=1))
