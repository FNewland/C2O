#!/usr/bin/env python3
"""S3 chapters 13 and 15 -- runs of the production EPS (+TCS) models, read-only.

Imports sim/tools/power_budget.py for its configuration loader, propagator,
model factory and nominal-attitude sun vector, and ticks the models with
logging.  Nothing under sim/ is modified; configuration overrides (protection
levels) are made on an in-memory copy of the configuration only.

Runs (dt 10 s, as power_budget.py):

  year     -- generation only, EOL, wings deployed and tracking, nominal attitude:
              3 orbits at each of 25 dates (every 15 days from the TLE epoch);
              orbits 2-3 are logged per tick (beta, sun fraction, sun vector in
              body axes, generation, SADA shaft angle) for the attribution of
              WE13.1.
  nominal  -- power_budget 'nominal' profile, EOL, worst-generation day (day
              345 of the sweep, as power_budget), 4 orbits, full log (SoC,
              battery V and I, bus V, generation, load, eclipse) for WE13.2.
  worst    -- power_budget 'worst' profile with the protection ladder and load
              shed disabled (in-memory override), EOL, day 345, 16 orbits, so the
              demanded load is logged unshed for WE13.2.
  comm     -- commissioning-like run, BOL, 6 days after the TLE epoch, nominal
              profile, 3 orbits, telemetry-rate log (10 s) for WE15.1.
  comm_weak-- the same with string group A 4 % weak (solar_array_partial, array A,
              magnitude 0.04), standing in for a flight array that differs from design.

Outputs: out/ch13_sim_runs.json
"""
from __future__ import annotations

import copy
import json
import math
import sys
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / "sim" / "tools"))
import power_budget as pb  # noqa: E402

OUT = HERE / "out"
OUT.mkdir(exist_ok=True)
CFG_DIR = REPO / "sim" / "configs" / "eosat1"
DT = 10.0


def k_eff_base(eps) -> float:
    """eps_basic's plane-of-array constant without illumination (W/m2)."""
    al = eps._array_losses
    temp_f = 1.0 + al.get("temp_coeff_per_c") * (al.get("array_temp_sunlit_c") - al.get("temp_ref_c"))
    loss_f = al.get("inherent_degradation") * temp_f * al.get("harness_efficiency")
    s = eps._state
    return eps._cell_eff * eps._solar_irrad * loss_f * s.mppt_efficiency * s.sa_age_factor


def sun_params(st, params):
    phase = pb.AOCSBasicModel._orbit_phase_from_geometry(st)
    if st.in_eclipse or phase is None:
        for k in (0x02B3, 0x02B4, 0x02B5, 0x0245, 0x0246, 0x0247):
            params[k] = 0.0
        return (0.0, 0.0, 0.0), phase
    bx, by, bz = pb.sun_body_nominal(st.solar_beta_deg, phase)
    params[0x02B3] = params[0x0245] = bx
    params[0x02B4] = params[0x0246] = by
    params[0x02B5] = params[0x0247] = bz
    return (bx, by, bz), phase


def run_year(cfg, epoch0, period):
    sp = cfg["eps"]["solar_panels"]
    areas = {"px": sp["px_area_m2"], "mx": sp["mx_area_m2"], "py": sp["py_area_m2"],
             "my": sp["my_area_m2"], "pz": sp["pz_area_m2"], "mz": sp["mz_area_m2"]}
    normals = {"px": (1, 0, 0), "mx": (-1, 0, 0), "py": (0, 1, 0), "my": (0, -1, 0),
               "pz": (0, 0, 1), "mz": (0, 0, -1)}
    a_w = sp["wing_py_area_m2"] + sp["wing_my_area_m2"]
    rows = []
    for d in range(0, 361, 15):
        epoch = epoch0 + timedelta(days=d)
        prop, _ = pb.build_propagator(cfg["orbit"])
        prop.reset(epoch)
        eps, _tcs = pb._make_models(cfg, eol=True)
        s = eps._state
        s.wing_py_deployed = s.wing_my_deployed = True
        k0 = k_eff_base(eps)
        params = {0x02C8: 9.0, 0x0600: 1, 0x0506: 16000, 0x0B1B: 0.0}
        n = int(3 * period / DT)
        acc = {"gen": 0.0, "rep_actual": 0.0, "rep_track": 0.0, "illum": 0.0, "n": 0,
               "beta": 0.0, "shadow_ticks": 0, "pen_ticks": 0, "slew_loss": 0.0}
        for i in range(n):
            st = prop.advance(DT)
            (bx, by, bz), _ = sun_params(st, params)
            eps.tick(DT, st, params)
            if i * DT < period:
                continue
            illum = float(st.sun_fraction) if not st.in_eclipse else 0.0
            body = sum(areas[f] * max(0.0, normals[f][0] * bx + normals[f][1] * by + normals[f][2] * bz)
                       for f in areas)
            th = math.radians(s.solar_array_drive_angle)
            wing_act = a_w * max(0.0, math.cos(th) * bx + math.sin(th) * bz)
            wing_trk = a_w * math.sqrt(max(0.0, 1.0 - by * by)) if (bx or by or bz) else 0.0
            acc["gen"] += s.power_gen_w
            acc["rep_actual"] += k0 * illum * (body + wing_act)
            acc["rep_track"] += k0 * illum * (body + wing_trk)
            acc["slew_loss"] += k0 * illum * (wing_trk - wing_act)
            acc["illum"] += illum
            acc["beta"] += st.solar_beta_deg
            acc["shadow_ticks"] += 1 if illum < 1.0 else 0
            acc["pen_ticks"] += 1 if 0.0 < illum < 1.0 else 0
            acc["n"] += 1
        m = acc["n"]
        rows.append({"day": d, "date": epoch.date().isoformat(), "beta_deg": acc["beta"] / m,
                     "sun_frac_mean": acc["illum"] / m, "shadow_frac": acc["shadow_ticks"] / m,
                     "penumbra_frac": acc["pen_ticks"] / m,
                     "gen_sim_W": acc["gen"] / m, "rep_actual_W": acc["rep_actual"] / m,
                     "rep_track_W": acc["rep_track"] / m, "slew_loss_W": acc["slew_loss"] / m,
                     "k_eff_W_m2": k0})
        print(f"day {d:3d} beta {acc['beta']/m:6.2f} gen {acc['gen']/m:6.3f} "
              f"replica {acc['rep_actual']/m:6.3f} tracked {acc['rep_track']/m:6.3f} "
              f"illum {acc['illum']/m:.4f} penumbra {acc['pen_ticks']/m:.4f}")
    return rows


