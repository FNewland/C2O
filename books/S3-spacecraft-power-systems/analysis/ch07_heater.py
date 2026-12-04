#!/usr/bin/env python3
"""S3 ch. 7 -- battery heater sizing and duty (WE7.3, Fig. 7.4).

Lumped battery node (tcs.yaml): C = 540 J/K, G = 0.25 W/K to the +Y wall
(panel_py) and 0.05 W/K to the structure; thermostat heater 8 W, ON below
5 C, OFF above 10 C; internal heat I^2 R + (1 - eta_c) P_charge.

Boundary temperatures (panel_py, structure) and battery current are taken
from a run of the production simulator (sim/tools/power_budget.py
run_profile, nominal profile, 3-year EOL, worst-generation and longest-eclipse
days, 12 orbits), recorded tick by tick through a subclass of the TCS model
(read-only use).  The book's own explicit integrator then predicts the battery
temperature and heater duty; the simulator's heater line average is the check.
A cold case shifts both boundaries by -10 K [ASSUMPTION, pending S2's cold
case] and the internal heat uses the config R (0.05 ohm) and EXT-S3-05 (0.32 ohm).
"""
from __future__ import annotations

import json
import sys
from datetime import timedelta

import numpy as np
import yaml

import ch05_orbit_power as op

SIM = op.REPO / "sim"
sys.path.insert(0, str(SIM / "tools"))
import power_budget as pb  # noqa: E402

tcs_cfg = yaml.safe_load((SIM / "configs/eosat1/subsystems/tcs.yaml").read_text())
C, G1, G2 = 540.0, 0.25, 0.05
P_H, T_ON, T_OFF = 8.0, 5.0, 10.0
ETA_C = op.eps["battery"]["charge_efficiency"]
out = {}


def rec(k, v, unit, note=""):
    out[k] = {"value": float(v), "unit": unit, "note": note}
    print(f"{k:<44s} {v:>9.4g} {unit:<4s} {note}")


log = []
_TCS = pb.TCSBasicModel


class RecTCS(_TCS):
    _eps = None

    def tick(self, dt, orbit_state, shared_params):
        super().tick(dt, orbit_state, shared_params)
        s = self._state
        e = RecTCS._eps
        log.append((self.node_temperature("panel_py"), self.node_temperature("structure"),
                    s.temp_battery, bool(s.htr_battery),
                    e._state.bat_current if e else 0.0, e._state.bus_voltage if e else 30.0,
                    bool(getattr(orbit_state, "in_eclipse", False))))


_orig_make = pb._make_models


def make(cfg, eol):
    e, t = _orig_make(cfg, eol)
    t.__class__ = RecTCS
    RecTCS._eps = e
    return e, t


cfg = pb.load_configs(SIM / "configs" / "eosat1")
_, epoch = pb.build_propagator(cfg["orbit"])
sweep = pb.beta_sweep(cfg["orbit"], epoch, days=365)
cstats = pb.contact_stats(cfg["orbit"], cfg["simulation"], epoch)
picks = {"worst_beta": max(sweep, key=lambda x: abs(x["beta_deg"])),
         "max_eclipse": max(sweep, key=lambda x: x["eclipse_fraction"])}
DT = 10.0
traces = {}
pb._make_models = make
try:
    for nm, pk in picks.items():
        log.clear()
        r = pb.run_profile(cfg, "nominal", epoch + timedelta(days=pk["day"]), 12, True, cstats)
        L = np.array([[np.nan if v is None else float(v) for v in row] for row in log])
        n_orb = int(round(op.T_MIN * 60 / DT))
        L2 = L[-2 * n_orb:]                       # last two orbits (settled)
        rec(f"sim_{nm}_htr_line_avg_W", r["line_avg_w"].get("htr_bat", 0.0), "W", "12-orbit line average")
        rec(f"sim_{nm}_htr_duty_last2", L2[:, 3].mean(), "", "fraction of ticks heater ON")
        rec(f"sim_{nm}_Tbat_min", L2[:, 2].min(), "degC")
        rec(f"sim_{nm}_Tbat_max", L2[:, 2].max(), "degC")
        rec(f"sim_{nm}_Tpy_mean", L2[:, 0].mean(), "degC")
        rec(f"sim_{nm}_Tpy_min", L2[:, 0].min(), "degC")
        rec(f"sim_{nm}_Tpy_max", L2[:, 0].max(), "degC")
        rec(f"sim_{nm}_htr_avg_last2_W", 8.0 * L2[:, 3].mean(), "W")
        rec(f"sim_{nm}_Tstr_mean", L2[:, 1].mean(), "degC")
        traces[nm] = L
finally:
    pb._make_models = _orig_make


def integrate(L, dT_bound=0.0, R=0.05, T0=None):
    """Explicit Euler with the thermostat; returns T series and heater state."""
    T = L[0, 2] if T0 is None else T0
    on = False
    Ts, Hs = [], []
    for tpy, tst, _, _, ib, vb, _ in L:
        q_int = ib ** 2 * R + ((1 - ETA_C) * ib * vb if ib > 0 else 0.0)
        if T < T_ON:
            on = True
        elif T > T_OFF:
            on = False
        q = G1 * (tpy + dT_bound - T) + G2 * (tst + dT_bound - T) + q_int + (P_H if on else 0.0)
        T += q * DT / C
        Ts.append(T)
        Hs.append(on)
    return np.array(Ts), np.array(Hs)


n_orb = int(round(op.T_MIN * 60 / DT))
fig = {}
for nm, L in traces.items():
    Ts, Hs = integrate(L)
    rec(f"book_{nm}_htr_duty_last2", Hs[-2 * n_orb:].mean(), "")
    rec(f"book_{nm}_htr_avg_W", P_H * Hs[-2 * n_orb:].mean(), "W")
    rec(f"book_{nm}_Tbat_min", Ts[-2 * n_orb:].min(), "degC")
    rec(f"book_{nm}_rms_vs_sim_K", float(np.sqrt(np.nanmean((Ts - L[:, 2]) ** 2))), "K")
    for R, tag in ((0.05, "cfgR"), (0.32, "ext05R")):
        Tc, Hc = integrate(L, -10.0, R)
        rec(f"cold_{nm}_{tag}_htr_avg_W", P_H * Hc[-2 * n_orb:].mean(), "W", "boundaries -10 K")
        rec(f"cold_{nm}_{tag}_Tbat_min", Tc[-2 * n_orb:].min(), "degC")
    fig[nm] = {"t_min": (np.arange(len(L)) * DT / 60).tolist(), "T_sim": L[:, 2].tolist(),
               "T_book": Ts.tolist(), "H_sim": L[:, 3].tolist(), "H_book": Hs.astype(float).tolist(),
               "ecl": L[:, 6].tolist(), "T_py": L[:, 0].tolist(), "T_cold": integrate(L, -10.0, 0.05)[0].tolist()}
# heater authority (steady state, heater on continuously, no internal heat)
G = G1 + G2
rec("authority_8W_K", P_H / G, "K", "8 W / 0.30 W/K")
rec("authority_6W_K", 6.0 / G, "K", "BPX integral 6 W heater")
rec("time_const_min", C / G / 60, "min", "C/G")
# minimum sink temperature at which an 8 W heater still holds 5 C (steady, no internal heat)
rec("min_sink_hold_5C", T_ON - P_H / G, "degC")
rec("min_sink_hold_5C_6W", T_ON - 6.0 / G, "degC")
json.dump({"numbers": out, "fig": fig}, open(op.HERE / "out" / "ch07_heater.json", "w"))
