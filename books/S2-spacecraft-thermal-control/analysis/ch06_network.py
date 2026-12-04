#!/usr/bin/env python3
"""S2 Chapter 6: an independent solver for the EOSAT-1 thermal network.

Volume S2, *Spacecraft Thermal Control: Design, Analysis and Test*, WE6.3 and the
shared model used by the Chapter 5, 7 and 8 scripts.

What it does
  * Reads `sim/configs/eosat1/subsystems/tcs.yaml network:` (nodes, conductors,
    internal radiative couplings, external surfaces) and `eps.yaml` (cell areas).
  * Computes absorbed solar, albedo and Earth-IR heat per node around one orbit
    for a nadir-pointed attitude with Sun-tracking wings (cylindrical shadow,
    flat-plate Earth view factor, electrical extraction K x cell area x cos).
  * Solves the network by backward (implicit) Euler with a Newton iteration on
    the full nonlinear balance (analytic Jacobian), with battery and OBC
    thermostats, to the periodic orbital steady state.
  * Solves the orbit-average steady state by Newton-Raphson.
  * Second route: drives the simulator's own `thermal_network.py` (explicit
    Euler, sub-stepped) with the same geometry and loads and compares every node
    (solver against solver, identical inputs; target 0.5 K).
  * Third comparison: the simulator engine's `network_summary.json` for the
    nominal (cooler off) and hot cases, with node loads estimated from the EPS
    lines (end-to-end; differences come from the load allocation, the array
    curtailment and the shadow model, and are reported, not tuned away).

The FPA is a controlled node in the simulator whose exchange with the payload
node is only its own C dT/dt; in the periodic steady state that averages to
zero, so it is left out here (Chapter 8 discusses the consequence).

Run: python3 ch06_network.py   -> ch06_network.json
Needs numpy, scipy, PyYAML. Imports 00_baseline_check.py for the view factor,
the array constant K and the orbit constants (one source for those).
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
from scipy.integrate import solve_ivp

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
SIM_TN = (REPO / "sim" / "packages" / "smo-simulator" / "src" / "smo_simulator"
          / "models" / "thermal_network.py")
SUMMARY = REPO / "docs" / "plan_2026-11" / "obc_thermal" / "network_summary.json"

_spec = importlib.util.spec_from_file_location("s2_baseline", HERE / "00_baseline_check.py")
base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(base)

SIGMA = base.SIGMA
K0 = base.K0
PERIOD_S = base.PERIOD_S
H_KM = base.H_KM
RE_SIM = base.RE_SIM
K_BOL = base.K_BOL
plate_vf = base.plate_vf

with open(CFG / "subsystems" / "tcs.yaml", encoding="utf-8") as f:
    TCS = yaml.safe_load(f)
with open(CFG / "subsystems" / "eps.yaml", encoding="utf-8") as f:
    EPS = yaml.safe_load(f)
NET = TCS["network"]

ENV = {
    "nominal": {"S": 1361.0, "albedo": 0.30, "olr": 237.0},
    "hot": {"S": 1414.0, "albedo": 0.35, "olr": 261.0},
    "cold": {"S": 1322.0, "albedo": 0.25, "olr": 218.0},
}


class Model:
    """The EOSAT-1 network as matrices (FPA excluded, wings included)."""

    def __init__(self, spec: dict = NET, overrides: dict | None = None):
        ov = overrides or {}
        self.names = [n["name"] for n in spec["nodes"]]
        self.idx = {n: i for i, n in enumerate(self.names)}
        n = len(self.names)
        self.C = np.array([nd.get("capacitance_j_per_k", nd.get("mass_kg", 0) * nd.get("cp_j_per_kg_k", 0))
                           for nd in spec["nodes"]], float)
        self.G = np.zeros((n, n))
        self.cond = []
        for c in spec["conductors"]:
            g = ov.get(("G", c["a"], c["b"]), c["g_w_per_k"])
            i, j = self.idx[c["a"]], self.idx[c["b"]]
            self.G[i, j] += g
            self.G[j, i] += g
            self.cond.append((c["a"], c["b"], g))
        self.R = np.zeros((n, n))
        self.rad = []
        for r in spec["radiative"]:
            ea = ov.get(("R", r["a"], r["b"]), r["ea_m2"])
            i, j = self.idx[r["a"]], self.idx[r["b"]]
            self.R[i, j] += ea
            self.R[j, i] += ea
            self.rad.append((r["a"], r["b"], ea))
        for (kind, a, b), v in ov.items():           # couplings not in the config
            if kind == "Rnew":
                i, j = self.idx[a], self.idx[b]
                self.R[i, j] += v
                self.R[j, i] += v
                self.rad.append((a, b, v))
        self.surfaces = []
        for s in spec["surfaces"]:
            if "coatings" in s:
                a = sum(c["fraction"] * c["alpha"] for c in s["coatings"])
                e = sum(c["fraction"] * c["epsilon"] for c in s["coatings"])
            else:
                a, e = s["alpha"], s["epsilon"]
            a = ov.get(("alpha", s["node"], s.get("side", "")), a)
            e = ov.get(("eps", s["node"], s.get("side", "")), e)
            self.surfaces.append({
                "node": s["node"], "i": self.idx[s["node"]], "normal": s.get("normal"),
                "wing": s.get("wing"), "side": s.get("side", "front"), "A": s["area_m2"],
                "alpha": a, "eps": e, "array_face": s.get("array_face")})
        self.emit = np.zeros(n)
        for s in self.surfaces:
            self.emit[s["i"]] += s["eps"] * s["A"]
        sp = EPS["solar_panels"]
        self.cell_area = {k: sp[f"{k}_area_m2"] for k in ("px", "mx", "py", "my", "pz", "mz")}
        self.cell_area.update({"wing_py": sp["wing_py_area_m2"], "wing_my": sp["wing_my_area_m2"]})

    # ── environment ──────────────────────────────────────────────────────
    def orbit_inputs(self, beta_deg: float, env: dict, n_phase: int = 720,
                     attitude: str = "nadir", extract: bool = True,
                     extract_scale: float = 1.0) -> dict:
        """Absorbed heat per node over one orbit (phase u from orbit noon)."""
        u = np.linspace(0, 2 * math.pi, n_phase, endpoint=False)
        b = math.radians(beta_deg)
        sun = np.stack([-math.cos(b) * np.sin(u), np.full_like(u, math.sin(b)),
                        math.cos(b) * np.cos(u)], axis=1)
        rdots = math.cos(b) * np.cos(u)
        rho_r = RE_SIM / (RE_SIM + H_KM)
        lit = (~((rdots < 0) & (np.sqrt(1 - rdots ** 2) < rho_r))).astype(float)
        H = (RE_SIM + H_KM) / RE_SIM
        nadir = np.array([0.0, 0.0, -1.0])
        wing_a = np.arctan2(sun[:, 2], sun[:, 0])         # SADA about +Y tracks the Sun
        S, alb, olr = env["S"], env["albedo"], env["olr"]
        q = np.zeros((n_phase, len(self.names)))
        el = np.zeros((n_phase, len(self.names)))
        sun_parts = {}
        F_tumble = 0.5 * (1 - math.sqrt(1 - 1 / H ** 2))
        for s in self.surfaces:
            if attitude == "tumble":
                # orientation averages, as the simulator uses when the AOCS is not ticking:
                # 1/4 for the Sun, (1 - cos rho)/2 for the Earth
                cos_s = np.full_like(u, 0.25)
                F = np.full_like(u, F_tumble)
            elif s["wing"] is not None:
                nvec = np.stack([np.cos(wing_a), np.zeros_like(u), np.sin(wing_a)], axis=1)
                if s["side"] == "back":
                    nvec = -nvec
                cos_s = np.clip(np.sum(nvec * sun, axis=1), 0, None)
                F = np.array([plate_vf(float(v @ nadir), H) for v in nvec])
            else:
                nv = np.array(s["normal"], float)
                cos_s = np.clip(sun @ nv, 0, None)
                F = np.full_like(u, plate_vf(float(nv @ nadir), H))
            q_sun = s["alpha"] * S * s["A"] * cos_s * lit
            q_alb = s["alpha"] * S * alb * F * s["A"] * np.clip(rdots, 0, None)
            q_ir = s["eps"] * olr * F * s["A"]
            q[:, s["i"]] += q_sun + q_alb + q_ir
            sun_parts[(s["node"], s["side"])] = (q_sun, q_alb, q_ir)
            if extract and s["array_face"] and s["side"] == "front":
                el[:, s["i"]] += extract_scale * K_BOL * (S / 1361.0) * self.cell_area[s["array_face"]] * cos_s * lit
        return {"u": u, "t": u / (2 * math.pi) * PERIOD_S, "q_abs": q - el, "q_el": el,
                "lit": lit, "sun": sun, "wing_angle_deg": np.degrees(wing_a),
                "albedo_cos": np.clip(rdots, 0, None), "H": H, "parts": sun_parts, "env": env}

    # ── network balance ──────────────────────────────────────────────────
    def net_flow(self, T: np.ndarray, q_abs: np.ndarray, P: np.ndarray) -> np.ndarray:
        T4 = T ** 4
        f = q_abs + P - self.emit * SIGMA * T4
        f += self.G @ T - self.G.sum(1) * T
        f += SIGMA * (self.R @ T4 - self.R.sum(1) * T4)
        return f

    def jacobian(self, T: np.ndarray) -> np.ndarray:
        T3 = T ** 3
        J = self.G.copy() - np.diag(self.G.sum(1))
        J += 4 * SIGMA * (self.R * T3[None, :]) - np.diag(4 * SIGMA * self.R.sum(1) * T3)
        J -= np.diag(4 * SIGMA * self.emit * T3)
        return J

    def steady(self, q_abs: np.ndarray, P: np.ndarray, T0: float = 290.0) -> tuple[np.ndarray, int]:
        """Newton-Raphson on the steady balance; returns T [K] and iterations."""
        T = np.full(len(self.names), T0)
        for it in range(1, 60):
            f = self.net_flow(T, q_abs, P)
            dT = np.linalg.solve(self.jacobian(T), -f)
            T = T + dT
            if np.max(np.abs(dT)) < 1e-9:
                return T, it
        return T, it

    def taus(self, T_ref: float = 288.15) -> dict:
        """Node time constant C / (sum G + linearised internal and external radiation)."""
        T3 = T_ref ** 3
        k = self.G.sum(1) + 4 * SIGMA * T3 * (self.R.sum(1) + self.emit)
        return {nm: float(self.C[i] / k[i]) for i, nm in enumerate(self.names)}

    # ── transient (implicit Euler + thermostats) ─────────────────────────
    def periodic(self, inp: dict, P_node: dict, heaters: dict | None = None,
                 max_orbits: int = 80, tol: float = 1e-3, T_init: np.ndarray | None = None) -> dict:
        n = len(self.names)
        P = np.zeros(n)
        for k, v in P_node.items():
            P[self.idx[k]] += v
        heaters = heaters or {}
        q = inp["q_abs"]
        N = q.shape[0]
        dt = PERIOD_S / N
        if T_init is None:
            T, _ = self.steady(q.mean(0), P)
        else:
            T = T_init.copy()
        state = {h: False for h in heaters}
        Cdt = self.C / dt
        hist = None
        for orb in range(max_orbits):
            T_start = T.copy()
            hist = np.zeros((N, n))
            on_steps = {h: 0 for h in heaters}
            E_in = E_rad = 0.0
            E0 = float(np.sum(self.C * T))
            for k in range(N):
                Ph = P.copy()
                for h, (node, pw, t_on, t_off) in heaters.items():
                    tc = T[self.idx[node]] - K0
                    if tc <= t_on:
                        state[h] = True
                    elif tc >= t_off:
                        state[h] = False
                    if state[h]:
                        Ph[self.idx[node]] += pw
                        on_steps[h] += 1
                Tn = T.copy()
                for _ in range(8):                    # Newton on C(Tn-T)/dt = f(Tn)
                    r = Cdt * (Tn - T) - self.net_flow(Tn, q[k], Ph)
                    Jm = np.diag(Cdt) - self.jacobian(Tn)
                    d = np.linalg.solve(Jm, -r)
                    Tn += d
                    if np.max(np.abs(d)) < 1e-10:
                        break
                E_in += float(np.sum(q[k] + Ph)) * dt
                E_rad += float(np.sum(self.emit * SIGMA * Tn ** 4)) * dt
                T = Tn
                hist[k] = T
            if np.max(np.abs(T - T_start)) < tol:
                break
        E1 = float(np.sum(self.C * T))
        return {"T": hist, "orbits": orb + 1, "duty": {h: on_steps[h] / N for h in heaters},
                "energy_closure_J": (E1 - E0) - (E_in - E_rad), "throughput_J": E_in,
                "P": P}


# ─────────────────────────────────────────────────────────────────────────
# Load allocations (node W) for the cases of OBC_THERMAL_ANALYSIS.md 8.1
# ─────────────────────────────────────────────────────────────────────────
def loads(case: str) -> dict:
    d = NET["dissipation"]
    obc = EPS["obc_power_w"]                     # 6 W line: 50 % obc, 50 % structure
    rx = EPS["transponder_rx_power_w"]           # 1.5 W
    tx = EPS["transponder_power_w"] * d["ttc_tx"]["ttc"]   # 5 W x 0.85 = 4.25 W
    aocs = NET["default_dissipation_w"]["aocs"]  # 9 W wheels line, NOMINAL
    P = {"obc": obc * d["obc"]["obc"], "structure": obc * d["obc"]["structure"],
         "ttc": rx + tx, "aocs": aocs}
    if case == "nominal_nocooler":
        P["payload"] = EPS["payload_standby_power_w"]
    elif case == "hot":
        P["payload"] = EPS["payload_power_w"]
        P["structure"] += EPS["fpa_cooler_power_w"]
    return P


HEATERS = {h["name"]: (h["name"], h["power_w"], h["on_temp_c"], h["off_temp_c"])
           for h in TCS["heaters"] if h["name"] in ("battery", "obc")}


def stats(T: np.ndarray, names: list) -> dict:
    return {nm: {"mean": float(T[:, i].mean() - K0), "min": float(T[:, i].min() - K0),
                 "max": float(T[:, i].max() - K0)} for i, nm in enumerate(names)}


def sim_solver_run(model: Model, inp: dict, P_node: dict, heaters: dict, orbits: int = 30) -> dict:
    """Drive the simulator's own NetworkSolver/absorbed_flux with the same inputs."""
    spec = importlib.util.spec_from_file_location("sim_tn", SIM_TN)
    tn = importlib.util.module_from_spec(spec)
    import sys
    sys.modules["sim_tn"] = tn
    spec.loader.exec_module(tn)
    net, init = tn.build_network(NET)
    integ = NET["integration"]
    T0 = model.periodic(inp, P_node, heaters)["T"][-1]     # start near the cycle
    solver = tn.NetworkSolver(net, {nm: float(T0[model.idx[nm]] - K0) for nm in net.names},
                              integ["stability_fraction"], integ["max_step_s"])
    N = inp["q_abs"].shape[0]
    dt = PERIOD_S / N
    state = {h: False for h in heaters}
    env_d = {"solar_flux_w_m2": inp["env"]["S"], "albedo": inp["env"]["albedo"],
             "earth_ir_w_m2": inp["env"]["olr"]}
    rec = []
    on = {h: 0 for h in heaters}
    for orb in range(orbits):
        rec = []
        on = {h: 0 for h in heaters}
        for k in range(N):
            s = inp["sun"][k]
            geo = tn.Geometry(sun_body=tuple(s), nadir_body=(0.0, 0.0, -1.0),
                              sun_fraction=float(inp["lit"][k]), albedo_cos=float(inp["albedo_cos"][k]),
                              h_ratio=inp["H"], sada_angle_deg=float(inp["wing_angle_deg"][k]))
            arr = {}
            for sf in model.surfaces:
                if sf["array_face"] and sf["side"] == "front":
                    arr[sf["array_face"]] = float(inp["q_el"][k, sf["i"]])
            q_abs, emit = tn.absorbed_flux(net, geo, env_d, arr)
            power = [0.0] * len(net.names)
            for nm, v in P_node.items():
                power[net.index[nm]] += v
            for h, (node, pw, t_on, t_off) in heaters.items():
                tc = solver.temp_c(node)
                if tc <= t_on:
                    state[h] = True
                elif tc >= t_off:
                    state[h] = False
                if state[h]:
                    power[net.index[node]] += pw
                    on[h] += 1
            solver.step(dt, q_abs, emit, power)
            rec.append([solver.temp_c(nm) + K0 for nm in model.names])
    return {"T": np.array(rec), "duty": {h: on[h] / N for h in heaters}}


