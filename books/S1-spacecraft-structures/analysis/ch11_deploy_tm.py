#!/usr/bin/env python3
"""S1 Ch. 11 -- WE 11.4 telemetry: what a nominal and a failed wing deployment look like in
EOSAT-1 housekeeping, generated with the production EPS model of the simulator
(smo_simulator.models.eps_basic.EPSBasicModel) driven the same way sim/tools/power_budget.py
drives it (nominal nadir hold, sun vector from the canonical TLE). Two runs: both wings
deployed nominally; the -Y wing deploys (status bit set) but produces nothing, represented by
the model's solar_panel_loss failure on the -Y face injected when its deploy command is sent.
Nothing in sim/ is modified. Writes analysis/out/ch11_deploy_tm.json (cached time series).
"""
from __future__ import annotations

import sys

from ch09_psd import CFG, REPO, save

sys.dont_write_bytecode = True  # do not leave __pycache__ in design/ or sim/ (reviewer change)
sys.path.insert(0, str(REPO / "sim" / "tools"))
import power_budget as pb  # noqa: E402
from smo_simulator.models.aocs_basic import AOCSBasicModel  # noqa: E402


def run(fail_my: bool, t_end=3600.0, dt=5.0, t_py=600.0, t_my=700.0):
    cfg = pb.load_configs(CFG)
    prop, epoch = pb.build_propagator(cfg["orbit"])
    eps, tcs = pb._make_models(cfg, eol=False)
    s = eps._state
    s.wing_py_deployed = s.wing_my_deployed = False
    s.bat_soc_pct = 70.0
    s._prev_soc = 70.0
    for line in ("aocs_wheels", "htr_bat", "htr_obc"):
        s.power_lines[line] = True
    params = {0x0600: 0, 0x02C8: pb.AOCS_MODE_POWER_W["nominal"], 0x0B1B: 0.0, 0x0506: 16000}
    rec = {"t": [], "wing_py_A": [], "wing_my_A": [], "gen_W": [], "status": [], "eclipse": []}
    injected = False
    t = 0.0
    while t < t_end:
        st = prop.advance(dt)
        phase = AOCSBasicModel._orbit_phase_from_geometry(st)
        if st.in_eclipse or phase is None:
            v = (0.0, 0.0, 0.0)
        else:
            v = pb.sun_body_nominal(st.solar_beta_deg, phase)
        params[0x02B3], params[0x02B4], params[0x02B5] = v
        params[0x0245], params[0x0246], params[0x0247] = v
        if abs(t - t_py) < dt / 2:
            eps.handle_command({"command": "deploy_wing", "wing": "py"})
        if abs(t - t_my) < dt / 2:
            eps.handle_command({"command": "deploy_wing", "wing": "my"})
            if fail_my:      # dead -Y string/harness: the face (wing and body cells) delivers nothing
                eps.inject_failure("solar_panel_loss", magnitude=1.0, face="my")
                injected = True
        eps.tick(dt, st, params)
        tcs.tick(dt, st, params)
        if fail_my and s.wing_my_deployed and not injected:
            eps.inject_failure("solar_panel_loss", magnitude=1.0, face="my")
            injected = True
        rec["t"].append(t)
        rec["wing_py_A"].append(s.sa_wing_currents.get("py", 0.0))
        rec["wing_my_A"].append(s.sa_wing_currents.get("my", 0.0))
        rec["gen_W"].append(s.power_gen_w)
        rec["status"].append(int(s.wing_py_deployed) + 2 * int(s.wing_my_deployed))
        rec["eclipse"].append(bool(st.in_eclipse))
        t += dt
    return rec


def main():
    res = {"nominal": run(False), "failed_my": run(True)}
    for k, r in res.items():
        sun = [i for i, e in enumerate(r["eclipse"]) if not e and r["t"][i] > 800]
        if sun:
            i = sun[len(sun) // 2]
            r["sample"] = {"t": r["t"][i], "py": r["wing_py_A"][i], "my": r["wing_my_A"][i], "gen": r["gen_W"][i],
                           "status": r["status"][i]}
    save("ch11_deploy_tm", res)
    return res


if __name__ == "__main__":
    r = main()
    for k, v in r.items():
        print(k, v.get("sample"), "eclipse frac", sum(v["eclipse"]) / len(v["eclipse"]))
