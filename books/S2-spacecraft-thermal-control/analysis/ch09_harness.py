#!/usr/bin/env python3
"""S2 chapters 9-12: EOSAT-1 thermal-network harness (shared by ch09-ch12 scripts).

Builds the 16-node EOSAT-1 network from ``sim/configs/eosat1/subsystems/tcs.yaml``
with the simulator's own parser and flux routine (``thermal_network.py``, loaded
by file path so no simulator package start-up runs), and integrates it with an
independent vectorised numpy integrator written here, with thermostats, duty
limits, heater failures and instructor-style cold soaks.

Geometry is idealised and stated: circular orbit at 513 km, cylindrical shadow,
attitude laws
  * ``nadir``      the nominal hold, -Z at nadir, Sun on -Y for negative beta
                    (the body-frame Sun vector of ``00_baseline_check.py``);
  * ``sun_x``      COARSE_SUN safe hold, +X at the Sun, body Z towards the
                    orbit-normal component  [ASSUMPTION: roll about the Sun line];
  * ``tumble``     no attitude control (AOCS line off): orientation averages
                    1/4 for the Sun and (1 - cos rho)/2 for the Earth, as the
                    simulator uses when it has no attitude.
Wings deployed, SADA tracking the Sun in the body x-z plane.

Electrical extraction: each cell face delivers K_BOL x S/1361 x A_cell x cos(i)
at its maximum power point; the whole array's delivered energy is scaled so
that, orbit-averaged, it equals the electrical load (battery state of charge
periodic). Unused array capability stays in the panels as heat.

Run alone, the harness reproduces the simulator engine cases of
docs/plan_2026-11/OBC_THERMAL_ANALYSIS.md section 8.1 and prints the comparison.
"""
from __future__ import annotations

import importlib.util
import sys
sys.dont_write_bytecode = True  # no __pycache__ outside the volume
import json
import math
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
TN_PATH = REPO / "sim/packages/smo-simulator/src/smo_simulator/models/thermal_network.py"

_spec = importlib.util.spec_from_file_location("s2_thermal_network", TN_PATH)
tn = importlib.util.module_from_spec(_spec)
import sys as _sys
_sys.modules["s2_thermal_network"] = tn
_spec.loader.exec_module(tn)

SIGMA = tn.SIGMA
K0 = 273.15
RE = 6378.137                  # km, as tcs_basic._geometry uses
H_KM = 513.0
H_RATIO = (RE + H_KM) / RE


def load(p: str) -> dict:
    with open(CFG / p, encoding="utf-8") as f:
        return yaml.safe_load(f)


TCS = load("subsystems/tcs.yaml")
EPS = load("subsystems/eps.yaml")
ORBIT = load("orbit.yaml")
PERIOD_S = 86400.0 / float(ORBIT["tle_line2"][52:63])

NET, INIT = tn.build_network(TCS["network"])
NAMES = NET.names
IDX = NET.index
N = len(NAMES)
CAP = np.array(NET.cap)

# Conduction and internal-radiation Laplacians
LG = np.zeros((N, N))
for i, j, g in NET.conductors:
    LG[i, i] -= g; LG[j, j] -= g; LG[i, j] += g; LG[j, i] += g
LR = np.zeros((N, N))
for i, j, ea in NET.radiators:
    LR[i, i] -= ea; LR[j, j] -= ea; LR[i, j] += ea; LR[j, i] += ea

HEATERS = {h["name"]: h for h in TCS["heaters"]}
HEATER_NODE = TCS["network"]["heater_nodes"]

ENV = {"nominal": {"solar_flux_w_m2": 1361.0, "albedo": 0.30, "earth_ir_w_m2": 237.0},
       "hot": {"solar_flux_w_m2": 1414.0, "albedo": 0.35, "earth_ir_w_m2": 261.0},
       "cold": {"solar_flux_w_m2": 1322.0, "albedo": 0.25, "earth_ir_w_m2": 218.0}}

al = EPS["array_losses"]
K_BOL = (1361 * EPS["cell_efficiency"] * al["inherent_degradation"]
         * (1 + al["temp_coeff_per_c"] * (al["array_temp_sunlit_c"] - al["temp_ref_c"]))
         * 0.97 * al["harness_efficiency"])
CELL_AREA = {f: EPS["solar_panels"][f"{f}_area_m2"] for f in
             ("px", "mx", "py", "my", "pz", "mz", "wing_py", "wing_my")}


def node_g_sum(name: str) -> float:
    i = IDX[name]
    return -LG[i, i]


# ─────────────────────────────────────────────────────────────────────────
# Geometry and absorbed flux around one orbit
# ─────────────────────────────────────────────────────────────────────────