class LogEPS(pb.EPSBasicModel):
    log = None

    def tick(self, dt, orbit_state, shared_params):
        super().tick(dt, orbit_state, shared_params)
        s = self._state
        if LogEPS.log is not None:
            LogEPS.log.append((s.bat_soc_pct, s.bat_voltage, s.bat_current, s.bus_voltage,
                               s.power_gen_w, s.power_cons_w, 1 if s.in_eclipse else 0,
                               s.sa_a_current, s.sa_b_current,
                               s.sa_wing_currents.get("py", 0.0), s.sa_wing_currents.get("my", 0.0),
                               float(getattr(orbit_state, "sun_fraction", 0.0)),
                               orbit_state.solar_beta_deg, s.solar_array_drive_angle,
                               shared_params.get(0x02B3, 0.0), shared_params.get(0x02B4, 0.0),
                               shared_params.get(0x02B5, 0.0)))


FIELDS = ["soc", "vbat", "ibat", "vbus", "gen", "cons", "ecl", "ia", "ib", "iwpy", "iwmy",
          "sunfrac", "beta", "sada", "sx", "sy", "sz"]


def run_logged(cfg, profile, epoch, orbits, eol, no_shed=False, inject=None):
    cfg2 = copy.deepcopy(cfg)
    if no_shed:
        bp = cfg2["simulation"]["eps"]["bus_protection"]
        for k in ("uv_v", "eps_safe_v", "aocs_safe_v", "cascade_v"):
            bp[k] = 5.0
        cfg2["simulation"]["eps"]["load_shed"]["levels_v"] = {k: 5.0 for k in
                                                              cfg2["simulation"]["eps"]["load_shed"]["levels_v"]}
    orig = pb.EPSBasicModel
    orig_make = pb._make_models
    pb.EPSBasicModel = LogEPS
    LogEPS.log = []
    if inject is not None:
        def _mk(c, e):
            eps, tcs = orig_make(c, e)
            eps.inject_failure(inject[0], inject[1], **inject[2])
            return eps, tcs
        pb._make_models = _mk
    try:
        cstats = pb.contact_stats(cfg2["orbit"], cfg2["simulation"], epoch)
        res = pb.run_profile(cfg2, profile, epoch, orbits, eol, cstats)
    finally:
        pb.EPSBasicModel = orig
        pb._make_models = orig_make
    log = LogEPS.log
    LogEPS.log = None
    trace = {f: [row[i] for row in log] for i, f in enumerate(FIELDS)}
    trace["t_s"] = [i * DT for i in range(len(log))]
    res.pop("line_avg_w", None)
    return {"profile": profile, "epoch": epoch.isoformat(), "orbits": orbits, "eol": eol,
            "no_shed": no_shed, "summary": res, "trace": trace}


def main():
    cfg = pb.load_configs(CFG_DIR)
    _prop, epoch0 = pb.build_propagator(cfg["orbit"])
    period = pb.orbit_period_s(cfg["orbit"])
    out = {"period_s": period, "epoch0": epoch0.isoformat(), "dt_s": DT}
    out["year"] = run_year(cfg, epoch0, period)
    out["nominal"] = run_logged(cfg, "nominal", epoch0 + timedelta(days=345), 4, True)
    print("nominal", {k: round(v, 3) for k, v in out["nominal"]["summary"].items() if isinstance(v, float)})
    out["worst"] = run_logged(cfg, "worst", epoch0 + timedelta(days=345), 16, True, no_shed=True)
    print("worst  ", {k: round(v, 3) for k, v in out["worst"]["summary"].items() if isinstance(v, float)})
    out["comm"] = run_logged(cfg, "nominal", epoch0 + timedelta(days=6), 3, False)
    print("comm   ", {k: round(v, 3) for k, v in out["comm"]["summary"].items() if isinstance(v, float)})
    out["comm_weak"] = run_logged(cfg, "nominal", epoch0 + timedelta(days=6), 3, False,
                                  inject=("solar_array_partial", 0.04, {"array": "A"}))
    print("comm_weak", {k: round(v, 3) for k, v in out["comm_weak"]["summary"].items() if isinstance(v, float)})
    (OUT / "ch13_sim_runs.json").write_text(json.dumps(out))
    print("wrote out/ch13_sim_runs.json")


if __name__ == "__main__":
    main()
