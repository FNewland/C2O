#!/usr/bin/env python3
"""S3 chapter 11 -- drive the production EPS + TCS models with failure injections.

Reads only. Imports sim/tools/power_budget.py for its configuration loader,
propagator, model factory and nominal-attitude sun vector, then ticks the
models (dt 10 s, 3-year EOL, worst-generation beta epoch day 345 as in
power_budget's sweep) through cases the budget tool does not run:

  cell   -- nominal profile with one battery cell failed (eps_basic models it
            as a fixed -3.7 V offset on the battery voltage), from 90 % SoC.
  string -- nominal profile with string group A lost (solar_array_partial,
            array A, magnitude 1.0: +X, +Y, +Z faces and the +Y wing).
  deep   -- recovery from 12 % SoC in a survival configuration: payload,
            cooler, TX off; AOCS billed at COARSE_SUN 4 W; heaters on
            thermostat. Generation uses the nominal-attitude sun vector (the
            harness has no sun-pointing law), so it is the nadir-attitude
            generation, a conservative stand-in for sun pointing.
TX: off in 'deep'; for 'cell' and 'string' the LOW tier is billed on the
contact windows plus the 300 s hold, without the 25 % commanding duty.

Outputs: out/ch11_sim_runs.json (summary + traces every 60 s).
"""
from __future__ import annotations

import json
import sys
from datetime import timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / "sim" / "tools"))
import power_budget as pb  # noqa: E402

OUT = HERE / "out"
OUT.mkdir(exist_ok=True)
CFG_DIR = REPO / "sim" / "configs" / "eosat1"


def run(case: str, orbits: int, soc0: float):
    cfg = pb.load_configs(CFG_DIR)
    prop, epoch0 = pb.build_propagator(cfg["orbit"])
    epoch = epoch0 + timedelta(days=345)
    prop.reset(epoch)
    period = pb.orbit_period_s(cfg["orbit"])
    eps, tcs = pb._make_models(cfg, eol=True)
    s = eps._state
    s.wing_py_deployed = s.wing_my_deployed = True
    s.bat_soc_pct = s._prev_soc = soc0
    for line in ("aocs_wheels", "htr_bat", "htr_obc"):
        s.power_lines[line] = True
    survival = case == "deep"
    s.power_lines["payload"] = not survival
    s.power_lines["fpa_cooler"] = False
    if case == "cell":
        eps.inject_failure("bat_cell", 1.0)
    if case == "string":
        eps.inject_failure("solar_array_partial", 1.0, array="A")
    prop2, _ = pb.build_propagator(cfg["orbit"])
    prop2.reset(epoch)
    total = orbits * period
    wins = prop2.contact_windows(duration_s=total + 3600, step_s=10.0)
    from datetime import datetime
    tx = [((datetime.fromisoformat(w["aos"]) - epoch).total_seconds(),
           (datetime.fromisoformat(w["los"]) - epoch).total_seconds() + 300.0) for w in wins]
    params = {}
    dt = 10.0
    trace = []
    gen_i = cons_i = 0.0
    uv_ticks = 0
    shed_events = 0
    prev_stage = 0
    bus_min = 99.0
    orbit_min = {}
    first_uv = None
    for i in range(int(total / dt)):
        t = i * dt
        st = prop.advance(dt)
        phase = pb.AOCSBasicModel._orbit_phase_from_geometry(st)
        if st.in_eclipse or phase is None:
            for k in (0x02B3, 0x02B4, 0x02B5, 0x0245, 0x0246, 0x0247):
                params[k] = 0.0
        else:
            bx, by, bz = pb.sun_body_nominal(st.solar_beta_deg, phase)
            params[0x02B3] = params[0x0245] = bx
            params[0x02B4] = params[0x0246] = by
            params[0x02B5] = params[0x0247] = bz
        s.power_lines["ttc_tx"] = (not survival) and any(a <= t <= b for a, b in tx)
        params[0x0506] = 16000
        params[0x0600] = 0 if survival else 1
        params[0x02C8] = 4.0 if survival else 9.0
        params[0x0B1B] = 0.0
        tcs._state.cooler_fpa = False
        eps.tick(dt, st, params)
        tcs.tick(dt, st, params)
        gen_i += s.power_gen_w * dt
        cons_i += s.power_cons_w * dt
        if s.uv_flag:
            uv_ticks += 1
            if first_uv is None:
                first_uv = t
        if s.load_shed_stage > prev_stage:
            shed_events += 1
        prev_stage = s.load_shed_stage
        bus_min = min(bus_min, s.bus_voltage)
        k = int(t // period)
        orbit_min[k] = min(orbit_min.get(k, 100.0), s.bat_soc_pct)
        if i % 6 == 0:
            trace.append((t, s.bat_soc_pct, s.bus_voltage, s.power_gen_w, s.power_cons_w,
                          int(s.load_shed_stage), int(st.in_eclipse)))
    return {"case": case, "orbits": orbits, "soc0": soc0,
            "gen_avg_W": gen_i / total, "load_avg_W": cons_i / total,
            "uv_fraction": uv_ticks * dt / total, "first_uv_s": first_uv,
            "shed_events": shed_events, "bus_min_V": bus_min,
            "soc_end": s.bat_soc_pct, "orbit_mins": [orbit_min[k] for k in sorted(orbit_min)],
            "lines_on_end": {k: v for k, v in s.power_lines.items()},
            "period_s": period, "trace": trace}


def main():
    runs = [run("cell", 4, 90.0), run("string", 16, 90.0), run("deep", 12, 12.0)]
    (OUT / "ch11_sim_runs.json").write_text(json.dumps(runs))
    for r in runs:
        print(f"{r['case']:7s} gen {r['gen_avg_W']:.2f} W load {r['load_avg_W']:.2f} W "
              f"UV fraction {r['uv_fraction']:.3f} first UV {r['first_uv_s']} s shed events {r['shed_events']} "
              f"bus min {r['bus_min_V']:.2f} V SoC end {r['soc_end']:.1f} % orbit mins "
              f"{[round(x, 1) for x in r['orbit_mins']]}")
        print("   lines on at end:", {k: v for k, v in r["lines_on_end"].items() if v})
        if r["case"] == "deep":
            per = r["period_s"]
            for thr in (30.0, 45.8, 51.0):
                t_hit = next((x[0] for x in r["trace"] if x[1] >= thr), None)
                print(f"   SoC reaches {thr} % at {t_hit/3600 if t_hit else None} h "
                      f"({t_hit/per if t_hit else None} orbits)")


if __name__ == "__main__":
    main()