def geometry(attitude: str, beta_deg: float, u: float):
    """(sun_body, nadir_body, lit, albedo_cos) at orbit phase u (rad from orbit noon)."""
    b = math.radians(beta_deg)
    cb, sb = math.cos(b), math.sin(b)
    rdots = cb * math.cos(u)
    rho = RE / (RE + H_KM)
    lit = not (rdots < 0 and math.sqrt(max(0.0, 1 - rdots ** 2)) < rho)
    alb = max(0.0, rdots)
    if attitude == "nadir":
        sun = (-cb * math.sin(u), sb, cb * math.cos(u))
        nad = (0.0, 0.0, -1.0)
    elif attitude == "sun_x":
        sun = (1.0, 0.0, 0.0)
        nad = (-cb * math.cos(u), -math.sin(u), sb * math.cos(u))
    elif attitude == "sun_my":
        # -Y at the Sun (problem 12.3); the SADA axis (body Y) then points at the
        # Sun, so the wings are edge-on and cannot track
        sun = (0.0, -1.0, 0.0)
        nad = (-math.sin(u), cb * math.cos(u), sb * math.cos(u))
    elif attitude == "tumble":
        sun, nad = None, None
    else:
        raise ValueError(attitude)
    return sun, nad, lit, alb


def orbit_inputs(attitude: str, beta_deg: float, env: dict, p_elec_w: float,
                 n_phase: int = 360, alpha_shift: dict | None = None,
                 extraction: str = "physical", eps_override: dict | None = None) -> dict:
    """Absorbed heat per node over one orbit, with electrical extraction.

    ``alpha_shift``: optional {node: d_alpha} added to the area-weighted alpha of
    that node's surfaces (used for EOL and Monte Carlo cases).
    """
    saved = [(s, s.alpha, s.epsilon) for s in NET.surfaces]
    if alpha_shift:
        for s in NET.surfaces:
            s.alpha = s.alpha + alpha_shift.get(s.node, 0.0)
    if eps_override:
        for s in NET.surfaces:
            if s.node in eps_override:
                s.epsilon = eps_override[s.node]
    u = np.linspace(0, 2 * math.pi, n_phase, endpoint=False)
    q = np.zeros((n_phase, N))
    elec = np.zeros((n_phase, N))
    ea = None
    lit_arr = np.zeros(n_phase, bool)
    S = env["solar_flux_w_m2"]
    for k, uk in enumerate(u):
        sun, nad, lit, alb = geometry(attitude, beta_deg, uk)
        sada = math.degrees(math.atan2(sun[2], sun[0])) if (sun and (sun[0] or sun[2])) else 0.0
        geo = tn.Geometry(sun_body=sun, nadir_body=nad, sun_fraction=1.0 if lit else 0.0,
                          albedo_cos=alb if attitude != "tumble" else (0.5 * max(0.0, math.cos(math.radians(beta_deg))) if lit else 0.0),
                          h_ratio=H_RATIO, sada_angle_deg=sada)
        qk, eak = tn.absorbed_flux(NET, geo, env, None)
        q[k] = qk
        ea = np.array(eak)
        lit_arr[k] = lit
        if lit:
            wn = tn.wing_normal(sada)
            for s in NET.surfaces:
                if not s.array_face or s.side != "front":
                    continue
                n = wn if s.wing else s.normal
                cosi = 0.25 if sun is None else max(0.0, sum(a * c for a, c in zip(n, sun)))
                elec[k, IDX[s.node]] += K_BOL * S / 1361.0 * CELL_AREA[s.array_face] * cosi
    for s, a, e in saved:
        s.alpha, s.epsilon = a, e
    cap_avg = elec.sum(axis=1).mean()
    if extraction == "sim":
        # The simulator removes the array's full maximum-power output from the
        # panel heat whatever the load (eps_basic publishes MPP currents); the
        # surplus over the load leaves the thermal network.
        scale = 1.0
    else:
        scale = min(1.0, p_elec_w / cap_avg) if cap_avg > 0 else 0.0
    q_net = q - scale * elec
    return {"u": u, "q": q_net, "q_abs_raw": q, "elec": scale * elec, "ea": ea,
            "lit": lit_arr, "scale": scale, "array_capability_w": float(cap_avg),
            "ecl_fraction": float(1 - lit_arr.mean())}


# ─────────────────────────────────────────────────────────────────────────
# Integrator with thermostats
# ─────────────────────────────────────────────────────────────────────────

