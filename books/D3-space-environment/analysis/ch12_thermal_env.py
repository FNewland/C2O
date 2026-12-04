#!/usr/bin/env python3
"""D3 Chapter 12: the orbital thermal environment of EOSAT-1.

  12a Year scan (one orbit every 5 days from the TLE epoch): beta angle, eclipse
      fraction and duration (conical shadow); shadow limit beta*.
  12b Earth view factor of a flat plate: own numerical integration over the
      visible Earth cap vs the closed form used by the simulator
      (smo_simulator.models.thermal_network.plate_earth_view_factor, run in a
      separate process, read-only).
  12c Incident direct-solar, albedo and Earth-IR flux on each body face and the
      Sun-tracking wings over one orbit at beta = -20.8 deg (longest eclipse) and
      -31.2 deg (shortest), nominal attitude; orbit averages.
  12d Hot and cold design cases (S at perihelion/aphelion, albedo 0.35/0.25,
      OLR 261/218 W/m^2, shortest/longest eclipse) and the radiative equilibrium
      temperature of (i) the whole spacecraft as one isothermal node and (ii) each
      face as an isolated plate (peak sunlit and eclipse).
  12e Sensitivities used in the problems.

Environment values: sim/configs/eosat1/simulation.yaml tcs.environment (1361 W/m^2,
albedo 0.30, OLR 237; 218 cold / 261 hot) and docs/plan_2026-11/THERMAL_MODEL.md
(albedo 0.25 cold / 0.35 hot). Surface optical properties: subsystems/tcs.yaml.

Run: python3 analysis/ch12_thermal_env.py  (writes analysis/ch12_thermal_env.out.json)
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import yaml

import ch09_12_orbitlib as ol

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
SIG = 5.670374419e-8
FACES = {"+X": (1, 0, 0), "-X": (-1, 0, 0), "+Y": (0, 1, 0), "-Y": (0, -1, 0), "+Z": (0, 0, 1), "-Z": (0, 0, -1)}
TCS_NODE = {"+X": "panel_px", "-X": "panel_mx", "+Y": "panel_py", "-Y": "panel_my", "+Z": "panel_pz", "-Z": "panel_mz"}


def load_yaml(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


# ---------------------------------------------------------------- view factor (own route)
def vf_numeric(cos_theta, H, n=600):
    """View factor from a differential plate to a sphere, by direct integration.

    Plate at distance H (Earth radii) from the centre, normal at angle theta from
    nadir. Integrate cos(beta_p) cos(beta_e) / (pi d^2) dA over the visible cap,
    in spherical coordinates about the sub-satellite point.
    """
    th = math.acos(max(-1, min(1, cos_theta)))
    nrm = np.array([math.sin(th), 0.0, -math.cos(th)])       # plate frame: -z = nadir
    gmax = math.acos(1.0 / H)                                  # cap half-angle at Earth centre
    g = (np.arange(n) + 0.5) / n * gmax
    p = (np.arange(2 * n) + 0.5) / (2 * n) * 2 * math.pi
    G, P = np.meshgrid(g, p, indexing="ij")
    # point on Earth surface relative to plate at (0,0,0); Earth centre at (0,0,-H)
    x = np.sin(G) * np.cos(P); y = np.sin(G) * np.sin(P); z = -H + np.cos(G)
    d = np.sqrt(x * x + y * y + z * z)
    ux, uy, uz = x / d, y / d, z / d
    cos_p = ux * nrm[0] + uy * nrm[1] + uz * nrm[2]
    # Earth surface normal at the point: (sinG cosP, sinG sinP, cosG)
    cos_e = -(ux * np.sin(G) * np.cos(P) + uy * np.sin(G) * np.sin(P) + uz * np.cos(G))
    integrand = np.where((cos_p > 0) & (cos_e > 0), cos_p * cos_e / (math.pi * d * d), 0.0)
    dA = np.sin(G) * (gmax / n) * (2 * math.pi / (2 * n))
    return float((integrand * dA).sum())


def vf_closed(cos_theta, H):
    """Closed form (same formula as the simulator), re-typed here for speed."""
    c = max(-1.0, min(1.0, cos_theta)); th = math.acos(c); rho = math.asin(1.0 / H)
    if th <= 0.5 * math.pi - rho:
        return c / (H * H)
    if th >= 0.5 * math.pi + rho:
        return 0.0
    s = math.sin(th); x = math.sqrt(H * H - 1.0)
    a1 = max(-1.0, min(1.0, x / (H * s))); a2 = max(-1.0, min(1.0, -x * c / s))
    root = math.sqrt(max(0.0, 1.0 - H * H * c * c))
    return max(0.0, 0.5 - math.asin(a1) / math.pi + (c * math.acos(a2) - x * root) / (math.pi * H * H))


def vf_simulator(cos_list, H):
    code = ("import sys,json; sys.path.insert(0, %r); "
            "from smo_simulator.models.thermal_network import plate_earth_view_factor as f, tumbling_earth_view_factor as t; "
            "print(json.dumps({'vf':[f(c,%r) for c in %r], 'tumble': t(%r)}))"
            % (str(REPO / "sim" / "packages" / "smo-simulator" / "src"), H, list(cos_list), H))
    env = {"PYTHONPATH": str(REPO / "sim" / "packages" / "smo-common" / "src")}
    try:
        r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=60,
                           env={**__import__("os").environ, **env})
        return json.loads(r.stdout.strip().splitlines()[-1])
    except Exception as e:  # pragma: no cover
        return {"error": str(e)}


# ---------------------------------------------------------------- geometry
def orbit_at(day, step=20.0):
    inp = ol.inputs()
    t0 = datetime.fromisoformat(inp["t0"].replace("Z", "+00:00")) + timedelta(days=day)
    period_h = 24.0 / inp["n_rev_day"]
    return ol.track(period_h, step, start=t0)


def year_scan(day_step=5):
    rows = []
    for d in range(0, 366, day_step):
        trk = orbit_at(d, 20.0)
        sh = []
        for r in trk:
            s, dist = ol.sun_eci(r[0])
            sh.append(ol.shadow_fraction(r[4], s, dist))
        sh = np.array(sh)
        s0, dist0 = ol.sun_eci(trk[0][0])
        b = ol.beta_angle_deg(trk[0][4], trk[0][5], s0)
        rows.append((d, b, float(sh.mean()), float(sh.mean() * 24 * 60 / ol.inputs()["n_rev_day"]),
                     dist0 / ol.AU_KM))
    return rows


def orbit_fluxes(day, S0, albedo, olr, step=20.0):
    """Incident flux per face (W/m^2) over one orbit: dict face -> (solar, albedo, ir) arrays."""
    trk = orbit_at(day, step)
    keys = list(FACES) + ["wing front", "wing back"]
    out = {k: {"sol": [], "alb": [], "ir": []} for k in keys}
    tmin, shadow = [], []
    for r in trk:
        s, dist = ol.sun_eci(r[0])
        S = S0 if S0 is not None else 1361.0 * (ol.AU_KM / dist) ** 2
        sh = ol.shadow_fraction(r[4], s, dist)
        x, y, z = ol.lvlh(r[4], r[5])
        H = np.linalg.norm(r[4]) / ol.RE
        nadir = -z
        alb_cos = max(0.0, float(np.dot(z, s)))         # sub-satellite Sun elevation term
        sp = np.array([np.dot(s, x), np.dot(s, z)]); sp /= max(np.linalg.norm(sp), 1e-12)
        nw = sp[0] * x + sp[1] * z
        normals = {k: a * x + b * y + c * z for k, (a, b, c) in FACES.items()}
        normals["wing front"] = nw; normals["wing back"] = -nw
        for k, nv in normals.items():
            F = vf_closed(float(np.dot(nv, nadir)), H)
            out[k]["sol"].append(S * max(0.0, float(np.dot(nv, s))) * (1 - sh))
            out[k]["alb"].append(S * albedo * F * alb_cos)
            out[k]["ir"].append(olr * F)
        tmin.append((r[0] - trk[0][0]).total_seconds() / 60.0)
        shadow.append(sh)
    for k in out:
        for q in out[k]:
            out[k][q] = np.array(out[k][q])
    return np.array(tmin), np.array(shadow), out


def surfaces(tcs):
    """Per external surface: area, area-weighted alpha and epsilon (tcs.yaml)."""
    res = {}
    for s in tcs["network"]["surfaces"]:
        coats = s.get("coatings", [{"fraction": 1.0, "alpha": s.get("alpha"), "epsilon": s.get("epsilon")}])
        a = sum(c["fraction"] * c["alpha"] for c in coats)
        e = sum(c["fraction"] * c["epsilon"] for c in coats)
        if "wing" in s:
            key = "wing front" if s["side"] == "front" else "wing back"
            r = res.setdefault(key, {"area": 0.0, "alpha": a, "eps": e})
            r["area"] += s["area_m2"]
        else:
            face = [k for k, v in TCS_NODE.items() if v == s["node"]][0]
            res[face] = {"area": s["area_m2"], "alpha": a, "eps": e}
    return res


def main():
    sim = load_yaml(REPO / "sim" / "configs" / "eosat1" / "simulation.yaml")["tcs"]["environment"]
    tcs = load_yaml(REPO / "sim" / "configs" / "eosat1" / "subsystems" / "tcs.yaml")
    S_nom, a_nom, olr_nom = sim["solar_flux_w_m2"], sim["albedo"], sim["earth_ir_w_m2"]
    out = {"run_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "inputs": {"S": S_nom, "albedo": a_nom, "olr": olr_nom, "olr_cold": 218.0, "olr_hot": 261.0,
                      "albedo_cold": 0.25, "albedo_hot": 0.35}}

    # 12a ------------------------------------------------------------------
    rows = year_scan()
    b = np.array([r[1] for r in rows]); ef = np.array([r[2] for r in rows]); ed = np.array([r[3] for r in rows])
    i_long, i_short = int(np.argmax(ed)), int(np.argmin(ed))
    H_mean = ol.baseline.h1_orbit(ol.inputs())["a_km"] / ol.RE
    out["12a_year"] = {"beta_min_deg": float(b.min()), "beta_max_deg": float(b.max()),
                       "eclipse_fraction_min": float(ef.min()), "eclipse_fraction_max": float(ef.max()),
                       "eclipse_min_min": float(ed.min()), "eclipse_max_min": float(ed.max()),
                       "day_longest_eclipse": rows[i_long][0], "beta_longest_eclipse": rows[i_long][1],
                       "day_shortest_eclipse": rows[i_short][0], "beta_shortest_eclipse": rows[i_short][1],
                       "beta_star_deg": math.degrees(math.asin(1.0 / H_mean)),
                       "sun_distance_au_min": float(min(r[4] for r in rows)),
                       "sun_distance_au_max": float(max(r[4] for r in rows))}
    np.save(HERE / "data" / "ch12_year.npy", np.array(rows))
    # check: cylindrical-shadow closed form for the eclipse fraction at beta
    def ecl_frac_cyl(beta_deg, H):
        bb = math.radians(beta_deg)
        val = math.sqrt(max(0.0, 1 - 1 / H ** 2)) / math.cos(bb)
        return math.acos(val) / math.pi if val < 1 else 0.0
    out["12a_check_cylindrical"] = {
        "frac_at_beta_longest": ecl_frac_cyl(rows[i_long][1], H_mean),
        "frac_at_beta_shortest": ecl_frac_cyl(rows[i_short][1], H_mean)}
    out["12a_solar_flux_extremes"] = {"perihelion_W_m2": 1361.0 / 0.98329 ** 2,
                                      "aphelion_W_m2": 1361.0 / 1.01671 ** 2,
                                      "config_comment_implies_S0": 1414.0 * 0.98329 ** 2}

    # 12b ------------------------------------------------------------------
    H = H_mean
    cosl = [1.0, 0.8, 0.5, 0.3, 0.0, -0.2, -0.36, -0.5, -1.0]
    num = [vf_numeric(c, H) for c in cosl]
    clo = [vf_closed(c, H) for c in cosl]
    simv = vf_simulator(cosl, H)
    out["12b_view_factor"] = {"H": H, "cos": cosl, "numeric": num, "closed_form": clo,
                              "simulator": simv.get("vf"), "simulator_tumble": simv.get("tumble"),
                              "max_abs_diff_numeric_vs_closed": max(abs(a - c) for a, c in zip(num, clo)),
                              "nadir_limit_1_over_H2": 1 / H ** 2,
                              "tumble_closed": 0.5 * (1 - math.sqrt(1 - 1 / H ** 2)),
                              "albedo_vf_nadir_513": 1 / H ** 2}

    # 12c ------------------------------------------------------------------
    srf = surfaces(tcs)
    out["12c_surfaces"] = srf
    res = {}
    for label, day in (("beta_long", rows[i_long][0]), ("beta_short", rows[i_short][0])):
        t, sh, fl = orbit_fluxes(day, S_nom, a_nom, olr_nom)
        res[label] = {"day": day, "beta": rows[i_long if label == "beta_long" else i_short][1],
                      "faces": {k: {q: float(v.mean()) for q, v in d.items()} for k, d in fl.items()}}
        for k in res[label]["faces"]:
            f = res[label]["faces"][k]
            f["total"] = f["sol"] + f["alb"] + f["ir"]
            f["peak_total"] = float((fl[k]["sol"] + fl[k]["alb"] + fl[k]["ir"]).max())
        if label == "beta_long":
            np.save(HERE / "data" / "ch12_orbit_flux_long.npy", np.column_stack(
                [t, sh] + [fl[k][q] for k in list(FACES) + ["wing front", "wing back"] for q in ("sol", "alb", "ir")]))
    out["12c_orbit_flux_nominal_env"] = res

    # 12d ------------------------------------------------------------------
    cases = {"hot": dict(S=1361.0 / 0.98329 ** 2, alb=0.35, olr=261.0, day=rows[i_short][0]),
             "cold": dict(S=1361.0 / 1.01671 ** 2, alb=0.25, olr=218.0, day=rows[i_long][0]),
             "nominal_long": dict(S=S_nom, alb=a_nom, olr=olr_nom, day=rows[i_long][0])}
    eps_cfg = load_yaml(REPO / "sim" / "configs" / "eosat1" / "subsystems" / "eps.yaml")
    cell = {"+X": eps_cfg["solar_panels"]["px_area_m2"], "-X": eps_cfg["solar_panels"]["mx_area_m2"],
            "+Y": eps_cfg["solar_panels"]["py_area_m2"], "-Y": eps_cfg["solar_panels"]["my_area_m2"],
            "+Z": eps_cfg["solar_panels"]["pz_area_m2"], "-Z": eps_cfg["solar_panels"]["mz_area_m2"]}
    eta_cell = 292.0 / 1361.0       # eps.yaml array_losses: K = 292 W/m2 BOL at 1361 W/m2
    # orbit-average loads, O1 NUMBER_LOG (sim/tools/power_budget.py, EOL sizing case)
    loads = {"hot": 26.5, "cold": 19.9, "nominal_long": 22.9}
    out["12d_inputs"] = {"cell_area_m2": cell, "eta_cell_delivered": eta_cell, "loads_W": loads}
    eq = {}
    for name, cfg in cases.items():
        t, sh, fl = orbit_fluxes(cfg["day"], cfg["S"], cfg["alb"], cfg["olr"])
        q_abs = 0.0; ea = 0.0; per_face = {}
        q_abs_t = np.zeros_like(t)
        for k, s in srf.items():
            qa = s["alpha"] * (fl[k]["sol"] + fl[k]["alb"]) + s["eps"] * fl[k]["ir"]   # W/m^2 absorbed
            q_abs_t += qa * s["area"]
            q_abs += float(qa.mean()) * s["area"]; ea += s["eps"] * s["area"]
            # isolated plate: radiates from its outer face only
            per_face[k] = {"T_peak_C": (qa.max() / (s["eps"] * SIG)) ** 0.25 - 273.15,
                           "T_min_C": (max(qa.min(), 1e-9) / (s["eps"] * SIG)) ** 0.25 - 273.15,
                           "T_orbit_avg_flux_C": (qa.mean() / (s["eps"] * SIG)) ** 0.25 - 273.15,
                           "q_abs_mean_W_m2": float(qa.mean()), "q_abs_max_W_m2": float(qa.max()),
                           "q_abs_min_W_m2": float(qa.min())}
        T_sc = (q_abs / (ea * SIG)) ** 0.25
        wf, wb = srf["wing front"], srf["wing back"]
        qw = (wf["alpha"] * (fl["wing front"]["sol"] + fl["wing front"]["alb"]) + wf["eps"] * fl["wing front"]["ir"]
              + wb["alpha"] * (fl["wing back"]["sol"] + fl["wing back"]["alb"]) + wb["eps"] * fl["wing back"]["ir"])
        qw_net = qw - eta_cell * 0.84 * fl["wing front"]["sol"]      # cells cover 84 % of the front
        wing2 = {"T_peak_C": (qw_net.max() / ((wf["eps"] + wb["eps"]) * SIG)) ** 0.25 - 273.15,
                 "T_avgflux_C": (qw_net.mean() / ((wf["eps"] + wb["eps"]) * SIG)) ** 0.25 - 273.15,
                 "T_min_C": (max(qw_net.min(), 1e-9) / ((wf["eps"] + wb["eps"]) * SIG)) ** 0.25 - 273.15}
        qb = sum(float((srf[k]["alpha"] * (fl[k]["sol"] + fl[k]["alb"]) + srf[k]["eps"] * fl[k]["ir"]).mean()) * srf[k]["area"]
                 for k in FACES)
        eab = sum(srf[k]["eps"] * srf[k]["area"] for k in FACES)
        pel = sum(eta_cell * cell[k] * float(fl[k]["sol"].mean()) for k in FACES)
        qnet = qb - pel + loads[name]
        body = {"Q_abs_body_W": qb, "P_elec_body_W": pel, "Q_int_W": loads[name], "Q_net_W": qnet,
                "sum_epsA_body_m2": eab, "T_body_C": (qnet / (eab * SIG)) ** 0.25 - 273.15,
                "T_body_no_internal_C": ((qb - pel) / (eab * SIG)) ** 0.25 - 273.15}
        eq[name] = {**{k: v for k, v in cfg.items()}, "Q_abs_orbit_avg_W": q_abs, "sum_epsA_m2": ea,
                    "T_single_node_C": T_sc - 273.15, "Q_abs_max_W": float(q_abs_t.max()),
                    "Q_abs_min_W": float(q_abs_t.min()), "faces": per_face,
                    "eclipse_fraction": float(sh.mean()), "body": body, "wing_two_sided": wing2}
    out["12d_cases"] = eq
    out["12d_hot_minus_cold_single_node_K"] = eq["hot"]["T_single_node_C"] - eq["cold"]["T_single_node_C"]
    out["12d_hot_minus_cold_Qabs_W"] = eq["hot"]["Q_abs_orbit_avg_W"] - eq["cold"]["Q_abs_orbit_avg_W"]
    out["12d_body_hot_minus_cold_K"] = eq["hot"]["body"]["T_body_C"] - eq["cold"]["body"]["T_body_C"]
    # 12e sensitivities ------------------------------------------------------
    T0 = eq["nominal_long"]["body"]["T_body_C"] + 273.15
    Q0 = eq["nominal_long"]["body"]["Q_net_W"]
    out["12e_dT_dQ_K_per_W"] = T0 / (4 * Q0)
    # Z-93 plate facing the Sun: problem 12.1
    out["12e_Z93_plate_sun_front_only_C"] = (0.17 * 1361.0 / (0.92 * SIG)) ** 0.25 - 273.15
    out["12e_Z93_plate_sun_both_sides_C"] = (0.17 * 1361.0 / (2 * 0.92 * SIG)) ** 0.25 - 273.15
    # absorptance change on the -Z radiator: +0.05 on the Z-93 fraction (UV, ch10)
    sm = srf["-Z"]
    t, sh, fl = orbit_fluxes(rows[i_long][0], S_nom, a_nom, olr_nom)
    for da in (0.0, 0.05):
        a = sm["alpha"] + 0.85 * da
        qa = a * (fl["-Z"]["sol"] + fl["-Z"]["alb"]) + sm["eps"] * fl["-Z"]["ir"]
        out[f"12e_minusZ_plate_T_avg_flux_C_da{da}"] = (qa.mean() / (sm["eps"] * SIG)) ** 0.25 - 273.15
    q_alpha = sum(srf[k]["area"] * (fl[k]["sol"].mean() + fl[k]["alb"].mean()) * 0.05
                  * (0.27 if k in ("+X", "-X") else 0.18 if k in ("+Y", "-Y") else 0.20 if k == "+Z" else 0.85)
                  for k in FACES)
    out["12e_spacecraft_dQ_W_for_Z93_da0p05"] = q_alpha
    out["12e_spacecraft_dT_K_for_Z93_da0p05"] = q_alpha * T0 / (4 * Q0)
    txt = json.dumps(out, indent=2, default=float)
    (HERE / "ch12_thermal_env.out.json").write_text(txt, encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main()
