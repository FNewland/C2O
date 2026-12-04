#!/usr/bin/env python3
"""S3 ch. 8 -- direct energy transfer against series MPPT over one EOSAT-1 orbit (WE8.1).

Per wing string (cells of ch05_cell_model, EXT-S3-01/02/09), tracked wing
(irradiance x cos beta, photocurrent scaled with irradiance), worst-generation
day, 3-year EOL and BOL.  Time histories of wing temperature and bus voltage
come from a run of the production simulator (power_budget.run_profile, nominal
profile, read-only): the thermal network's wing_py node temperature (used as
the provisional S2 wing temperature, EXT-S3-07) and the EPS bus voltage.

  DET  : string clamped at V_bus + V_block + V_harn; delivered P = I(V_string) x V_bus
  MPPT : delivered P = eta_conv x (P_mp - I_mp (V_block + V_harn)), eta_conv 0.97 (eps_basic)
  DET with the best string length N (scan 12-18 cells) for a fair comparison.
Also: shunt power a DET regulator must absorb at BOL with a full battery,
and the over-voltage the cold string presents at eclipse exit.
"""
from __future__ import annotations

import json
import math
import sys
from datetime import timedelta

import numpy as np

import ch05_cell_model as cm
import ch05_orbit_power as op

SIM = op.REPO / "sim"
sys.path.insert(0, str(SIM / "tools"))
import power_budget as pb  # noqa: E402

V_BLOCK, V_HARN = 0.45, 0.30
ETA_BUCK = 0.97
DT = 10.0
out = {}


def rec(k, v, unit, note=""):
    out[k] = {"value": float(v), "unit": unit, "note": note}
    print(f"{k:<42s} {v:>9.4g} {unit:<4s} {note}")


# ---------- simulator run: wing temperature and bus voltage histories
log = []
_TCS = pb.TCSBasicModel


class RecTCS(_TCS):
    _eps = None

    def tick(self, dt, orbit_state, shared_params):
        super().tick(dt, orbit_state, shared_params)
        e = RecTCS._eps
        log.append((self.node_temperature("wing_py"), self.node_temperature("wing_my"),
                    e._state.bus_voltage, float(getattr(orbit_state, "sun_fraction", 0.0)
                                               if hasattr(orbit_state, "sun_fraction") else
                                               (0.0 if orbit_state.in_eclipse else 1.0)),
                    e._state.bat_soc_pct))


_orig = pb._make_models


def make(cfg, eol):
    e, t = _orig(cfg, eol)
    t.__class__ = RecTCS
    RecTCS._eps = e
    return e, t


cfg = pb.load_configs(SIM / "configs" / "eosat1")
_, epoch = pb.build_propagator(cfg["orbit"])
sweep = pb.beta_sweep(cfg["orbit"], epoch, days=365)
cstats = pb.contact_stats(cfg["orbit"], cfg["simulation"], epoch)
worst = max(sweep, key=lambda x: abs(x["beta_deg"]))
pb._make_models = make
try:
    pb.run_profile(cfg, "nominal", epoch + timedelta(days=worst["day"]), 8, True, cstats)
finally:
    pb._make_models = _orig
L = np.array(log)
n_orb = int(round(op.T_MIN * 60 / DT))
L = L[-n_orb:]                                   # last (settled) orbit
Tw = 0.5 * (L[:, 0] + L[:, 1])
Vb = L[:, 2]
lit = L[:, 3]
rec("sim_wing_T_min", Tw[lit > 0.5].min(), "degC", "sunlit, settled orbit")
rec("sim_wing_T_max", Tw.max(), "degC")
rec("sim_wing_T_sunlit_mean", Tw[lit > 0.5].mean(), "degC", "eps.yaml array_temp_sunlit_c = 65")
rec("sim_wing_T_eclipse_min", Tw.min(), "degC", "EXT-S3-07 assumes -60")
rec("sim_bus_V_min", Vb.min(), "V")
rec("sim_bus_V_max", Vb.max(), "V")
rec("sim_bus_V_sunlit_mean", Vb[lit > 0.5].mean(), "V")
cosb = math.cos(math.radians(worst["beta_deg"]))

# ---------- cell curves on a temperature grid (refit per 5 K, interpolate)
Tgrid = np.arange(math.floor(Tw.min() / 5) * 5 - 5, math.ceil(max(Tw.max(), 70) / 5) * 5 + 5, 5.0)
cache = {}


def cell(T, eol):
    key = (round(T), eol)          # 1 K grid
    if key not in cache:
        c = cm.cell_at(key[0], eol)
        c = cm.Cell(c.IL * cosb, c.I0, c.n, c.Rs, c.Rsh, c.T, c.pts)   # tracked wing at cos(beta)
        vmp, imp, pmp = c.mpp()
        cache[key] = (c, vmp, imp, pmp)
    return cache[key]


