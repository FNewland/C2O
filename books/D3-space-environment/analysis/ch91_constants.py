#!/usr/bin/env python3
"""Appendix A (constants, units, conversions) and Appendix B check values.
Writes ch91_constants.out.json. Reads ch04/ch05 outputs so the appendix quotes the
same conversion factors as the chapters; derives the Kp-ap table from the GFZ file itself."""
import json, math
import ch13_orbitlib as L

out = {}
E = 1.602176634e-19; MU0 = 4e-7 * math.pi; C = 299792458.0
out["MU_km3_s2"] = L.MU; out["RE_km"] = L.RE; out["f_inv"] = 1 / L.F_WGS84; out["omega_E"] = L.OMEGA_E
out["RE_IGRF_km"] = L.RE_IGRF
out["b_polar_km"] = L.RE * (1 - L.F_WGS84)
# dose units
out["rad_per_Gy"] = 100.0
# LET to charge in Si: rho 2.329 g/cm3, 3.6 eV/pair
rho_si, w = 2.329, 3.6
pc_per_um = 1.0 * 1e3 * rho_si * 1e-4 / w * 1e6 * E * 1e12   # MeV cm2/mg -> MeV/um -> pairs -> pC
out["pC_per_um_per_MeVcm2mg"] = pc_per_um
try:
    c5 = json.loads((L.HERE / "ch05_range_energy.out.json").read_text())
    out["ch05_pC_per_um_per_LET1"] = c5.get("pC_per_um_per_LET1")
    out["ch05_MeV_per_pC"] = c5.get("MeV_per_pC_check")
except FileNotFoundError:
    pass
out["MeV_per_pC_Si"] = 1e-6 * w / (E * 1e12) * 1e6 if False else (w / 1e6) / (E * 1e12) ** -1 if False else 1.0 / (1e6 / w * E * 1e12)
# flux units
out["Jy_per_sfu"] = 1e4
out["W_m2_Hz_per_sfu"] = 1e-22
out["T_per_gauss"] = 1e-4
out["nT_per_gamma"] = 1.0
# Stormer constant from ch04
try:
    c4 = json.loads((L.HERE / "ch04_cutoff_transmission.out.json").read_text())
    out["stormer_C_2026_GV"] = c4["stormer_C_2026_GV"]; out["dipole_M_2026_Am2"] = c4["dipole_M_2026"]
except FileNotFoundError:
    pass
# independent Stormer constant: C = mu0 M c / (4 pi R^2) / 4
M = out.get("dipole_M_2026_Am2", 7.682830371117374e22)
out["stormer_C_check_GV"] = MU0 * M * C / (4 * math.pi * (L.RE_IGRF * 1e3) ** 2) / 4 / 1e9
# Kp -> ap pairs observed in the GFZ file
pairs = {}
for r in L.load_gfz():
    for k, a in zip(r["kp"], r["ap"]):
        pairs.setdefault(round(k, 3), set()).add(a)
out["kp_ap"] = {str(k): sorted(v) for k, v in sorted(pairs.items())}
# orbit constants reused in the appendices
out["T_orbit_min"] = 1440 / 15.24
out["a_km"] = (L.MU / (15.24 * 2 * math.pi / 86400) ** 2) ** (1 / 3)
L.write_json(out, L.HERE / "ch91_constants.out.json")
for k, v in out.items():
    print(k, v)

# surface field range from IGRF-14 (2026.634), 2-degree grid, geodetic height 0
import numpy as np
vals = [np.linalg.norm(L.igrf_ecef(L.geodetic_to_ecef(la, lo, 0.0), 2026.634))
        for la in range(-88, 89, 2) for lo in range(-180, 180, 2)]
out["surface_B_min_uT"] = float(min(vals) / 1e3); out["surface_B_max_uT"] = float(max(vals) / 1e3)
L.write_json(out, L.HERE / "ch91_constants.out.json")
print("surface", out["surface_B_min_uT"], out["surface_B_max_uT"])

# Appendix B.7 speed ratio S = V / sqrt(2kT/m) for atomic oxygen at the ram speed
for T in (700.0, 1300.0):
    vth = math.sqrt(2 * 1.380649e-23 * T / (15.999 * 1.66053907e-27))
    out[f"S_AO_T{int(T)}"] = 7685.0 / vth
L.write_json(out, L.HERE / "ch91_constants.out.json")
print(out["S_AO_T700"], out["S_AO_T1300"])
