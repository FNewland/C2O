"""S2 Chapters 13-15 -- an independent lumped-parameter model of the EOSAT-1 thermal network.

Written for the book from the published design note (docs/plan_2026-11/THERMAL_MODEL.md) and the
`network:` block of sim/configs/eosat1/subsystems/tcs.yaml. It does not import simulator code; the
Chapter 14 scripts load the simulator's own module separately, as the "test article", so that the two
codes can be compared.

Contents
  load_network()              nodes, conductors, internal radiation, external surfaces from tcs.yaml
  orbit_geometry(beta, ...)   sun and nadir vectors in the body frame of a nadir-pointing spacecraft
  env_loads(net, ...)         absorbed sun + albedo + Earth IR per node along one orbit, minus the
                              electrical power the cells extract (eps.yaml loss stack)
  transient(net, ...)         explicit Euler integration (sub-stepped below 0.4 x smallest tau), with
                              thermostat heaters and a time-varying dissipation schedule
  steady(net, q_abs, ...)     Newton solution of the steady balance (used for chamber cases)
  jacobian(net, T, ...)       linearised network matrix, for time constants and sensitivities

Body frame (nadir pointing, as in 00_baseline_check.py): +Z zenith, -Z nadir, the Sun at
s = (-cos b sin u, sin b, cos b cos u) where u is the orbit phase from orbit noon. Wings rotate about +Y
and track the Sun's projection in the X-Z plane (eps.yaml sada_tracking: true).

Run directly for a self-check against the pass-0 numbers (writes nothing).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import yaml
from scipy.optimize import fsolve

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
SIGMA = 5.670374419e-8
K0 = 273.15


def load_yaml(p: str) -> dict:
    with open(CFG / p, encoding="utf-8") as f:
        return yaml.safe_load(f)


TCS = load_yaml("subsystems/tcs.yaml")
EPS = load_yaml("subsystems/eps.yaml")
ORBIT = load_yaml("orbit.yaml")
SIMCFG = load_yaml("simulation.yaml")

H_KM = float(ORBIT["altitude_km"])
RE_KM = float(ORBIT["earth_radius_km"])
PERIOD_S = 86400.0 / float(ORBIT["tle_line2"][52:63])
HRATIO = (RE_KM + H_KM) / RE_KM

AL = EPS["array_losses"]
K_BOL = (1361 * EPS["cell_efficiency"] * AL["inherent_degradation"]
         * (1 + AL["temp_coeff_per_c"] * (AL["array_temp_sunlit_c"] - AL["temp_ref_c"]))
         * 0.97 * AL["harness_efficiency"])
CELL_AREA = {f: EPS["solar_panels"][f"{f}_area_m2"] for f in ("px", "mx", "py", "my", "pz", "mz")}
CELL_AREA["wing_py"] = EPS["solar_panels"]["wing_py_area_m2"]
CELL_AREA["wing_my"] = EPS["solar_panels"]["wing_my_area_m2"]

ENV = {"nominal": (1361.0, 0.30, 237.0), "hot": (1414.0, 0.35, 261.0), "cold": (1322.0, 0.25, 218.0),
       # Chapter 2 (X4) TM-2001-211221 sets: 90-min (body) and 896-s (panels, radiators)
       "tm90_hot": (1407.6, 0.321, 244.0), "tm896_hot": (1407.6, 0.261, 294.0),
       "tm90_cold": (1316.7, 0.311, 193.0), "tm896_cold": (1316.7, 0.381, 148.0)}


def plate_vf(cos_theta: float, H: float = HRATIO) -> float:
    """Closed-form flat-plate view factor to a spherical Earth (same form as 00_baseline_check)."""
    c = max(-1.0, min(1.0, cos_theta))
    th = math.acos(c)
    rho = math.asin(1 / H)
    if th <= math.pi / 2 - rho:
        return c / H ** 2
    if th >= math.pi / 2 + rho:
        return 0.0
    s = math.sin(th)
    x = math.sqrt(H * H - 1)
    return (0.5 - math.asin(min(1, x / (H * s))) / math.pi
            + (c * math.acos(max(-1, min(1, -x * c / s))) - x * math.sqrt(max(0, 1 - H * H * c * c)))
            / (math.pi * H * H))


@dataclass
class Surface:
    node: str
    area: float
    alpha: float
    eps: float
    normal: tuple | None
    wing: str | None
    side: str
    array_face: str | None


@dataclass
class Net:
    names: list
    idx: dict
    C: np.ndarray
    cond: list            # (i, j, G, label)
    rad: list             # (i, j, eA, label)
    surf: list = field(default_factory=list)

    def copy_with(self, gmul: dict | None = None, radmul: dict | None = None,
                  epsmul: dict | None = None, stowed: bool = False) -> "Net":
        """Copy with multipliers on conductors / radiative links (by label) and surface emittance (by node)."""
        gmul, radmul, epsmul = gmul or {}, radmul or {}, epsmul or {}
        cond = [(i, j, g * gmul.get(lab, 1.0), lab) for i, j, g, lab in self.cond]
        rad = [(i, j, e * radmul.get(lab, 1.0), lab) for i, j, e, lab in self.rad]
        surf = [Surface(s.node, s.area, s.alpha, min(0.99, s.eps * epsmul.get(s.node, 1.0)), s.normal,
                        s.wing, s.side, s.array_face) for s in self.surf]
        if stowed:
            surf = [s for s in surf if s.wing is None]
            g_st = float(TCS["network"]["stowed_wing_contact_w_per_k"])
            cond = [(i, j, (g_st if lab.startswith("wing_") else g), lab) for i, j, g, lab in cond]
        return Net(self.names, self.idx, self.C.copy(), cond, rad, surf)


def load_network() -> Net:
    spec = TCS["network"]
    names, C = [], []
    for n in spec["nodes"]:
        names.append(n["name"])
        C.append(n["capacitance_j_per_k"] if "capacitance_j_per_k" in n else n["mass_kg"] * n["cp_j_per_kg_k"])
    idx = {n: k for k, n in enumerate(names)}
    cond = [(idx[c["a"]], idx[c["b"]], float(c["g_w_per_k"]), f"{c['a']}-{c['b']}") for c in spec["conductors"]]
    rad = [(idx[r["a"]], idx[r["b"]], float(r["ea_m2"]), f"{r['a']}-{r['b']}") for r in spec["radiative"]]
    surf = []
    for s in spec["surfaces"]:
        if "coatings" in s:
            a = sum(c["fraction"] * c["alpha"] for c in s["coatings"])
            e = sum(c["fraction"] * c["epsilon"] for c in s["coatings"])
        else:
            a, e = s["alpha"], s["epsilon"]
        surf.append(Surface(s["node"], float(s["area_m2"]), a, e,
                            tuple(s["normal"]) if "normal" in s else None,
                            s.get("wing"), s.get("side", "front"), s.get("array_face")))
    return Net(names, idx, np.array(C, float), cond, rad, surf)


def orbit_geometry(beta_deg: float, n_phase: int = 720, ecl_frac: float | None = None):
    """Phase from orbit noon, Sun vector (3 x n), zenith.sun, lit flag (cylindrical shadow).

    ecl_frac overrides the shadow with an eclipse of that fraction centred on orbit midnight (used to
    reproduce a simulator run whose propagated eclipse differs from the cylindrical value)."""
    u = np.linspace(0, 2 * math.pi, n_phase, endpoint=False)
    b = math.radians(beta_deg)
    sun = np.stack([-math.cos(b) * np.sin(u), np.full_like(u, math.sin(b)), math.cos(b) * np.cos(u)])
    rdots = math.cos(b) * np.cos(u)
    lit = ~((rdots < 0) & (np.sqrt(1 - rdots ** 2) < 1 / HRATIO))
    if ecl_frac is not None:
        lit = np.abs(u - math.pi) > math.pi * ecl_frac
    return u, sun, rdots, lit


def env_loads(net: Net, beta_deg: float, env: tuple, n_phase: int = 720, extract: bool = True,
              alpha_add: dict | None = None, attitude: str = "nadir",
              ecl_frac: float | None = None):
    """Absorbed environmental heat per node (n_phase x n_nodes) and radiating eps*A per node.

    attitude "nadir" (nominal hold, wings tracking) or "tumble" (AOCS off: orientation averages 1/4 for
    the Sun and (1 - cos rho)/2 for the Earth, as the simulator uses when no attitude is propagated).
    """
    S, alb, olr = env
    alpha_add = alpha_add or {}
    u, sun, rdots, lit = orbit_geometry(beta_deg, n_phase, ecl_frac)
    q = np.zeros((n_phase, len(net.names)))
    ea = np.zeros(len(net.names))
    nadir = np.array([0.0, 0.0, -1.0])
    # tracked wing normal: projection of the Sun on the X-Z plane
    proj = np.stack([sun[0], np.zeros_like(u), sun[2]])
    proj /= np.linalg.norm(proj, axis=0)
    for s in net.surf:
        i = net.idx[s.node]
        ea[i] += s.eps * s.area
        a = s.alpha + alpha_add.get(s.node, 0.0)
        if s.wing is None:
            n = np.array(s.normal, float)[:, None] * np.ones((1, n_phase))
        else:
            n = proj if s.side == "front" else -proj
        if attitude == "tumble":
            cs = 0.25 * lit.astype(float)
            F = np.full(n_phase, 0.5 * (1 - math.sqrt(1 - 1 / HRATIO ** 2)))
            q[:, i] += a * S * s.area * cs + a * S * alb * F * s.area * np.clip(rdots, 0, None) \
                + s.eps * olr * F * s.area
            if extract and s.array_face and s.side == "front":
                q[:, i] -= K_BOL * (S / 1361.0) * CELL_AREA[s.array_face] * cs
            continue
        cs = np.clip(np.sum(n * sun, axis=0), 0, None) * lit
        F = np.array([plate_vf(float(n[:, k] @ nadir)) for k in range(n_phase)]) if s.wing else \
            np.full(n_phase, plate_vf(float(np.array(s.normal) @ nadir)))
        q[:, i] += a * S * s.area * cs + a * S * alb * F * s.area * np.clip(rdots, 0, None) \
            + s.eps * olr * F * s.area
        if extract and s.array_face and s.side == "front":
            q[:, i] -= K_BOL * (S / 1361.0) * CELL_AREA[s.array_face] * cs
    return q, ea, lit


@dataclass
class Heater:
    node: str
    power: float
    on_c: float
    off_c: float


HEATERS = {h["name"]: Heater(TCS["network"]["heater_nodes"][h["name"]], h["power_w"], h["on_temp_c"],
                             h["off_temp_c"]) for h in TCS["heaters"]}


def rhs(net: Net, T: np.ndarray, q_abs: np.ndarray, ea: np.ndarray, P: np.ndarray) -> np.ndarray:
    """Net heat into each node (W)."""
    f = q_abs + P - ea * SIGMA * T ** 4
    for i, j, g, _ in net.cond:
        h = g * (T[j] - T[i])
        f[i] += h
        f[j] -= h
    for i, j, e, _ in net.rad:
        h = e * SIGMA * (T[j] ** 4 - T[i] ** 4)
        f[i] += h
        f[j] -= h
    return f


def jacobian(net: Net, T: np.ndarray, ea: np.ndarray) -> np.ndarray:
    """d(rhs)/dT at T (W/K)."""
    n = len(T)
    J = np.diag(-4 * ea * SIGMA * T ** 3)
    for i, j, g, _ in net.cond:
        J[i, i] -= g; J[j, j] -= g; J[i, j] += g; J[j, i] += g
    for i, j, e, _ in net.rad:
        gi, gj = 4 * e * SIGMA * T[i] ** 3, 4 * e * SIGMA * T[j] ** 3
        J[i, i] -= gi; J[i, j] += gj; J[j, j] -= gj; J[j, i] += gi
    return J


def steady(net: Net, q_abs: np.ndarray, ea: np.ndarray, P: np.ndarray, T0: float = 280.0,
           fixed: dict | None = None) -> np.ndarray:
    """Steady temperatures (K). `fixed` = {node: T_K} holds nodes at a temperature (heater control)."""
    fixed = fixed or {}
    fi = {net.idx[k]: v for k, v in fixed.items()}
    free = [k for k in range(len(net.names)) if k not in fi]

    def full(x):
        T = np.full(len(net.names), T0)
        T[free] = x
        for k, v in fi.items():
            T[k] = v
        return T

    def res(x):
        return rhs(net, full(x), q_abs.copy(), ea, P)[free]

    x = fsolve(res, np.full(len(free), T0), xtol=1e-12, maxfev=20000)
    return full(x)


def transient(net: Net, q_tab: np.ndarray, ea: np.ndarray, P_tab: np.ndarray, n_orbits: int = 12,
              heaters: list | None = None, T_init: float | np.ndarray = 285.0, dt_max: float = 10.0,
              stuck: dict | None = None, record_all: bool = False):
    """Integrate over n_orbits; q_tab, P_tab are (n_phase x n) tables over one orbit.

    heaters: list of Heater under thermostat; `stuck` = {heater_node: True} forces one ON.
    Returns dict with time, T (K) over the last orbit (or all), heater duty per heater node.
    """
    heaters = heaters or []
    stuck = stuck or {}
    n_phase, n = q_tab.shape
    T = np.full(n, T_init, float) if np.isscalar(T_init) else np.array(T_init, float)
    dt_phase = PERIOD_S / n_phase
    tau_min = np.min(net.C / (-np.diag(jacobian(net, np.full(n, 300.0), ea))))
    nsub = max(1, int(math.ceil(dt_phase / min(dt_max, 0.4 * tau_min))))
    h = dt_phase / nsub
    state = {ht.node: False for ht in heaters}
    rec_T, rec_t, rec_on = [], [], []
    on_time = {ht.node: 0.0 for ht in heaters}
    for orb in range(n_orbits):
        last = orb == n_orbits - 1
        for k in range(n_phase):
            for _ in range(nsub):
                P = P_tab[k].copy()
                for ht in heaters:
                    i = net.idx[ht.node]
                    Tc = T[i] - K0
                    if stuck.get(ht.node):
                        state[ht.node] = True
                    elif Tc <= ht.on_c:
                        state[ht.node] = True
                    elif Tc >= ht.off_c:
                        state[ht.node] = False
                    if state[ht.node]:
                        P[i] += ht.power
                        if last:
                            on_time[ht.node] += h
                T = T + h * rhs(net, T, q_tab[k].copy(), ea, P) / net.C
            if last or record_all:
                rec_T.append(T.copy())
                rec_t.append((orb * n_phase + k + 1) * dt_phase)
                rec_on.append([state[ht.node] for ht in heaters])
    return {"t": np.array(rec_t), "T": np.array(rec_T), "on": np.array(rec_on),
            "duty": {k: v / PERIOD_S for k, v in on_time.items()}, "nsub": nsub, "h": h}


# Case dissipation (W per node), built from the EPS line loads and the tcs.yaml dissipation map.
# [ASSUMPTION: battery heat 0.7 W orbit-average in the charging cases; hot-case AOCS line 8.6 W so that
#  the total equals the 41.6 W the simulator measured (OBC_THERMAL_ANALYSIS.md 8.1).]
def case_power(net: Net, case: str) -> np.ndarray:
    P = np.zeros(len(net.names))

    def add(node, w):
        P[net.idx[node]] += w

    obc = float(EPS["obc_power_w"])
    add("obc", 0.5 * obc); add("structure", 0.5 * obc)
    add("ttc", float(EPS["transponder_rx_power_w"]))
    if case in ("nominal", "nominal_cooler"):
        add("aocs", float(SIMCFG["eps"]["line_loads_w"]["aocs_wheels"]) if "line_loads_w" in SIMCFG["eps"]
            else 12.0)
        add("payload", float(EPS["payload_standby_power_w"]))
        add("battery", 0.7)
        if case == "nominal_cooler":
            add("structure", float(EPS["fpa_cooler_power_w"]))
    elif case in ("hot", "imaging"):
        add("aocs", 8.6)
        add("payload", float(EPS["payload_power_w"]))
        add("structure", float(EPS["fpa_cooler_power_w"]))
        add("ttc", 0.85 * float(EPS["transponder_power_w"]))
        add("battery", 0.7)
    elif case == "shed":
        add("battery", 0.2)
    elif case == "safe":
        add("aocs", 12.0)
        add("battery", 0.5)
    return P


def p_total(net, P):
    return float(np.sum(P))


if __name__ == "__main__":
    net = load_network()
    print("nodes", len(net.names), "C body (no wings)",
          sum(c for nm, c in zip(net.names, net.C) if not nm.startswith("wing")))
    for case, env, beta in (("nominal", ENV["nominal"], -30.44), ("hot", ENV["hot"], -30.44),
                            ("shed", ENV["nominal"], -30.44), ("shed", ENV["cold"], -30.44)):
        q, ea, lit = env_loads(net, beta, env, attitude="tumble" if case == "shed" else "nadir",
                               ecl_frac=0.3222)
        P = case_power(net, case)
        hts = [HEATERS["battery"], HEATERS["obc"]] if case != "shed" else []
        r = transient(net, q, ea, np.tile(P, (q.shape[0], 1)), n_orbits=14, heaters=hts)
        Tm = r["T"].mean(axis=0) - K0
        print(case, "P", round(p_total(net, P), 2), "duty", {k: round(v, 3) for k, v in r["duty"].items()})
        for nm in ("structure", "obc", "battery", "payload", "panel_my", "panel_mz", "wing_py"):
            i = net.idx[nm]
            print(f"   {nm:10s} {Tm[i]:7.2f} [{r['T'][:, i].min()-K0:7.2f} {r['T'][:, i].max()-K0:7.2f}]")