def main() -> dict:
    m = Model()
    out = {"nodes": m.names, "C_J_per_K": dict(zip(m.names, m.C.tolist())),
           "emit_epsA_m2": dict(zip(m.names, m.emit.tolist())),
           "K_bol_w_m2": K_BOL, "period_s": PERIOD_S}
    beta = -30.44     # epoch of the simulator runs (network_summary.json beta_deg)
    summ = json.loads(SUMMARY.read_text(encoding="utf-8"))
    for case, envname in (("nominal_nocooler", "nominal"), ("hot", "hot")):
        inp = m.orbit_inputs(beta, ENV[envname])
        P = loads(case)
        res = m.periodic(inp, P, HEATERS)
        st = stats(res["T"], m.names)
        ss, its = m.steady(inp["q_abs"].mean(0), res["P"] + np.array(
            [sum(HEATERS[h][1] * res["duty"][h] for h in HEATERS if HEATERS[h][0] == nm)
             for nm in m.names]))
        row = {"beta_deg": beta, "env": ENV[envname], "P_node_W": P, "P_total_W": float(sum(P.values())),
               "orbits_to_converge": res["orbits"], "heater_duty": res["duty"],
               "energy_closure_J": res["energy_closure_J"], "throughput_J": res["throughput_J"],
               "nodes": st, "steady_orbit_avg_C": {nm: float(ss[i] - K0) for i, nm in enumerate(m.names)},
               "newton_iterations": its,
               "q_abs_orbit_avg_W": float(inp["q_abs"].mean(0).sum()),
               "q_el_orbit_avg_W": float(inp["q_el"].mean(0).sum()),
               "sunlit_fraction": float(inp["lit"].mean())}
        # end-to-end against the engine
        eng = summ[case]
        row["engine"] = {nm: eng[nm] for nm in m.names if nm in eng}
        row["engine_P_int_W"] = eng["p_int_mean_w"]
        row["diff_mean_vs_engine_K"] = {nm: st[nm]["mean"] - eng[nm]["mean"] for nm in m.names if nm in eng}
        if case == "nominal_nocooler":
            simr = sim_solver_run(m, inp, P, HEATERS)
            s2 = stats(simr["T"], m.names)
            row["sim_solver_same_inputs"] = s2
            row["sim_solver_duty"] = simr["duty"]
            dif = {nm: max(abs(st[nm][k] - s2[nm][k]) for k in ("mean", "min", "max")) for nm in m.names}
            row["max_abs_diff_vs_sim_solver_K"] = dif
            row["worst_node_vs_sim_solver"] = max(dif, key=dif.get)
            row["worst_diff_vs_sim_solver_K"] = max(dif.values())
            out["trace_nominal_nocooler"] = {"t_s": inp["t"].tolist(),
                                             "book": {nm: (res["T"][:, m.idx[nm]] - K0).tolist() for nm in m.names},
                                             "sim": {nm: (simr["T"][:, m.idx[nm]] - K0).tolist() for nm in m.names},
                                             "lit": inp["lit"].tolist()}
        out[case] = row
    # Radau (solve_ivp) cross-check of the implicit Euler step, no heaters, nominal case
    inp = m.orbit_inputs(beta, ENV["nominal"])
    P = loads("nominal_nocooler")
    Pv = np.zeros(len(m.names))
    for k, v in P.items():
        Pv[m.idx[k]] += v
    res = m.periodic(inp, P, {})
    T0 = res["T"][-1]
    tgrid = inp["t"]
    qfun = lambda t: inp["q_abs"][int((t % PERIOD_S) / PERIOD_S * len(tgrid)) % len(tgrid)]
    sol = solve_ivp(lambda t, T: m.net_flow(T, qfun(t), Pv) / m.C, (0, PERIOD_S), T0,
                    method="Radau", t_eval=tgrid, max_step=PERIOD_S / len(tgrid),
                    jac=lambda t, T: m.jacobian(T) / m.C[:, None], rtol=1e-8, atol=1e-6)
    d = np.abs(sol.y.T - np.vstack([T0, res["T"][:-1]]))
    out["radau_check_nominal_noheater"] = {"max_abs_diff_K": float(d.max()),
                                           "worst_node": m.names[int(np.argmax(d.max(0)))]}
    (HERE / "ch06_network.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    return out


if __name__ == "__main__":
    o = main()
    for case in ("nominal_nocooler", "hot"):
        r = o[case]
        print(f"== {case}: P {r['P_total_W']:.2f} W (engine {r['engine_P_int_W']:.2f}), orbits {r['orbits_to_converge']}, "
              f"duty {r['heater_duty']}, closure {r['energy_closure_J']:.2e} J of {r['throughput_J']:.3e}")
        print(f"   q_abs avg {r['q_abs_orbit_avg_W']:.2f} W, q_el {r['q_el_orbit_avg_W']:.2f} W, sunlit {r['sunlit_fraction']:.4f}")
        for nm in o["nodes"]:
            s = r["nodes"][nm]
            e = r["engine"].get(nm)
            es = f"engine {e['mean']:+6.1f} [{e['min']:+6.1f} {e['max']:+6.1f}]" if e else ""
            print(f"   {nm:10s} {s['mean']:+6.2f} [{s['min']:+6.2f} {s['max']:+6.2f}]  ss {r['steady_orbit_avg_C'][nm]:+6.2f}  {es}")
        if "worst_diff_vs_sim_solver_K" in r:
            print(f"   vs simulator solver (same inputs): worst {r['worst_node_vs_sim_solver']} {r['worst_diff_vs_sim_solver_K']:.3f} K; sim duty {r['sim_solver_duty']}")
    print("Radau check", o["radau_check_nominal_noheater"])