def run(inputs: dict, power: dict, heaters_on_line: dict | None = None, orbits: int = 12,
        T0: float | np.ndarray = 10.0, duty_limit: dict | None = None,
        stuck_on: tuple = (), open_circuit: tuple = (), soak: dict | None = None,
        setpoints: dict | None = None, record_all: bool = False, extra_power=None,
        heater_power: dict | None = None):
    """Integrate the network for ``orbits`` orbits; return last-orbit statistics.

    T0                scalar in deg C, or a per-node array in kelvin
    power             {node: W} constant internal dissipation (heaters excluded)
    heaters_on_line   {circuit: bool} heater line powered (thermostat active)
    duty_limit        {circuit: pct} the simulator's duty-limit rule (600 s window)
    soak              {node: (G, offset_K)} extra leak G*offset (offset < 0)
    setpoints         {circuit: (on_c, off_c)} override thermostat
    extra_power       callable(t_s, T_c_array) -> array of extra W (optional)
    """
    heaters_on_line = heaters_on_line or {}
    duty_limit = duty_limit or {}
    setpoints = setpoints or {}
    heater_power = heater_power or {}
    nph = len(inputs["u"])
    dt = PERIOD_S / nph
    P = np.zeros(N)
    for k, w in power.items():
        P[IDX[k]] += w
    if soak:
        for k, (g, off) in soak.items():
            P[IDX[k]] += g * off
    ea = inputs["ea"]
    T = (np.full(N, T0 + K0) if np.isscalar(T0) else np.asarray(T0, float).copy())
    state = {c: False for c in HEATERS}
    accum = {c: 0.0 for c in HEATERS}
    window = 600.0
    # sub-steps for stability: dt_sub <= 0.4 tau_min
    k_lin = -np.diag(LG) + 4 * SIGMA * 300.0 ** 3 * (ea - 2 * np.diag(LR))
    tau_min = float(np.min(CAP / k_lin))
    nsub = max(1, math.ceil(dt / (0.4 * tau_min)))
    h = dt / nsub
    rec_T, rec_htr = [], []
    total = orbits * nph
    for step in range(total):
        Tc = T - K0
        hp = np.zeros(N)
        for c, hcfg in HEATERS.items():
            node = IDX[HEATER_NODE[c]]
            on_c, off_c = setpoints.get(c, (hcfg["on_temp_c"], hcfg["off_temp_c"]))
            if heaters_on_line.get(c, False):
                if Tc[node] <= on_c:
                    state[c] = True
                elif Tc[node] >= off_c:
                    state[c] = False
            else:
                state[c] = False
            if c in stuck_on:
                state[c] = True
            if duty_limit.get(c, 100.0) < 100.0 and accum[c] / window * 100 >= duty_limit[c]:
                state[c] = False
            if state[c] and c not in open_circuit:
                hp[node] += heater_power.get(c, hcfg["power_w"])
        q_ext = inputs["q"][step % nph]
        xp = extra_power(step * dt, Tc) if extra_power else 0.0
        for _ in range(nsub):
            T4 = T ** 4
            dq = q_ext + P + hp + xp - ea * SIGMA * T4 + LG @ T + SIGMA * (LR @ T4)
            T = T + dq * h / CAP
        for c in HEATERS:
            if state[c]:
                accum[c] += dt
            accum[c] *= (1 - dt / window)
        if step >= total - 3 * nph or record_all:
            rec_T.append(T - K0)
            rec_htr.append([state[c] for c in HEATERS])
    rec_T = np.array(rec_T)
    rec_htr = np.array(rec_htr)
    last = rec_T[-nph:]
    lh = rec_htr[-nph:]
    lh3 = rec_htr[-3 * nph:]
    out = {"mean": dict(zip(NAMES, last.mean(0))), "min": dict(zip(NAMES, last.min(0))),
           "max": dict(zip(NAMES, last.max(0))),
           # duty averaged over the last three orbits (thermostat cycles do not
           # repeat exactly each orbit)
           "duty": {c: float(lh3[:, i].mean()) for i, c in enumerate(HEATERS)},
           "T_end": T.copy(), "dt": dt, "nsub": nsub, "tau_min": tau_min}
    if record_all:
        out["trace"] = rec_T
        out["htr_trace"] = rec_htr
    else:
        out["trace"] = last
        out["htr_trace"] = lh
    return out


def steady_state(q_avg: np.ndarray, ea: np.ndarray, P: np.ndarray) -> np.ndarray:
    """Orbit-average steady state by Newton-Raphson with the analytic Jacobian (K)."""
    T = np.full(N, 280.0)
    for _ in range(60):
        T4 = T ** 4
        f = q_avg + P - ea * SIGMA * T4 + LG @ T + SIGMA * (LR @ T4)
        J = LG + SIGMA * LR * (4 * T ** 3)[None, :] - np.diag(4 * ea * SIGMA * T ** 3)
        dT = np.linalg.solve(J, -f)
        T = T + dT
        if np.max(np.abs(dT)) < 1e-9:
            break
    return T


