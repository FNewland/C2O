#!/usr/bin/env python3
"""S1 Spacecraft Structures -- baseline check of the EOSAT-1 numbers the volume rests on.

Reads the EOSAT-1 configuration (sim/configs/eosat1/) and computes six headline
numbers, each with an independent check:

  H1  Mass against the deployer limits (CDS Rev 14.1 Table 1; EXOpod Nova UM Table 1),
      and the closure of the TCS node-mass split against the 12.0 kg dry mass.
  H2  Stowed and deployed mass properties: uniform-box inertia against aocs.yaml,
      plus the deployed-wing contribution.
  H3  Random-vibration levels (g_rms): SpaceX RPUG v11 Table 4-6 MPE, GEVS Table 2.4-4
      workmanship, GEVS Table 2.4-3 generalised levels, and the EOSAT-1 protoflight
      envelope [EXTENSION E-03].
  H4  First mode of one stowed solar-wing panel as a simply supported plate
      [ASSUMED properties, EXTENSION E-06]: closed form vs finite-difference eigen-solve.
  H5  Miles' equation response of the imager on its bracket [ASSUMED f_n, Q]:
      Miles vs exact SDOF integration over the full input spectrum.
  H6  The ECSS-E-ST-32-10C Rev.2 Corr.1 factor chain on limit load (Phase B and
      after test correlation), compared with GEVS and NASA-STD-5001B.

Run from anywhere:  python3 books/S1-spacecraft-structures/analysis/00_baseline_check.py
Writes analysis/out/00_baseline_check.json and prints a report.
Standard library + numpy + scipy + PyYAML only.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import yaml
from scipy.sparse import diags, identity, kron
from scipy.sparse.linalg import eigsh

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
OUT = HERE / "out"
G0 = 9.80665  # m/s^2, standard gravity


def load(rel: str) -> dict:
    with open(CFG / rel, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


# ----------------------------------------------------------------------------
# Random-vibration helpers (log-log straight segments between breakpoints)
# ----------------------------------------------------------------------------
def grms_breakpoints(f: list[float], asd: list[float]) -> float:
    """Exact g_rms of a PSD defined by breakpoints joined by straight lines in log-log."""
    total = 0.0
    for (f1, p1), (f2, p2) in zip(zip(f, asd), zip(f[1:], asd[1:])):
        n = math.log(p2 / p1) / math.log(f2 / f1)  # slope in log-log
        if abs(n + 1.0) < 1e-12:
            total += p1 * f1 * math.log(f2 / f1)
        else:
            total += p1 * f1 / (n + 1.0) * ((f2 / f1) ** (n + 1.0) - 1.0)
    return math.sqrt(total)


def slope_profile(f0: float, p0: float, segs: list[tuple[float, float | None, float | None]]):
    """Build breakpoints from a start point and segments (f_end, dB/oct or None, flat level or None)."""
    f, p = [f0], [p0]
    for f_end, db_oct, level in segs:
        if level is not None:
            f.append(f_end)
            p.append(level)
        else:
            n = db_oct / (10.0 * math.log10(2.0))  # dB/oct -> log-log slope
            f.append(f_end)
            p.append(p[-1] * (f_end / f[-2]) ** n)
    return f, p


def asd_at(fq: np.ndarray, f: list[float], p: list[float]) -> np.ndarray:
    """Log-log interpolation of a breakpoint PSD."""
    return np.exp(np.interp(np.log(fq), np.log(f), np.log(p)))


def grms_numeric(fq: np.ndarray, asd: np.ndarray) -> float:
    return math.sqrt(np.trapezoid(asd, fq))


def main() -> dict:
    prop = load("subsystems/prop.yaml")
    aocs = load("subsystems/aocs.yaml")
    eps = load("subsystems/eps.yaml")
    tcs = load("subsystems/tcs.yaml")
    geom = load("geometry.yaml")

    res: dict = {"inputs": {}, "H": {}}

    # ------------------------------------------------------------------ H1
    PROP_DRY_KG = 0.82        # iodine thruster dry (tcs.yaml comment; prop.yaml estimate 1.2 - 0.378)
    m_dry = float(prop["sc_dry_mass_kg"])
    m_prop = float(prop["propellant_mass_kg"])
    m_wet = m_dry + m_prop
    cds_6u = 12.00            # CDS Rev 14.1 Table 1 (typical maximum, 6U)
    nova_6u = 14.0            # EXOpod Nova UM Rev 1.2 Table 1, 6U (340.5 mm rails)
    nova_6uxl = 16.0          # same table, 6UXL (365.9 mm rails)
    nodes = tcs["network"]["nodes"]
    node_mass = {}
    for n in nodes:
        if "mass_kg" in n:
            node_mass[n["name"]] = float(n["mass_kg"])
    # Nodes given as capacitance: battery 0.5 kg BPX + 0.1 kg bracket (comment);
    # iodine thruster 0.82 kg dry (tcs.yaml mass comment; its prop and thruster nodes are
    # 600 and 200 J/K, both inside the 0.82 kg). Iodine baseline 2026-12-04: the former
    # LMP-103S module was 1.15 kg dry, so the unallocated mass grows from 0.77 to 1.10 kg.
    node_mass["battery"] = 0.5 + 0.1
    node_mass["prop_dry"] = PROP_DRY_KG
    sum_nodes = sum(node_mass.values())
    res["H"]["H1"] = {
        "m_dry_kg": m_dry, "m_prop_kg": m_prop, "m_wet_kg": m_wet,
        "cds_6u_kg": cds_6u, "excess_over_cds_kg": m_wet - cds_6u,
        "excess_over_cds_pct": 100 * (m_wet - cds_6u) / cds_6u,
        "nova_6u_kg": nova_6u, "margin_nova_6u_pct": 100 * (nova_6u - m_wet) / nova_6u,
        "nova_6uxl_kg": nova_6uxl, "margin_nova_6uxl_pct": 100 * (nova_6uxl - m_wet) / nova_6uxl,
        "tcs_node_sum_dry_kg": sum_nodes, "tcs_unallocated_kg": m_dry - sum_nodes,
        "check_aocs_mass_kg": float(aocs["mass_properties"]["mass_kg"]),
        "check_bus_length_m": geom["bus"]["size_m"][2],
    }

    # ------------------------------------------------------------------ H1b
    # Centre of gravity from the PROPOSED unit layout [EXTENSION E-10]. Body frame
    # (geometry.yaml): origin at the geometric centre, X 0.100 m, Y 0.226 m, Z 0.366 m.
    # Positions are unit centroids in metres; masses from tcs.yaml / prop.yaml.
    a_, b_, c_ = geom["bus"]["size_m"]
    layout = {
        "structure":   (3.20, (0.000, 0.000, 0.000)),
        "unallocated": (m_dry - sum_nodes, (0.000, 0.000, 0.000)),
        "panel_px":    (0.42, (+a_ / 2, 0.0, 0.0)),
        "panel_mx":    (0.42, (-a_ / 2, 0.0, 0.0)),
        "panel_py":    (0.19, (0.0, +b_ / 2, 0.0)),
        "panel_my":    (0.19, (0.0, -b_ / 2, 0.0)),
        "panel_pz":    (0.12, (0.0, 0.0, +c_ / 2)),
        "panel_mz":    (0.15, (0.0, 0.0, -c_ / 2)),
        "wing_py":     (1.07, (0.0, +b_ / 2 + 0.010, 0.0)),   # stowed, 10 mm stack
        "wing_my":     (1.07, (0.0, -b_ / 2 - 0.010, 0.0)),
        "payload":     (1.10, (0.0, 0.000, -0.183 + 0.176 / 2)),    # geometry.yaml payload on -Z centreline; 176 mm along Z
        "prop_dry":    (PROP_DRY_KG, (0.0, 0.000, +0.052)),    # iodine unit above the imager (as the former 1U module)
        "propellant":  (m_prop, (0.0, 0.000, +0.052)),
        "battery":     (0.60, (0.0, -0.075, -0.090)),
        "obc":         (0.35, (0.0, +0.075, -0.090)),
        "ttc":         (0.30, (0.0, +0.075, +0.100)),
        "aocs":        (0.90, (0.0, -0.075, +0.100)),
    }
    M_lay = sum(mm for mm, _ in layout.values())
    cg = np.sum([mm * np.array(r) for mm, r in layout.values()], axis=0) / M_lay
    cg_dry = (cg * M_lay - m_prop * np.array(layout["propellant"][1])) / (M_lay - m_prop)
    lim = np.array([0.020, 0.045, 0.070])   # CDS Table 2, 6U, mapped to EOSAT-1 axes
    thr = np.array(geom["thrusters"][0]["position_m"])
    off_thrust = math.hypot(cg[1] - thr[1], cg[2] - thr[2])  # thrust along +X
    res["H"]["H1b"] = {
        "layout_mass_kg": M_lay, "cg_wet_m": cg.round(4).tolist(), "cg_dry_m": cg_dry.round(4).tolist(),
        "cds_limits_m": lim.tolist(), "within_cds": bool(np.all(np.abs(cg) <= lim)),
        "cg_offset_from_thrust_line_mm": 1000 * off_thrust,
        "prop_yaml_thrust_offset_mm": float(prop["thrust_offset_mm"]),
        "cg_shift_wet_to_dry_mm": (1000 * (cg_dry - cg)).round(2).tolist(),
    }

    # ------------------------------------------------------------------ H2
    a, b, c = geom["bus"]["size_m"]          # X, Y, Z body dimensions
    I_cfg = np.array(aocs["mass_properties"]["inertia_kgm2"], dtype=float)
    m = m_dry
    I_box = m / 12.0 * np.array([b**2 + c**2, a**2 + c**2, a**2 + b**2])
    # Deployed wings: two panels of 0.209 m outward from each +-Y face (geometry.yaml),
    # wing mass 1.07 kg each (tcs.yaml); treat each wing as a uniform plate in the
    # Y-Z plane spanning y = b/2 .. b/2 + 2*0.209, z = -0.171 .. +0.171.
    w_mass = node_mass["wing_py"]
    span = geom["wings"][0]["panel_size_m"][0] * geom["wings"][0]["panels"]
    height = geom["wings"][0]["panel_size_m"][1]
    y0, y1 = b / 2, b / 2 + span
    # wings lie along Y: they add mainly to Ixx and Izz
    y2_mean = (y1**3 - y0**3) / (3 * (y1 - y0))            # mean of y^2 over the span
    z2_mean = height**2 / 12.0
    dIxx_one = w_mass * (y2_mean + z2_mean)
    dIzz_one = w_mass * y2_mean
    dIyy_one = w_mass * z2_mean
    # Stowed: wings folded against +-Y faces (body mass unchanged, box idealisation).
    # Deployed: remove wing mass from the box, add the wings outboard.
    I_core = (m - 2 * w_mass) / 12.0 * np.array([b**2 + c**2, a**2 + c**2, a**2 + b**2])
    I_dep = I_core + 2 * np.array([dIxx_one, dIyy_one, dIzz_one])
    dev_stowed = (np.diag(I_cfg) - I_box) / I_box
    res["H"]["H2"] = {
        "I_config_diag_kgm2": np.diag(I_cfg).round(4).tolist(),
        "I_uniform_box_stowed_kgm2": I_box.round(4).tolist(),
        "dev_config_vs_box_pct": (100 * dev_stowed).round(1).tolist(),
        "I_deployed_estimate_kgm2": I_dep.round(4).tolist(),
        "deployed_over_config_ratio": (I_dep / np.diag(I_cfg)).round(2).tolist(),
        "geometric_centre_m": [0.0, 0.0, 0.0],
    }

    # ------------------------------------------------------------------ H3
    spx_f = [20, 50, 700, 800, 925, 2000]
    spx_p = [0.01, 0.015, 0.015, 0.03, 0.03, 0.00644]       # RPUG v11 Table 4-6
    g_spx = grms_breakpoints(spx_f, spx_p)
    wm_f, wm_p = [20.0, 80.0, 500.0, 2000.0], [0.010047545726038321, 0.04, 0.04, 0.010047545726038321]  # GEVS Table 2.4-4 workmanship; plateau exactly 0.04 g2/Hz 80-500 Hz, +/-3 dB/oct from it, as tools/testlevels (review 2026-12-03; the slopes were previously built from 20 Hz, which tilted the plateau to 0.0398-0.0400)
    g_wm = grms_breakpoints(wm_f, wm_p)
    q_f, q_p = [20.0, 50.0, 800.0, 2000.0], [0.025761024207539975, 0.16, 0.16, 0.025761024207539975]  # GEVS Table 2.4-3 qualification; plateau exactly 0.16, +/-6 dB/oct from it, as tools/testlevels (review 2026-12-03)
    a_f, a_p = [20.0, 50.0, 800.0, 2000.0], [0.012880512103769988, 0.08, 0.08, 0.012880512103769988]  # GEVS Table 2.4-3 acceptance; plateau exactly 0.08, +/-6 dB/oct from it, as tools/testlevels (review 2026-12-03)
    g_q, g_a = grms_breakpoints(q_f, q_p), grms_breakpoints(a_f, a_p)
    # EOSAT-1 protoflight envelope [EXTENSION E-03]: max(MPE + 3 dB, GEVS workmanship)
    fq = np.geomspace(20, 2000, 20001)
    env = np.maximum(2.0 * asd_at(fq, spx_f, spx_p), asd_at(fq, wm_f, wm_p))
    g_env = grms_numeric(fq, env)
    g_spx_num = grms_numeric(fq, asd_at(fq, spx_f, spx_p))
    g_spx3 = grms_breakpoints(spx_f, [2 * p for p in spx_p])
    res["H"]["H3"] = {
        "spacex_mpe_grms": g_spx, "spacex_mpe_published_grms": 5.57,
        "spacex_mpe_numeric_check_grms": g_spx_num,
        "spacex_mpe_plus3dB_grms": g_spx3,
        "gevs_workmanship_grms": g_wm, "gevs_workmanship_published_grms": 6.8,
        "gevs_2_4_3_qual_grms": g_q, "gevs_2_4_3_qual_published": 14.1,
        "gevs_2_4_3_acc_grms": g_a, "gevs_2_4_3_acc_published": 10.0,
        "eosat1_pf_envelope_grms": g_env,
        "eosat1_pf_envelope_asd_at_300Hz": float(np.interp(300, fq, env)),
    }

    # ------------------------------------------------------------------ H4
    # One stowed wing panel, simply supported on all edges [ASSUMPTION, E-06]:
    wing = geom["wings"][0]
    pa, pb = wing["panel_size_m"]               # 0.209 x 0.342 m
    m_panel = w_mass / wing["panels"]           # 0.535 kg (includes hinge/HDRM share)
    h = 1.6e-3                                  # [ASSUMPTION] FR-4 substrate thickness
    E, nu = 20e9, 0.13                          # [ASSUMPTION] FR-4 in-plane modulus, Poisson
    D = E * h**3 / (12 * (1 - nu**2))
    rho_h = m_panel / (pa * pb)                 # areal density incl. cells and hardware
    f11 = (math.pi / 2) * (1 / pa**2 + 1 / pb**2) * math.sqrt(D / rho_h)
    # Independent route: finite-difference eigen-solve of D*del^4 w = rho_h*omega^2*w
    # with simply supported edges (w = 0, del^2 w = 0) => operator = L_D^2.
    def fd_f11(nx: int, ny: int) -> float:
        hx, hy = pa / (nx + 1), pb / (ny + 1)
        Lx = diags([1.0, -2.0, 1.0], [-1, 0, 1], shape=(nx, nx)) / hx**2
        Ly = diags([1.0, -2.0, 1.0], [-1, 0, 1], shape=(ny, ny)) / hy**2
        L = kron(identity(ny), Lx) + kron(Ly, identity(nx))
        A = (L @ L).tocsc()
        lam = eigsh(A, k=1, sigma=0, which="LM", return_eigenvectors=False)[0]
        return math.sqrt(D / rho_h * lam) / (2 * math.pi)
    f_fd = [fd_f11(n, int(n * pb / pa)) for n in (20, 40, 80)]
    # Richardson extrapolation (O(h^2)) from the two finest grids
    f_fd_rich = (4 * f_fd[2] - f_fd[1]) / 3
    res["H"]["H4"] = {
        "panel_a_m": pa, "panel_b_m": pb, "m_panel_kg": m_panel, "h_m": h,
        "E_Pa": E, "nu": nu, "D_Nm": D, "rho_h_kg_m2": rho_h,
        "f11_closed_form_Hz": f11, "f11_fd_grids_Hz": f_fd, "f11_fd_richardson_Hz": f_fd_rich,
        "requirement_spacex_min_Hz": 40.0,
    }

    # ------------------------------------------------------------------ H5
    fn, Q = 300.0, 10.0                         # [ASSUMPTION] imager-on-bracket mode
    asd_fn = float(np.interp(fn, fq, env))
    g_miles = math.sqrt(math.pi / 2 * fn * Q * asd_fn)
    zeta = 1 / (2 * Q)
    r = fq / fn
    T2 = (1 + (2 * zeta * r) ** 2) / ((1 - r**2) ** 2 + (2 * zeta * r) ** 2)
    g_exact = grms_numeric(fq, T2 * env)
    m_imager = node_mass["payload"]
    res["H"]["H5"] = {
        "fn_Hz": fn, "Q": Q, "asd_at_fn_g2Hz": asd_fn,
        "grms_miles": g_miles, "grms_exact_sdof": g_exact,
        "peak_3sigma_miles_g": 3 * g_miles,
        "imager_mass_kg": m_imager,
        "equiv_static_force_3sigma_N": 3 * g_miles * G0 * m_imager,
    }

    # ------------------------------------------------------------------ H6
    KQ, KA, KP = 1.25, 1.0, 1.0                 # ECSS-E-ST-32-10C Rev.2 Corr.1 Table 4-2; KP project
    FOSY, FOSU = 1.1, 1.25                      # Table 4-3 metallic, test-verified
    FOSY_a, FOSU_a = 1.25, 2.0                  # Table 4-3 metallic, analysis only
    chain = {}
    for label, KM in (("phaseB_KM1.2", 1.2), ("correlated_KM1.0", 1.0)):
        A_ = KQ * KP * KM
        chain[label] = {"design_factor": A_, "yield_on_limit": A_ * FOSY, "ultimate_on_limit": A_ * FOSU}
    # Satellite column of Table 4-1: Coef A = KQ x KP x KM in every case; only the
    # FOS change when the structure is verified by analysis alone (Table 4-3).
    A_a = KQ * KP * 1.2
    chain["analysis_only_KM1.2"] = {"design_factor": A_a,
                                     "yield_on_limit": A_a * FOSY_a,
                                     "ultimate_on_limit": A_a * FOSU_a}
    res["H"]["H6"] = {
        "ecss": chain,
        "gevs_protoflight": {"test_factor": 1.25, "FoS_yield": 1.25, "FoS_ultimate": 1.4,
                             "analysis_only_yield": 2.0, "analysis_only_ultimate": 2.6},
        "nasa_std_5001b_protoflight": {"test_factor": 1.2, "yield": 1.25, "ultimate": 1.4},
    }
    # example: QS rail-end bearing under SpaceX dispenser axial limit 10 g (RPUG Table 4-1)
    n_ax = 10.0
    F_limit = m_wet * n_ax * G0
    A_end = 6.5e-3 * 6.5e-3                     # CDS minimum rail-end contact 6.5 x 6.5 mm
    sigma_limit = F_limit / 4 / A_end
    sy_7075 = 503e6                             # [ASSUMPTION] typical, not an MMPDS allowable
    k_y = chain["phaseB_KM1.2"]["yield_on_limit"]
    res["H"]["H6"]["rail_end_example"] = {
        "n_axial_g": n_ax, "F_limit_N": F_limit, "sigma_limit_MPa": sigma_limit / 1e6,
        "MoS_yield_phaseB": sy_7075 / (k_y * sigma_limit) - 1,
    }

    res["inputs"] = {
        "prop.yaml:sc_dry_mass_kg": m_dry, "prop.yaml:propellant_mass_kg": m_prop,
        "geometry.yaml:bus.size_m": [a, b, c],
        "geometry.yaml:wings[0].panel_size_m": [pa, pb], "geometry.yaml:wings[0].panels": wing["panels"],
        "tcs.yaml:network.nodes(mass_kg)": node_mass,
        "aocs.yaml:mass_properties.inertia_kgm2": I_cfg.tolist(),
        "eps.yaml:solar_panels.wing_deploy_time_s": eps["solar_panels"]["wing_deploy_time_s"],
    }
    return res


def report(res: dict) -> None:
    H = res["H"]
    h1, h2, h3, h4, h5, h6 = (H[k] for k in ("H1", "H2", "H3", "H4", "H5", "H6"))
    print("S1 baseline check -- EOSAT-1")
    print(f"H1 wet mass {h1['m_wet_kg']:.2f} kg; over CDS 6U {h1['cds_6u_kg']:.2f} kg by "
          f"{h1['excess_over_cds_kg']:.2f} kg ({h1['excess_over_cds_pct']:.1f} %); margin to Nova 6U "
          f"{h1['margin_nova_6u_pct']:.1f} %, 6UXL {h1['margin_nova_6uxl_pct']:.1f} %")
    print(f"   TCS node masses sum to {h1['tcs_node_sum_dry_kg']:.2f} kg dry; unallocated "
          f"{h1['tcs_unallocated_kg']:.2f} kg of {h1['m_dry_kg']:.1f} kg")
    c1 = H["H1b"]
    print(f"H1b CG wet {c1['cg_wet_m']} m, dry {c1['cg_dry_m']} m; within CDS {c1['within_cds']}; "
          f"offset from thrust line {c1['cg_offset_from_thrust_line_mm']:.1f} mm (prop.yaml {c1['prop_yaml_thrust_offset_mm']} mm)")
    print(f"H2 config diag {h2['I_config_diag_kgm2']}; uniform box {h2['I_uniform_box_stowed_kgm2']} "
          f"(dev {h2['dev_config_vs_box_pct']} %); deployed est {h2['I_deployed_estimate_kgm2']}")
    print(f"H3 SpaceX MPE {h3['spacex_mpe_grms']:.2f} g (pub 5.57; numeric {h3['spacex_mpe_numeric_check_grms']:.2f}); "
          f"+3 dB {h3['spacex_mpe_plus3dB_grms']:.2f}; GEVS wm {h3['gevs_workmanship_grms']:.2f} (pub 6.8); "
          f"GEVS 2.4-3 {h3['gevs_2_4_3_qual_grms']:.1f}/{h3['gevs_2_4_3_acc_grms']:.1f} (pub 14.1/10.0); "
          f"EOSAT-1 PF envelope {h3['eosat1_pf_envelope_grms']:.2f} g")
    print(f"H4 stowed panel f11 closed {h4['f11_closed_form_Hz']:.1f} Hz; FD {['%.2f' % x for x in h4['f11_fd_grids_Hz']]} "
          f"-> {h4['f11_fd_richardson_Hz']:.2f} Hz")
    print(f"H5 Miles {h5['grms_miles']:.2f} g rms (exact SDOF {h5['grms_exact_sdof']:.2f}); 3-sigma "
          f"{h5['peak_3sigma_miles_g']:.1f} g; {h5['equiv_static_force_3sigma_N']:.0f} N on {h5['imager_mass_kg']} kg")
    for k, v in h6["ecss"].items():
        print(f"H6 {k}: design {v['design_factor']:.3f}, yield x{v['yield_on_limit']:.4f}, ult x{v['ultimate_on_limit']:.4f}")
    re_ = h6["rail_end_example"]
    print(f"   rail end: {re_['F_limit_N']:.0f} N, {re_['sigma_limit_MPa']:.2f} MPa, MoS_y {re_['MoS_yield_phaseB']:.0f}")


if __name__ == "__main__":
    out = main()
    OUT.mkdir(exist_ok=True)
    with open(OUT / "00_baseline_check.json", "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2, default=float)
    report(out)