def orbit_energy(N, eol, mode, vbus=None):
    e = 0.0
    trace = []
    for T, vb, sf in zip(Tw, Vb if vbus is None else np.full_like(Vb, vbus), lit):
        if sf < 0.5:
            trace.append(0.0)
            continue
        c, vmp, imp, pmp = cell(T, eol)
        if mode == "mppt":
            p = ETA_BUCK * (N * pmp - imp * (V_BLOCK + V_HARN))
        else:
            vs = vb + V_BLOCK + V_HARN
            vcell = vs / N
            i = c.current(vcell) if vcell < c.pts[1] else 0.0
            p = max(0.0, i) * vb
        e += p * DT
        trace.append(p)
    return e / 3600.0, trace


res = {}
for life, eol in (("EOL", True), ("BOL", False)):
    e_mppt, tr_m = orbit_energy(18, eol, "mppt")
    e_det18, tr_d = orbit_energy(18, eol, "det")
    rec(f"E_mppt18_{life}_Wh", e_mppt, "Wh", "per string per orbit")
    rec(f"E_det18_{life}_Wh", e_det18, "Wh")
    best = None
    for N in range(12, 19):
        eN, trN = orbit_energy(N, eol, "det")
        rec(f"E_det{N}_{life}_Wh", eN, "Wh")
        # DET normalised per cell (equal array area)
        if best is None or eN / N > best[1] / best[0]:
            best = (N, eN, trN)
    rec(f"det_best_N_{life}", best[0], "cells", "max energy per cell")
    gain_same = e_mppt / e_det18 - 1
    gain_area = (e_mppt / 18) / (best[1] / best[0]) - 1
    rec(f"mppt_gain_vs_det18_{life}", gain_same, "")
    rec(f"mppt_gain_vs_bestdet_per_cell_{life}", gain_area, "", "equal cell count")
    res[life] = {"mppt": tr_m, "det18": tr_d, "det_best": best[2], "N_best": best[0]}

# sensitivity: bus held low (deep-discharge recovery, 28.8 V and 26.0 V), EOL
for vbus in (28.8, 26.0):
    em, _ = orbit_energy(18, True, "mppt", vbus)
    ed = {N: orbit_energy(N, True, "det", vbus)[0] for N in (14, 15, 16, 17, 18)}
    nb = max(ed, key=lambda n: ed[n] / n)
    rec(f"E_mppt18_EOL_bus{vbus}_Wh", em, "Wh")
    rec(f"E_det16_EOL_bus{vbus}_Wh", ed[16], "Wh")
    rec(f"det_best_N_EOL_bus{vbus}", nb, "cells")
    rec(f"mppt_gain_vs_det16_per_cell_EOL_bus{vbus}", (em / 18) / (ed[16] / 16) - 1, "")
# EOSAT-1 config temperature (65 C constant) instead of the network's wing temperature
Tw_save = Tw.copy()
Tw[:] = 65.0
em65, _ = orbit_energy(18, True, "mppt")
ed65 = orbit_energy(16, True, "det")[0]
Tw[:] = Tw_save
rec("E_mppt18_EOL_65C_Wh", em65, "Wh")
rec("E_det16_EOL_65C_Wh", ed65, "Wh")
rec("mppt_gain_vs_det16_per_cell_EOL_65C", (em65 / 18) / (ed65 / 16) - 1, "")
# limiting case: if the bus sat exactly at Vmp - drops, DET = MPPT / 0.97 (minus nothing)
c, vmp, imp, pmp = cell(65, True)
vb_star = 18 * vmp - V_BLOCK - V_HARN
p_det = c.current(vmp) * vb_star
p_m = ETA_BUCK * (18 * pmp - imp * (V_BLOCK + V_HARN))
rec("limit_det_over_mppt_at_vmp", p_det / p_m, "", "expect 1/0.97 = 1.0309")

# shunt power for DET at BOL, full battery (bus 33.4 V), nominal sunlit load share
c, vmp, imp, pmp = cell(round(Tw[lit > 0.5].mean()), False)
i_full = c.current((33.4 + V_BLOCK + V_HARN) / 16)
rec("det16_wing_string_I_full_bus_A", i_full, "A")
# whole wing pair (4 strings): power available at 33.4 V vs sunlit load 22.9 W (body faces cover part)
p_avail = 4 * i_full * 33.4
rec("det16_wings_P_at_full_bus_W", p_avail, "W")
rec("det_shunt_P_full_battery_W", p_avail - 22.9, "W", "if the body faces carry nothing; upper bound")
# cold eclipse exit: string Voc on the simulator's wing minimum and on EXT-S3-07
for T, tag in ((Tw.min(), "sim"), (-60.0, "ext07")):
    voc = cm.points(T, False)[1]
    rec(f"str18_Voc_cold_{tag}_V", 18 * voc, "V", f"T = {T:.1f} C")
json.dump({"numbers": out, "trace": {"t_min": (np.arange(len(Tw)) * DT / 60).tolist(), "Tw": Tw.tolist(),
                                     "Vb": Vb.tolist(), "lit": lit.tolist(),
                                     **{f"{k}_{life}": v for life, d in res.items() for k, v in d.items() if k != "N_best"}},
           "N_best": {life: d["N_best"] for life, d in res.items()}},
          open(op.HERE / "out" / "ch08_det_vs_mppt.json", "w"))
