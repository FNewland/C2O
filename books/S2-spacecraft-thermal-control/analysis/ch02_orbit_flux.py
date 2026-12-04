#!/usr/bin/env python3
"""S2 Chapter 2: absorbed environmental heat on each EOSAT-1 face around an orbit.

Volume S2, *Spacecraft Thermal Control* (CC BY 4.0).

This module is also imported by the other S2 chapter scripts (ch02-ch04) as the
volume's orbit-flux routine. It re-implements, without importing simulator
code, the physics of `thermal_network.py` for an idealised circular orbit in
the nominal nadir attitude (+X along velocity, +Y orbit normal, -Z nadir):

  q_sun  = alpha S A max(0, n.s) * lit
  q_alb  = alpha S a F(n) A max(0, r.s)                (sub-satellite albedo model)
  q_ir   = eps q_IR F(n) A
  q_elec = K (S/1361) A_cell max(0, n.s) * lit         (power leaving as electricity)

F(n) is the flat-plate Earth view factor (c2o_core.orbit.albedo_view_factor_plate,
three regimes). Run as a script it writes the per-face orbit arrays for Figure
2.6 and checks them against the pass-0 baseline (NUMBERS.md H3) and against the
closed-form orbit averages of the direct-sun term on +Z and -Y.

Run:  python3 ch02_orbit_flux.py
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
sys.dont_write_bytecode = True  # no __pycache__ outside the volume
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core.orbit import albedo_view_factor_plate  # noqa: E402

SIGMA = 5.670374419e-8
K0 = 273.15


def load(p: str) -> dict:
    with open(CFG / p, encoding="utf-8") as f:
        return yaml.safe_load(f)


TCS = load("subsystems/tcs.yaml")
EPS = load("subsystems/eps.yaml")
ORBIT = load("orbit.yaml")
SIM = load("simulation.yaml")
H_KM = float(ORBIT["altitude_km"])
RE_KM = float(ORBIT["earth_radius_km"])
PERIOD_S = 86400.0 / float(ORBIT["tle_line2"][52:63])
ENV_NOM = SIM["tcs"]["environment"]


def face_surfaces(alpha_shift_white: float = 0.0) -> list[dict]:
    """Body faces with area-weighted alpha, eps. alpha_shift_white adds to every
    coating whose alpha is 0.17 (Z-93), for EOL sensitivity."""
    out = []
    for s in TCS["network"]["surfaces"]:
        if "normal" not in s:
            continue
        cs = s["coatings"]
        a = sum(c["fraction"] * (c["alpha"] + (alpha_shift_white if c["alpha"] == 0.17 else 0.0))
                for c in cs)
        e = sum(c["fraction"] * c["epsilon"] for c in cs)
        out.append({"node": s["node"], "n": np.array(s["normal"], float), "A": s["area_m2"],
                    "alpha": a, "eps": e, "array_face": s.get("array_face")})
    return out


def k_bol() -> float:
    al = EPS["array_losses"]
    return (1361 * EPS["cell_efficiency"] * al["inherent_degradation"]
            * (1 + al["temp_coeff_per_c"] * (al["array_temp_sunlit_c"] - al["temp_ref_c"]))
            * 0.97 * al["harness_efficiency"])


CELL_AREA = {f: EPS["solar_panels"][f"{f}_area_m2"] for f in ("px", "mx", "py", "my", "pz", "mz")}


def orbit_fluxes(beta_deg: float, S: float, alb: float, olr: float, n_phase: int = 3600,
                 surfaces: list[dict] | None = None, extract: bool = True,
                 re_km: float = RE_KM, h_km: float = H_KM) -> dict:
    """Per-face absorbed W over orbit phase u (0 = orbit noon). Returns dict of arrays."""
    surfs = surfaces if surfaces is not None else face_surfaces()
    u = np.linspace(0, 2 * math.pi, n_phase, endpoint=False)
    b = math.radians(beta_deg)
    sun = np.stack([-math.cos(b) * np.sin(u), np.full_like(u, math.sin(b)), math.cos(b) * np.cos(u)])
    rdots = math.cos(b) * np.cos(u)
    rho_r = re_km / (re_km + h_km)
    lit = ~((rdots < 0) & (np.sqrt(np.clip(1 - rdots ** 2, 0, None)) < rho_r))
    H = (re_km + h_km) / re_km
    nadir = np.array([0, 0, -1.0])
    K = k_bol()
    res = {"u": u, "lit": lit, "faces": {}}
    for sf in surfs:
        cs = np.clip(sf["n"] @ sun, 0, None) * lit
        F = albedo_view_factor_plate(float(sf["n"] @ nadir), 1.0 / H)
        q_sun = sf["alpha"] * S * sf["A"] * cs
        q_alb = sf["alpha"] * S * alb * F * sf["A"] * np.clip(rdots, 0, None)
        q_ir = sf["eps"] * olr * F * sf["A"] * np.ones_like(u)
        q_el = (K * (S / 1361) * CELL_AREA[sf["array_face"]] * cs
                if (extract and sf["array_face"]) else np.zeros_like(u))
        res["faces"][sf["node"]] = {"sun": q_sun, "alb": q_alb, "ir": q_ir, "elec": q_el,
                                    "net": q_sun + q_alb + q_ir - q_el, "F": F,
                                    "epsA": sf["eps"] * sf["A"], "A": sf["A"],
                                    "alpha": sf["alpha"], "eps": sf["eps"]}
    res["total"] = sum(d["net"] for d in res["faces"].values())
    return res


def body_epsA(surfs: list[dict] | None = None) -> float:
    return sum(s["eps"] * s["A"] for s in (surfs or face_surfaces()))


def node_capacitances() -> dict:
    return {n["name"]: (n.get("capacitance_j_per_k") or n["mass_kg"] * n["cp_j_per_kg_k"])
            for n in TCS["network"]["nodes"]}


def single_node(q_env_t: np.ndarray, p_int: float, C: float, epsA: float,
                orbits: int = 10) -> dict:
    """Orbit-average equilibrium and periodic transient of one isothermal node."""
    q_avg = float(np.mean(q_env_t))
    T_eq = ((q_avg + p_int) / (SIGMA * epsA)) ** 0.25
    n = len(q_env_t)
    dt = PERIOD_S / n
    T = T_eq
    tr = []
    for k in range(n * orbits):
        q = q_env_t[k % n] + p_int
        T += (q - SIGMA * epsA * T ** 4) * dt / C
        if k >= n * (orbits - 1):
            tr.append(T)
    tr = np.array(tr)
    return {"Q_env_W": q_avg, "T_eq_C": T_eq - K0, "mean_C": float(tr.mean() - K0),
            "min_C": float(tr.min() - K0), "max_C": float(tr.max() - K0)}


def ecl_cyl(beta_deg: float) -> float:
    r = RE_KM + H_KM
    bs = math.asin(RE_KM / r)
    b = math.radians(abs(beta_deg))
    if b >= bs:
        return 0.0
    return math.acos(math.sqrt(H_KM ** 2 + 2 * RE_KM * H_KM) / (r * math.cos(b))) / math.pi


if __name__ == "__main__":
    S, alb, olr = ENV_NOM["solar_flux_w_m2"], ENV_NOM["albedo"], ENV_NOM["earth_ir_w_m2"]
    base = json.loads((HERE / "00_baseline_check.json").read_text())["H3_face_flux_nominal"]
    out = {"inputs": {"S": S, "albedo": alb, "olr": olr, "h_km": H_KM, "re_km": RE_KM,
                      "period_s": PERIOD_S, "K_bol": k_bol()}, "cases": {}}
    for beta in (-31.2, -20.8):
        fl = orbit_fluxes(beta, S, alb, olr)
        row = {"sunlit_fraction": float(np.mean(fl["lit"])),
               "total_avg_W": float(np.mean(fl["total"])),
               "total_peak_W": float(np.max(fl["total"])), "total_min_W": float(np.min(fl["total"])),
               "faces": {}}
        for k, d in fl["faces"].items():
            row["faces"][k] = {c: float(np.mean(d[c])) for c in ("sun", "alb", "ir", "elec", "net")}
            row["faces"][k]["peak_net_W"] = float(np.max(d["net"]))
            row["faces"][k]["F"] = d["F"]
            row["faces"][k]["per_m2"] = row["faces"][k]["net"] / d["A"]
            row["faces"][k]["baseline_net"] = base[f"beta{beta:g}"][k]["net_abs"]
        b = math.radians(beta)
        sz = fl["faces"]["panel_pz"]
        smy = fl["faces"]["panel_my"]
        row["check_pz_sun_closed_W"] = sz["alpha"] * S * sz["A"] * math.cos(b) / math.pi
        row["check_my_sun_closed_W"] = smy["alpha"] * S * smy["A"] * abs(math.sin(b)) * (1 - ecl_cyl(beta))
        row["check_baseline_total_W"] = base[f"beta{beta:g}"]["total_net_abs_W"]
        out["cases"][f"beta{beta:g}"] = row
        if beta == -31.2:
            out["arrays_beta-31.2"] = {"u_deg": np.degrees(fl["u"])[::10].tolist(),
                                       "lit": fl["lit"][::10].astype(int).tolist(),
                                       **{k: d["net"][::10].tolist() for k, d in fl["faces"].items()},
                                       "total": fl["total"][::10].tolist()}
    (HERE / "ch02_orbit_flux.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    for k, r in out["cases"].items():
        print(f"{k}: sunlit {r['sunlit_fraction']:.4f} total avg {r['total_avg_W']:.2f} W "
              f"(baseline {r['check_baseline_total_W']:.2f}) peak {r['total_peak_W']:.1f} min {r['total_min_W']:.1f}")
        for f, d in r["faces"].items():
            print(f"   {f:9s} F {d['F']:.4f} sun {d['sun']:6.2f} alb {d['alb']:5.2f} ir {d['ir']:5.2f} "
                  f"el {d['elec']:5.2f} net {d['net']:6.2f} peak {d['peak_net_W']:6.2f} ({d['per_m2']:.0f} W/m2)")
        print(f"   closed-form sun +Z {r['check_pz_sun_closed_W']:.3f} vs {r['faces']['panel_pz']['sun']:.3f};"
              f" -Y {r['check_my_sun_closed_W']:.3f} vs {r['faces']['panel_my']['sun']:.3f}")
