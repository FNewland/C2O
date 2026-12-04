#!/usr/bin/env python3
"""S3 ch. 5 -- string design for EOSAT-1 (WE5.1) and partial shading (Fig. 5.2).

String length from the hot-EOL MPP voltage against the maximum battery bus
plus buck-converter headroom; cold-array open-circuit voltage against the
converter input rating; cells per wing and per body face; bypass-diode
dissipation; one shaded cell with and without bypass diodes.

Inputs: ch05_cell_model (EXT-S3-01/02/09), eps.yaml (battery soc_100_v 33.6 V,
solar_panels areas), EXT-S3-07 cold wing -60 C [ASSUMPTION], and the
converter/harness assumptions below.  Writes analysis/out/ch05_string_design.json.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import yaml

import ch05_cell_model as cm

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
eps = yaml.safe_load((REPO / "sim/configs/eosat1/subsystems/eps.yaml").read_text())
sp = eps["solar_panels"]
V_BUS_MAX = eps["battery"]["soc_100_v"]          # 33.6 V
V_BUS_MIN = eps["battery"]["soc_0_v"]            # 24.0 V

# converter and harness assumptions (stated in the text)
D_MAX = 0.95          # [ASSUMPTION] maximum buck duty with dead time / bootstrap refresh
V_BLOCK = 0.45        # [ASSUMPTION] Schottky blocking diode at 0.5 A
V_HARN = 0.30         # [ASSUMPTION] wing harness + SADA slip-ring drop at 1 A
T_HOT, T_COLD = 65.0, -60.0    # eps.yaml array_temp_sunlit_c; EXT-S3-07
DERATE_V = 0.80       # [ASSUMPTION] voltage derating factor for converter switches

out = {}


def rec(k, v, unit, note=""):
    out[k] = {"value": v, "unit": unit, "note": note}
    vv = f"{v:.4g}" if isinstance(v, (int, float)) else str(v)
    print(f"{k:<44s} {vv:>12s} {unit:<6s} {note}")


cells = {(T, e): cm.cell_at(T, e) for T, e in ((28, False), (T_HOT, False), (T_HOT, True), (T_COLD, False))}
mpp = {k: c.mpp() for k, c in cells.items()}
N = 18

rec("cell_Isc_BOL28", cm.ISC0, "A")
rec("cell_Imp_BOL28", cm.IMP0, "A")
rec("cell_Pmp_BOL28", mpp[(28, False)][2], "W", "fit; datasheet 2.411 x 0.5043 = %.4f" % (cm.VMP0 * cm.IMP0))
rec("cell_Vmp_65", mpp[(T_HOT, False)][0], "V")
rec("cell_Vmp_65_EOL", mpp[(T_HOT, True)][0], "V")
rec("cell_Voc_m60", cells[(T_COLD, False)].pts[1], "V")
rec("cell_P_ratio_65_28", mpp[(T_HOT, False)][2] / mpp[(28, False)][2], "",
    "config temp factor 1-0.0020*37 = %.4f" % (1 - 0.0020 * 37))
rec("fit_n_28", cells[(28, False)].n, "")
rec("fit_Rs_28", cells[(28, False)].Rs, "ohm")

# --- string voltages, N = 18
rec("str_Voc_BOL28", N * cm.VOC0, "V")
rec("str_Vmp_BOL28", N * mpp[(28, False)][0], "V")
rec("str_Vmp_65_BOL", N * mpp[(T_HOT, False)][0], "V")
rec("str_Vmp_65_EOL", N * mpp[(T_HOT, True)][0], "V")
rec("str_Voc_m60_BOL", N * cells[(T_COLD, False)].pts[1], "V")
v_req = V_BUS_MAX / D_MAX + V_BLOCK + V_HARN
rec("buck_min_string_V", v_req, "V", "33.6/0.95 + 0.45 + 0.30")
rec("hot_EOL_headroom_V", N * mpp[(T_HOT, True)][0] - v_req, "V")
# minimum cell count
n_min = math.ceil(v_req / mpp[(T_HOT, True)][0])
rec("N_min_buck", n_min, "cells")
rec("N17_hot_EOL_Vmp", 17 * mpp[(T_HOT, True)][0], "V")
# wing temperature at which an 18-cell EOL string loses buck headroom (linear Vmp coefficient)
t_lim = cm.T_REF + (cm.VMP0 - v_req / (N * cm.EOL_V)) / (-cm.DVMP_DT)
rec("T_limit_headroom", t_lim, "degC", "18-cell EOL Vmp = buck minimum")
rec("conv_V_rating_min", N * cells[(T_COLD, False)].pts[1] / DERATE_V, "V", "cold Voc / 0.80")
rec("str_Vmp_m60", N * mpp[(T_COLD, False)][0], "V")

# --- cells per wing and per face
cell_m2 = cm.AREA_CM2 * 1e-4
for face in ("wing_py_area_m2", "px_area_m2", "py_area_m2", "pz_area_m2"):
    rec(f"cells_fit_{face}", math.floor(sp[face] / cell_m2 + 1e-9), "cells", f"{sp[face]} m2 / {cell_m2:.6f} m2")
rec("wing_cells_used", 2 * N, "cells", "2 strings x 18")
rec("wing_cell_area_used_m2", 2 * N * cell_m2, "m2")
rec("wing_Pmp_cells_BOL28", 2 * N * mpp[(28, False)][2], "W")
rec("wing_Pmp_cells_65", 2 * N * mpp[(T_HOT, False)][2], "W")
w65_after_conv = 2 * N * mpp[(T_HOT, False)][2] * 0.97 * 0.95
rec("wing_P_65_after_mppt_harness", w65_after_conv, "W", "x0.97 MPPT x0.95 harness")
K_bol = 1361 * 0.295 * 0.85 * (1 - 0.0020 * 37) * 0.97 * 0.95
rec("wing_P_config_normal_BOL", sp["wing_py_area_m2"] * K_bol, "W", "0.120 m2 x K_BOL")
rec("implied_assembly_factor", sp["wing_py_area_m2"] * K_bol / w65_after_conv, "",
    "mismatch/assembly share of the 0.85 for the 36-cell layout")
for nc, name in ((9, "pmY"), (5, "pZ")):
    rec(f"short_string_{name}_Vmp_65_EOL", nc * mpp[(T_HOT, True)][0], "V")
    rec(f"short_string_{name}_Voc_m60", nc * cells[(T_COLD, False)].pts[1], "V")

# --- bypass diode dissipation (Si, Is 1e-8 A, n 1.3)
IS_D, N_D = 1e-8, 1.3
vt65 = cm.K_B * (T_HOT + 273.15) / cm.Q_E
vf = N_D * vt65 * math.log(cm.IMP0 / IS_D)
rec("bypass_Vf_at_Imp_65", vf, "V")
rec("bypass_P_at_Imp_65", vf * cm.IMP0, "W")

# --- one shaded cell in an 18-cell string at 65 C BOL (Fig. 5.2)
base = cells[(T_HOT, False)]


def shaded(frac):
    c = cm.Cell(base.IL * frac, base.I0, base.n, base.Rs, base.Rsh, base.T, base.pts)
    return [c] + [base] * (N - 1)


curves = {}
for label, frac, byp in (("healthy", 1.0, True), ("shade50_bypass", 0.5, True),
                         ("shade50_nobypass", 0.5, False), ("shade0_bypass", 0.02, True)):
    V, I = cm.string_iv(shaded(frac), byp, n_pts=400, vf_is=IS_D, vf_n=N_D)
    P = V * I
    k = int(np.argmax(np.where(V > 0, P, -1)))
    curves[label] = {"V": V.tolist(), "I": I.tolist()}
    rec(f"shade_{label}_Pmp", P[k], "W", f"at {V[k]:.2f} V, {I[k]:.3f} A")
    if label == "shade50_nobypass":
        # power dissipated in the shaded cell at the string's MPP current
        c0 = shaded(frac)[0]
        vrev = c0.voltage(I[k], vbr=-10.0)
        rec("shade50_nobypass_cell_V_at_mpp", vrev, "V")
    if label == "shade50_bypass":
        # local maxima on the P-V curve (multiple peaks)
        pk = [i for i in range(1, len(P) - 1) if P[i] > P[i - 1] and P[i] > P[i + 1] and V[i] > 0]
        rec("shade50_bypass_n_peaks", len(pk), "", ", ".join(f"{P[i]:.2f} W@{V[i]:.1f} V" for i in pk))
healthy_p = out["shade_healthy_Pmp"]["value"]
rec("shade50_bypass_loss_frac", 1 - out["shade_shade50_bypass_Pmp"]["value"] / healthy_p, "")
rec("shade50_nobypass_loss_frac", 1 - out["shade_shade50_nobypass_Pmp"]["value"] / healthy_p, "")
# hot-spot worst case: string at short circuit (V=0), shaded cell absorbs the rest
c0 = shaded(0.5)[0]
isc_str = None
V, I = cm.string_iv(shaded(0.5), False, n_pts=800)
i0 = int(np.argmin(abs(V)))
vcell = c0.voltage(I[i0], vbr=-10.0)
rec("hotspot_Isc_string_nobypass", I[i0], "A")
rec("hotspot_cell_V", vcell, "V")
rec("hotspot_cell_P", -vcell * I[i0], "W")

(HERE / "out").mkdir(exist_ok=True)
(HERE / "out" / "ch05_string_design.json").write_text(json.dumps({"numbers": out, "curves": curves}, indent=1))