# ─────────────────────────────────────────────────────────────────────────
# The OBC_THERMAL_ANALYSIS section 8.1 cases
# ─────────────────────────────────────────────────────────────────────────
BETA_SIM = -30.4      # epoch beta of the simulator runs (OBC_THERMAL_ANALYSIS 8)

# Internal dissipation per node, heaters excluded [ASSUMPTION: line loads as in
# eps.yaml / tcs.yaml default_dissipation_w; any residual of the measured P_int
# beyond the named lines goes to the structure, the simulator's residual node].
LOADS = {
    "nominal_nocooler": {"obc": 3.0, "structure": 3.0 + 4.24, "ttc": 1.5, "aocs": 9.0, "payload": 2.4},
    "safe": {"obc": 3.0, "structure": 3.0, "ttc": 1.5, "aocs": 9.0},
    "shed": {"obc": 3.0, "structure": 3.2, "ttc": 1.5},
    "hot": {"obc": 3.0, "structure": 3.0 + 15.0, "ttc": 1.5 + 0.85 * 5.0, "aocs": 9.0, "payload": 5.5},
}
RF_W = {"hot": 0.15 * 5.0}
CASES = {
    #  name           attitude   env       loads               heater lines
    "nominal_nocooler": ("nadir", "nominal", "nominal_nocooler", True),
    "safe": ("sun_x", "nominal", "safe", True),
    "shed": ("tumble", "nominal", "shed", False),
    "shed_htr": ("tumble", "nominal", "shed", True),
    "cold": ("tumble", "cold", "shed", False),
    "cold_htr": ("tumble", "cold", "shed", True),
    "hot": ("nadir", "hot", "hot", True),
}


def run_case(name: str, beta: float = BETA_SIM, orbits: int = 14, extraction: str = "physical",
             env_override: dict | None = None, alpha_shift: dict | None = None,
             eps_override: dict | None = None, extra_loads: dict | None = None,
             n_phase: int = 360, load_scale: float = 1.0, **kw):
    att, env, loads, lines = CASES[name]
    pw = dict(LOADS[loads])
    for k in pw:
        pw[k] *= load_scale
    for k, w in (extra_loads or {}).items():
        pw[k] = pw.get(k, 0.0) + w
    p_elec = sum(pw.values()) + RF_W.get(loads, 0.0)
    inp = orbit_inputs(att, beta, env_override or ENV[env], p_elec, extraction=extraction,
                       alpha_shift=alpha_shift, eps_override=eps_override, n_phase=n_phase)
    hl = {"battery": lines, "obc": lines}
    r = run(inp, pw, hl, orbits=orbits, **kw)
    r["inputs"] = inp
    hpw = kw.get("heater_power") or {}
    r["p_int_w"] = sum(pw.values()) + sum(hpw.get(c, HEATERS[c]["power_w"]) * r["duty"][c] for c in ("battery", "obc"))
    return r


def main() -> None:
    sim = json.loads((REPO / "docs/plan_2026-11/obc_thermal/network_summary.json").read_text())
    out = {}
    print(f"tau_min-based sub-stepping; K_BOL = {K_BOL:.1f} W/m2; period {PERIOD_S:.1f} s")
    for mode in ("sim", "physical"):
        out[mode] = {}
        print(f"--- electrical extraction convention: {mode}")
        for c in CASES:
            r = run_case(c, extraction=mode)
            row = {"p_int_w": r["p_int_w"], "ecl": r["inputs"]["ecl_fraction"], "duty": r["duty"],
                   "array_capability_w": r["inputs"]["array_capability_w"], "scale": r["inputs"]["scale"]}
            for n in ("structure", "obc", "battery", "payload", "panel_py", "panel_mz"):
                row[n] = {"mean": r["mean"][n], "min": r["min"][n], "max": r["max"][n]}
                if n in sim[c]:
                    row[n].update({"sim_mean": sim[c][n]["mean"], "sim_min": sim[c][n]["min"],
                                   "sim_max": sim[c][n]["max"]})
            out[mode][c] = row
            print(f"{c:17s} P_int {r['p_int_w']:5.1f} W  bat duty {100*r['duty']['battery']:4.1f}%  " +
                  "  ".join(f"{n} {row[n]['mean']:+6.1f} (sim {row[n]['sim_mean']:+6.1f})" for n in ("structure", "obc", "battery", "payload")))
    (HERE / "ch09_harness.json").write_text(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
