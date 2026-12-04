#!/usr/bin/env python3
"""S2 Chapter 3: surface properties of EOSAT-1's faces, cell extraction, plate equilibria, EOL.

Volume S2, *Spacecraft Thermal Control* (CC BY 4.0).

WE3.1  Area-weighted alpha and eps of each face from tcs.yaml coatings; compared
       with the THERMAL_MODEL.md section 3 table.
WE3.2  Effective absorptance of a loaded cell face, alpha_eff = alpha - eta_el,
       with eta_el = K/S (eps.yaml loss stack, delivered power) and the larger
       value at the cell terminals (K before the harness and MPPT factors).
WE3.4  End-of-life sensitivity: shift of every Z-93 alpha by d_alpha in
       {0.02, 0.05, 0.10} [ASSUMPTION: bracket; X3 value not yet sourced];
       change in orbit-average absorbed heat of the -Z radiator and of the body,
       and the resulting temperature change of an isolated radiator and of the
       single-node body.
Plate  Equilibrium temperature of (a) a Sun-normal plate with an insulated back,
       (b) a nadir-facing plate at the subsolar point at 513 km, (c) the orbit
       average of a nadir plate; alpha/eps needed for +20 C in case (a).
Extra  The MPPT-outage case: heat no longer extracted from a +X face.

Independent checks: area weighting reproduces the design-note table to 0.01;
alpha_eff from K and from cell efficiency times the loss factors agree; the
plate temperature at alpha/eps = 1 equals (S/sigma)^(1/4) (limiting case); the
single-node body shift is checked against the linearised dT = dQ/(4 sigma epsA T^3).

Run:  python3 ch03_face_properties.py
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ch02_orbit_flux as ofx  # noqa: E402

SIGMA = 5.670374419e-8
K0 = 273.15
S = 1361.0
ALB, OLR = 0.30, 237.0
EPS_CFG = ofx.EPS

# ---------------------------------------------------------------------------
# WE3.1 face properties
# ---------------------------------------------------------------------------
design_note = {"panel_px": (0.71, 0.87), "panel_mx": (0.71, 0.87), "panel_py": (0.78, 0.86),
               "panel_my": (0.78, 0.86), "panel_pz": (0.76, 0.86), "panel_mz": (0.28, 0.91),
               "wing_front": (0.88, 0.85), "wing_back": (0.75, 0.85)}
faces = {}
for s in ofx.TCS["network"]["surfaces"]:
    key = s["node"] if "normal" in s else f"wing_{s['side']}"
    if key in faces:
        continue
    if "coatings" in s:
        a = sum(c["fraction"] * c["alpha"] for c in s["coatings"])
        e = sum(c["fraction"] * c["epsilon"] for c in s["coatings"])
        cell_frac = sum(c["fraction"] for c in s["coatings"] if c["alpha"] == 0.91)
    else:
        a, e, cell_frac = s["alpha"], s["epsilon"], 0.0
    faces[key] = {"area_m2": s["area_m2"], "alpha": a, "eps": e, "alpha_over_eps": a / e,
                  "cell_fraction": cell_frac, "design_note": design_note.get(key)}

# ---------------------------------------------------------------------------
# WE3.2 cell extraction
# ---------------------------------------------------------------------------
al = EPS_CFG["array_losses"]
eta = EPS_CFG["cell_efficiency"]
K_bol = ofx.k_bol()
K_eol = K_bol * (1 - al["annual_degradation"] * al["design_life_years"])
K_terminal = K_bol / (0.97 * al["harness_efficiency"])
cell = {"alpha_cell": 0.91, "eps_cell": 0.85, "eta_cell": eta, "K_bol": K_bol, "K_eol": K_eol,
        "K_terminal": K_terminal,
        "d_alpha_bol": K_bol / S, "d_alpha_eol": K_eol / S, "d_alpha_terminal": K_terminal / S,
        "alpha_eff_bol": 0.91 - K_bol / S, "alpha_eff_eol": 0.91 - K_eol / S,
        "alpha_eff_terminal": 0.91 - K_terminal / S,
        "fraction_of_absorbed_as_power": (K_bol / S) / 0.91,
        "check_K_from_factors": S * eta * al["inherent_degradation"]
        * (1 + al["temp_coeff_per_c"] * (al["array_temp_sunlit_c"] - al["temp_ref_c"])) * 0.97 * al["harness_efficiency"],
        "temp_factor": 1 + al["temp_coeff_per_c"] * (al["array_temp_sunlit_c"] - al["temp_ref_c"])}
for k in ("panel_px", "panel_py", "panel_pz", "wing_front"):
    f = faces[k]
    f["alpha_eff_loaded_bol"] = f["alpha"] - f["cell_fraction"] * K_bol / S
    f["alpha_eff_over_eps"] = f["alpha_eff_loaded_bol"] / f["eps"]

# ---------------------------------------------------------------------------
# Plate equilibria
# ---------------------------------------------------------------------------
H = (ofx.RE_KM + ofx.H_KM) / ofx.RE_KM
F_nadir = 1 / H ** 2


def t_sun_normal(ratio: float, s: float = S) -> float:
    return (ratio * s / SIGMA) ** 0.25 - K0


def t_nadir_subsolar(ratio: float) -> float:
    return (F_nadir * (ratio * S * ALB + OLR) / SIGMA) ** 0.25 - K0


ratios = np.linspace(0.05, 2.0, 400)
plate = {"F_nadir": F_nadir,
         "ratio_for_20C_sun_normal": SIGMA * (20 + K0) ** 4 / S,
         "check_ratio1_sun_normal_C": t_sun_normal(1.0), "check_exact_C": (S / SIGMA) ** 0.25 - K0,
         "curve_ratio": ratios.tolist(),
         "curve_sun_normal_C": [t_sun_normal(r) for r in ratios],
         "curve_nadir_subsolar_C": [t_nadir_subsolar(r) for r in ratios],
         "marks": {}}
for name, (a, e) in {"Z-93 white": (0.17, 0.92), "black paint": (0.90, 0.88), "cells (open circuit)": (0.91, 0.85),
                     "cells (loaded, BOL)": (cell["alpha_eff_bol"], 0.85), "bare PCB (wing back)": (0.75, 0.85),
                     "-Z face": (faces["panel_mz"]["alpha"], faces["panel_mz"]["eps"]),
                     "+-X face": (faces["panel_px"]["alpha"], faces["panel_px"]["eps"])}.items():
    plate["marks"][name] = {"alpha": a, "eps": e, "ratio": a / e, "T_sun_normal_C": t_sun_normal(a / e),
                            "T_nadir_subsolar_C": t_nadir_subsolar(a / e)}

# orbit-average of an isolated nadir plate (Z-93, 1 m2, insulated back), beta -31.2 and -20.8
z93 = [{"node": "plate", "n": np.array([0, 0, -1.0]), "A": 1.0, "alpha": 0.17, "eps": 0.92, "array_face": None}]
for b in (-31.2, -20.8):
    fl = ofx.orbit_fluxes(b, S, ALB, OLR, surfaces=z93)
    q = float(np.mean(fl["total"]))
    plate[f"z93_nadir_orbit_avg_q_W_m2_beta{b:g}"] = q
    plate[f"z93_nadir_orbit_avg_T_C_beta{b:g}"] = (q / (0.92 * SIGMA)) ** 0.25 - K0
    plate[f"z93_nadir_capacity_20C_W_m2_beta{b:g}"] = 0.92 * SIGMA * (20 + K0) ** 4 - q

# ---------------------------------------------------------------------------
# WE3.4 EOL sensitivity
# ---------------------------------------------------------------------------
epsA_body = ofx.body_epsA()
C_body = sum(c for k, c in ofx.node_capacitances().items() if not k.startswith("wing"))
eol = {"assumption": "d_alpha of Z-93 bracketed 0.02/0.05/0.10; X3 value not yet read from TP-2005-212792"}
base_b = ofx.orbit_fluxes(-31.2, S, ALB, OLR)
q_body0 = float(np.mean(base_b["total"]))
q_mz0 = float(np.mean(base_b["faces"]["panel_mz"]["net"]))
P_isl = 2.4   # payload idle W into its island [eps.yaml payload idle; book simplification]
epsA_mz = faces["panel_mz"]["eps"] * faces["panel_mz"]["area_m2"]
T_isl0 = ((q_mz0 + P_isl) / (SIGMA * epsA_mz)) ** 0.25
T_body0 = ((q_body0 + 23.7) / (SIGMA * epsA_body)) ** 0.25
eol["base"] = {"Q_body_W": q_body0, "Q_mz_W": q_mz0, "T_island_C": T_isl0 - K0, "T_body_C": T_body0 - K0}
for da in (0.02, 0.05, 0.10):
    fl = ofx.orbit_fluxes(-31.2, S, ALB, OLR, surfaces=ofx.face_surfaces(alpha_shift_white=da))
    qb = float(np.mean(fl["total"]))
    qm = float(np.mean(fl["faces"]["panel_mz"]["net"]))
    Ti = ((qm + P_isl) / (SIGMA * epsA_mz)) ** 0.25
    Tb = ((qb + 23.7) / (SIGMA * epsA_body)) ** 0.25
    eol[str(da)] = {"alpha_mz": faces["panel_mz"]["alpha"] + 0.85 * da,
                    "dQ_body_W": qb - q_body0, "dQ_mz_W": qm - q_mz0,
                    "dT_island_K": Ti - T_isl0, "dT_body_K": Tb - T_body0,
                    "check_dT_body_lin_K": (qb - q_body0) / (4 * SIGMA * epsA_body * T_body0 ** 3)}

# ---------------------------------------------------------------------------
# MPPT outage on +X (problem 4): extra heat = orbit-average extraction on +X
# ---------------------------------------------------------------------------
dq_px = float(np.mean(base_b["faces"]["panel_px"]["elec"]))
G_px = 1.5 + 4 * SIGMA * 0.03 * (283.15 ** 3) + 4 * SIGMA * faces["panel_px"]["eps"] * 0.0827 * (283.15 ** 3)
mppt = {"dQ_px_W": dq_px, "G_local_W_per_K": G_px, "dT_panel_local_K": dq_px / G_px,
        "dT_body_both_faces_K": 2 * dq_px / (4 * SIGMA * epsA_body * T_body0 ** 3)}

# Problem 3.1: two-band absorptance weighted by the 5772 K fractions (ch02_solar_spectrum.json)
sol = json.loads((HERE / "ch02_solar_spectrum.json").read_text())["planck"]["sun_frac_below_um"]
f07, f4 = sol["0.7"], sol["4.0"]
prob = {"two_band_alpha": 0.1 * f07 + 0.9 * (f4 - f07) + 0.9 * (1 - f4), "f_below_0.7": f07, "f_below_4": f4}
# Problem 3.6: EOL capacity of a Z-93 nadir radiator at 20 C (d_alpha 0.05 bracket)
z93e = [{"node": "plate", "n": np.array([0, 0, -1.0]), "A": 1.0, "alpha": 0.22, "eps": 0.92, "array_face": None}]
qe = float(np.mean(ofx.orbit_fluxes(-31.2, S, ALB, OLR, surfaces=z93e)["total"]))
prob["z93_capacity_20C_eol_0.05_W_m2"] = 0.92 * SIGMA * (20 + K0) ** 4 - qe
prob["z93_capacity_20C_bol_W_m2"] = plate["z93_nadir_capacity_20C_W_m2_beta-31.2"]
prob["capacity_loss_pct"] = 100 * (1 - prob["z93_capacity_20C_eol_0.05_W_m2"] / prob["z93_capacity_20C_bol_W_m2"])

derived = {
    "ratio_20C_minus_mz": plate["ratio_for_20C_sun_normal"] - faces["panel_mz"]["alpha_over_eps"],
    "d_alpha_terminal_minus_delivered": cell["d_alpha_terminal"] - cell["d_alpha_bol"],
    "extra_heat_per_pmX_face_W": (cell["d_alpha_terminal"] - cell["d_alpha_bol"]) / cell["d_alpha_bol"] * dq_px,
    "two_wing_bol_power_W": 2 * 0.120 * K_bol,
    "radiator_K_per_0.01_dalpha": eol["0.1"]["dT_island_K"] / 10,
    "body_K_per_0.01_dalpha": eol["0.1"]["dT_body_K"] / 10,
}
out = {"derived": derived, "problems": prob, "faces": faces, "cell": cell, "plate": plate, "eol": eol, "mppt_outage": mppt}

if __name__ == "__main__":
    (HERE / "ch03_face_properties.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    for k, f in faces.items():
        extra = f"  loaded {f['alpha_eff_loaded_bol']:.3f} (a/e {f['alpha_eff_over_eps']:.3f})" if "alpha_eff_loaded_bol" in f else ""
        print(f"{k:10s} A {f['area_m2']:.4f} alpha {f['alpha']:.4f} eps {f['eps']:.4f} a/e {f['alpha_over_eps']:.3f} "
              f"cells {f['cell_fraction']:.2f} note {f['design_note']}{extra}")
    c = cell
    print(f"K bol {c['K_bol']:.1f} (check {c['check_K_from_factors']:.1f}) eol {c['K_eol']:.1f} terminal {c['K_terminal']:.1f};"
          f" d_alpha {c['d_alpha_bol']:.4f}/{c['d_alpha_eol']:.4f}/{c['d_alpha_terminal']:.4f}; alpha_eff {c['alpha_eff_bol']:.4f}"
          f" eol {c['alpha_eff_eol']:.4f} term {c['alpha_eff_terminal']:.4f}; share {c['fraction_of_absorbed_as_power']:.3f}; temp factor {c['temp_factor']:.3f}")
    p = plate
    print(f"plate: F_nadir {p['F_nadir']:.4f}; a/e for 20C {p['ratio_for_20C_sun_normal']:.4f}; ratio1 {p['check_ratio1_sun_normal_C']:.2f} = {p['check_exact_C']:.2f}")
    for k, m in p["marks"].items():
        print(f"   {k:22s} a/e {m['ratio']:.3f} T_sun {m['T_sun_normal_C']:6.1f}  T_nadir_subsolar {m['T_nadir_subsolar_C']:6.1f}")
    for b in (-31.2, -20.8):
        print(f"   Z-93 nadir plate beta {b}: q {p[f'z93_nadir_orbit_avg_q_W_m2_beta{b:g}']:.1f} W/m2, T {p[f'z93_nadir_orbit_avg_T_C_beta{b:g}']:.1f} C,"
              f" capacity at 20 C {p[f'z93_nadir_capacity_20C_W_m2_beta{b:g}']:.1f} W/m2")
    print("EOL base", {k: round(v, 3) for k, v in eol["base"].items()})
    for da in ("0.02", "0.05", "0.1"):
        e = eol[da]
        print(f"   da {da}: alpha_mz {e['alpha_mz']:.4f} dQ_mz {e['dQ_mz_W']:.4f} W dT_isl {e['dT_island_K']:.3f} K;"
              f" dQ_body {e['dQ_body_W']:.3f} W dT_body {e['dT_body_K']:.3f} K (lin {e['check_dT_body_lin_K']:.3f})")
    print("problems", prob)
    print("derived", derived)
    print("MPPT outage", {k: round(v, 3) for k, v in mppt.items()})
