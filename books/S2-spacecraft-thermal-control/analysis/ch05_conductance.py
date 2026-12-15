#!/usr/bin/env python3
"""S2 Chapter 5: conductances, joints, mounts and time constants of EOSAT-1.

  M  Material conductivities at 293 K from the NIST cryogenic material property
     fits (6061-T6, Ti-6Al-4V, OFHC copper RRR 50, G-10 CR normal and warp).
     Check: the fits are evaluated at 300 K as well and compared with the
     familiar room-temperature values (dimensional/plausibility check).
  WE5.1  Panel-to-structure conductance budget (X6): fastener counts that give
     the configured 1.5 / 1.0 / 0.6 W/K with the per-fastener conductances of
     NASA SOA 2022 Table 7-3 (4-40 class: 0.26 W/K small stiff, 0.132 W/K large
     thin), and the resulting fastener pitch along each panel's perimeter.
  WE5.2  The imager island: titanium standoffs that reproduce panel_mz-structure
     0.04 W/K and G-10 washers for payload-structure 0.02 W/K; what aluminium
     standoffs would give instead.
  WE5.2b Battery standoffs: four aluminium standoff paths (joint + standoff +
     joint in series) against the configured 0.25 + 0.05 W/K.
  WE5.2c OBC stack: in-plane spreading conductance of a PC/104 board with copper
     planes (2-D finite-difference solve, heat generated uniformly, sinks at the
     four corner standoffs) and the stack conductance against 0.6 W/K.
     Check: FD grid refinement; the 1-D strip limit.
  WE5.4  Node time constants (from ch06_network.Model.taus) and the OBC
     self-heating rise P/G with and without a filler.
  Fillers: conductance of a gap pad (SOA 2022 7.2.5 material classes).
  Problem answers 5.1-5.7.

Run: python3 ch05_conductance.py -> ch05_conductance.json
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from scipy.sparse import lil_matrix
from scipy.sparse.linalg import spsolve

from ch06_network import Model, SIGMA, K0, TCS, NET

HERE = Path(__file__).resolve().parent

# ── NIST cryogenic material property fits (trc.nist.gov, checked 2026-12-01) ──
POLY = {
    "Al6061-T6": [0.07918, 1.0957, -0.07277, 0.08084, 0.02803, -0.09464, 0.04179, -0.00571, 0.0],
    "Ti-6Al-4V": [-5107.8774, 19240.422, -30789.064, 27134.756, -14226.379, 4438.2154, -763.07767, 55.796592, 0.0],
    "G10-normal": [-4.1236, 13.788, -26.068, 26.272, -14.663, 4.4954, -0.6905, 0.0397, 0.0],
    "G10-warp": [-2.64827, 8.80228, -24.8998, 41.1625, -39.8754, 23.1778, -7.95635, 1.48806, -0.11701],
}
CU_RRR50 = [1.8743, -0.41538, -0.6018, 0.13294, 0.26426, -0.0219, -0.051276, 0.0014871, 0.003723]


def k_poly(name: str, T: float) -> float:
    x = math.log10(T)
    return 10 ** sum(c * x ** i for i, c in enumerate(POLY[name]))


def k_cu(T: float) -> float:
    a, b, c, d, e, f, g, h, i = CU_RRR50
    num = a + c * T ** 0.5 + e * T + g * T ** 1.5 + i * T ** 2
    den = 1 + b * T ** 0.5 + d * T + f * T ** 1.5 + h * T ** 2
    return 10 ** (num / den)


def k_all(T: float) -> dict:
    d = {n: k_poly(n, T) for n in POLY}
    d["Cu-OFHC-RRR50"] = k_cu(T)
    return d


# SOA 2022 Table 7-3, per-fastener conductance [W/K]: (small stiff, large thin)
JOINT = {"2-56": (0.21, 0.105), "4-40": (0.26, 0.132), "6-32": (0.42, 0.176), "8-32": (0.80, 0.264)}


def g_rod(k: float, area_m2: float, length_m: float) -> float:
    return k * area_m2 / length_m


def series(*g: float) -> float:
    return 1.0 / sum(1.0 / x for x in g)


def tube_area(od_mm: float, id_mm: float) -> float:
    return math.pi / 4 * (od_mm ** 2 - id_mm ** 2) * 1e-6


def plate_spreading(kt: float, side_x: float, side_y: float, pad: float, n: int = 61) -> float:
    """Effective G = P / (T_mean - T_sink) of a plate (sheet conductance kt, W/K per square)
    generating heat uniformly, held at T_sink on square pads of side `pad` at the four corners."""
    dx, dy = side_x / (n - 1), side_y / (n - 1)
    N = n * n
    A = lil_matrix((N, N))
    b = np.zeros(N)
    q_area = 1.0 / (side_x * side_y)                  # 1 W total
    idx = lambda i, j: i * n + j
    for i in range(n):
        for j in range(n):
            p = idx(i, j)
            x, y = j * dx, i * dy
            in_pad = ((x <= pad or x >= side_x - pad) and (y <= pad or y >= side_y - pad))
            if in_pad:
                A[p, p] = 1.0
                b[p] = 0.0
                continue
            wx = dx if 0 < j < n - 1 else dx / 2
            wy = dy if 0 < i < n - 1 else dy / 2
            b[p] = -q_area * wx * wy
            for di, dj, w, L in ((0, 1, wy, dx), (0, -1, wy, dx), (1, 0, wx, dy), (-1, 0, wx, dy)):
                ii, jj = i + di, j + dj
                if 0 <= ii < n and 0 <= jj < n:
                    g = kt * w / L
                    A[p, p] -= g
                    A[p, idx(ii, jj)] += g
    T = spsolve(A.tocsr(), b)  # noqa
    # area-weighted mean temperature
    wts = np.ones((n, n)); wts[0, :] *= 0.5; wts[-1, :] *= 0.5; wts[:, 0] *= 0.5; wts[:, -1] *= 0.5
    Tm = float(np.sum(T.reshape(n, n) * wts) / np.sum(wts))
    return 1.0 / Tm


def spreading_extrapolated(kt: float, sx: float, sy: float, pad: float) -> dict:
    """Richardson extrapolation of the first-order (corner-pad) grid error from n=121 and n=241."""
    g1 = plate_spreading(kt, sx, sy, pad, 121)
    g2 = plate_spreading(kt, sx, sy, pad, 241)
    return {"n121": g1, "n241": g2, "extrapolated": 2 * g2 - g1}


def main() -> dict:
    out = {}
    T = 293.15
    out["k_293K"] = k_all(T)
    out["k_300K"] = k_all(300.0)
    k = out["k_293K"]

    # ── text quantities (Sections 5.1-5.3) ──────────────────────────────
    out["text"] = {
        "ratio_al_ti": k["Al6061-T6"] / k["Ti-6Al-4V"],
        "ratio_al_g10n": k["Al6061-T6"] / k["G10-normal"],
        "G_through_1mm_al_0p01m2_W_per_K": k["Al6061-T6"] * 0.01 / 0.001,
        "kt_cu_two_1oz_W_per_K": 2 * k["Cu-OFHC-RRR50"] * 35e-6,
        "kt_laminate_W_per_K": k["G10-warp"] * (1.6e-3 - 70e-6),
        "copper_share": 2 * k["Cu-OFHC-RRR50"] * 35e-6 / (2 * k["Cu-OFHC-RRR50"] * 35e-6 + k["G10-warp"] * (1.6e-3 - 70e-6)),
        "kt_al_1mm_W_per_K": k["Al6061-T6"] * 1e-3,
        "G_rad_short_0p01m2_eps0p5_293K_W_per_K": 4 * SIGMA * 0.5 * 0.01 * 293.15 ** 3,
        "n_conductors": len(NET["conductors"]), "n_radiative": len(NET["radiative"]),
    }

    # ── WE5.1 panel joints ───────────────────────────────────────────────
    faces = {"panel_px": (366, 226), "panel_py": (366, 100), "panel_pz": (226, 100)}
    gcfg = {c["a"]: c["g_w_per_k"] for c in NET["conductors"] if c["b"] == "structure"}
    we51 = {}
    for nm, (a, b) in faces.items():
        G = gcfg[nm]
        per = 2 * (a + b)
        row = {"G_cfg_W_per_K": G, "perimeter_mm": per}
        for tag, gj in (("small_stiff", JOINT["4-40"][0]), ("large_thin", JOINT["4-40"][1])):
            nj = G / gj
            row[tag] = {"g_joint_W_per_K": gj, "joints_exact": nj, "joints": math.ceil(nj - 1e-9),
                        "pitch_mm": per / math.ceil(nj - 1e-9)}
        we51[nm] = row
    out["WE5_1"] = we51

    # ── WE5.2 imager island ─────────────────────────────────────────────
    kti, kg10n, kal = k["Ti-6Al-4V"], k["G10-normal"], k["Al6061-T6"]
    A_so = tube_area(5.0, 3.2)                       # 5 mm OD standoff, 3.2 mm bore [ASSUMPTION]
    g_ti_15 = g_rod(kti, A_so, 0.015)
    j = JOINT["4-40"][0]
    g_path_ti = series(j, g_ti_15, j)
    n_ti = 0.04 / g_path_ti
    L_for_4 = kti * A_so * (1 / (0.04 / 4) - 2 / j)  # length giving 0.04 W/K with four standoffs
    g_al_15 = g_rod(kal, A_so, 0.015)
    g_path_al = series(j, g_al_15, j)
    A_w = tube_area(8.0, 3.2)                        # G-10 washer 8 mm OD, 3.2 mm bore
    g_w = g_rod(kg10n, A_w, 0.002)                   # 2 mm thick
    g_path_g10 = series(j, g_w, j)
    out["WE5_2"] = {
        "standoff_area_mm2": A_so * 1e6, "g_ti_standoff_15mm_W_per_K": g_ti_15,
        "g_path_ti_W_per_K": g_path_ti, "n_ti_for_0p04": n_ti,
        "L_mm_four_ti_standoffs_for_0p04": L_for_4 * 1e3,
        "g_four_ti_15mm_W_per_K": 4 * g_path_ti, "g_eight_ti_15mm_W_per_K": 8 * g_path_ti,
        "g_al_standoff_15mm_W_per_K": g_al_15, "g_path_al_W_per_K": g_path_al,
        "g_four_al_15mm_W_per_K": 4 * g_path_al, "ratio_al_to_ti": g_path_al / g_path_ti,
        "g10_washer_area_mm2": A_w * 1e6, "g_g10_washer_2mm_W_per_K": g_w,
        "g_path_g10_W_per_K": g_path_g10, "n_g10_for_0p02": 0.02 / g_path_g10,
    }

    # ── WE5.2b battery standoffs ────────────────────────────────────────
    A_b = tube_area(5.0, 3.2)
    g_bs = g_rod(kal, A_b, 0.010)
    g_bpath = series(j, g_bs, j)
    out["WE5_2b"] = {"g_al_standoff_10mm_W_per_K": g_bs, "g_path_W_per_K": g_bpath,
                     "g_four_paths_W_per_K": 4 * g_bpath, "G_cfg_total_W_per_K": 0.25 + 0.05,
                     "n_for_0p25": 0.25 / g_bpath}

    # ── WE5.2c OBC stack spreading ──────────────────────────────────────
    t_cu = 35e-6                                     # 1 oz copper plane
    kt_board = lambda n_planes: n_planes * k["Cu-OFHC-RRR50"] * t_cu + k["G10-warp"] * (1.6e-3 - n_planes * t_cu)
    sx, sy, pad = 0.0902, 0.0959, 0.006              # PC/104 board, 6 mm corner pads
    spread = {}
    ex = spreading_extrapolated(1.0, sx, sy, pad)       # G is linear in kt: solve once per unit kt
    g181 = plate_spreading(1.0, sx, sy, pad, 181)
    for npl in (2, 4):
        kt = kt_board(npl)
        g = ex["extrapolated"] * kt
        spread[npl] = {"kt_W_per_K": kt, "G_spread_W_per_K": g, "G_over_kt": ex["extrapolated"]}
    # 1-D strip limit: uniform generation in a strip of length 2L cooled at both ends, G = 12 kt W/(2L)
    strip_check = {"G_strip_1D_W_per_K": 12 * kt_board(2) * sy / sx,
                   "note": "upper bound for edge-cooled board; corner pads must give less"}
    g_board = series(spread[2]["G_spread_W_per_K"], 4 * j)
    out["WE5_2c"] = {"spread": spread, "grid_check_G_over_kt": {"n121": ex["n121"], "n181": g181, "n241": ex["n241"], "richardson": ex["extrapolated"],
                                              "richardson_181_241": ex["n241"] + (ex["n241"] - g181) * 3.0},
                     "strip_check": strip_check, "g_board_with_corner_joints_W_per_K": g_board,
                     "boards_for_0p6": 0.6 / g_board,
                     "g_board_4planes_with_joints_W_per_K": series(spread[4]["G_spread_W_per_K"], 4 * j)}

    # ── WE5.4 time constants and OBC self-heating ───────────────────────
    m = Model()
    tau = m.taus(288.15)
    G_obc_rad = 4 * SIGMA * 0.01 * 288.15 ** 3
    rise = lambda G: 3.0 / (G + G_obc_rad)

    # ── WE5.2d readings of the configured 0.6 W/K (finding S2-DR-20; added 2026-12-15) ──
    # Board count from mass: OBC node 0.35 kg (tcs.yaml) over 0.100 kg per populated board
    # (S1 WE 6.1, [ASSUMPTION] there). Measured joints: 0.0125 W/K per spacer and 0.05 W/K for the
    # four spacers plus connector of a board (TU Delft vacuum test, PATADIA-TUD); 0.05 W/K
    # motherboard to panel on MinXSS (MASON-MINXSS). Both read by the research pass of 2026-12-15.
    g_sp2 = spread[2]["G_spread_W_per_K"]
    n_mass = 0.35 / 0.100
    G_MEAS_BOARD, G_MEAS_SPACER = 0.05, 0.0125
    g_board_meas = series(g_sp2, G_MEAS_BOARD)
    par = {
        "handbook_4p7_boards": {"n": 0.6 / g_board, "mass_kg": 0.6 / g_board * 0.100, "G_W_per_K": 0.6},
        "handbook_mass_boards": {"n": n_mass, "G_W_per_K": n_mass * g_board},
        "measured_mass_boards": {"n": n_mass, "g_board_W_per_K": g_board_meas, "G_W_per_K": n_mass * g_board_meas},
    }
    for row in par.values():
        row["rise_K"] = rise(row["G_W_per_K"])
    par["boards_for_0p6_measured"] = 0.6 / g_board_meas

    # Rod stack read in series: n boards on four rods with one spacer per rod between neighbours and
    # between the end boards and the end members. Heat of a board crosses every level between it and
    # an end member. Spacer: aluminium tube of the section used above, length = 15.24 mm pitch less
    # the 1.6 mm board [ASSUMPTION: spacer section]. Each board also radiates its share of the node's
    # configured radiative coupling to the structure.
    g_spacer = g_rod(kal, A_so, 0.01524 - 0.0016)
    lvl = {"handbook": 4 * series(g_spacer, j), "measured": 4 * G_MEAS_SPACER}

    def ladder(n, g_level, both_ends, P=3.0):
        # unknowns: board mean temperatures 0..n-1, corner temperatures n..2n-1 (rise above structure)
        A = np.zeros((2 * n, 2 * n)); b = np.zeros(2 * n)
        for i in range(n):
            bi, ci = i, n + i
            A[bi, bi] += g_sp2 + G_obc_rad / n; A[bi, ci] -= g_sp2; b[bi] = P / n
            A[ci, ci] += g_sp2; A[ci, bi] -= g_sp2
            if i == 0 or (both_ends and i == n - 1):
                A[ci, ci] += g_level                         # to the end member
            if i + 1 < n:
                cj = n + i + 1
                A[ci, ci] += g_level; A[ci, cj] -= g_level
                A[cj, cj] += g_level; A[cj, ci] -= g_level
        T = np.linalg.solve(A, b)
        mean = float(T[:n].mean())
        return {"rise_mean_K": mean, "rise_max_K": float(T[:n].max()),
                "G_cond_equiv_W_per_K": P / mean - G_obc_rad}

    n_stack = 4                                      # nearest whole stack to 3.5 boards
    ser = {"n_boards": n_stack, "g_spacer_W_per_K": g_spacer, "g_level_W_per_K": lvl}
    for tag, gl in lvl.items():
        ser[tag] = {"both_ends": ladder(n_stack, gl, True), "one_end": ladder(n_stack, gl, False)}
    # checks: (1) with rigid levels the ladder must return n boards in parallel on their spreading
    # conductance; (2) a single board with one level to one end member is the series formula
    chk1 = ladder(n_stack, 1e9, True)["G_cond_equiv_W_per_K"] / (n_stack * g_sp2)
    chk2 = ladder(1, lvl["handbook"], False)["G_cond_equiv_W_per_K"] / series(g_sp2, lvl["handbook"])
    out["WE5_2d"] = {"n_boards_from_mass": n_mass, "parallel": par, "series": ser,
                     "check_rigid_levels_ratio": chk1, "check_single_board_ratio": chk2,
                     "configured_rise_K": rise(0.6)}
    # battery sensitivity (S2-R2-05): pack frame on standoffs at a fifth of the configured coupling
    out["battery_low_G"] = {"G_cfg_W_per_K": 0.30, "G_low_W_per_K": 0.06,
                            "note": "MinXSS battery board to cells 0.03 W/K, non-plate joints 0.02 W/K"}
    sums = {nm: {"sum_G_W_per_K": float(m.G[i].sum()),
                 "rad_int_lin_W_per_K": float(4 * SIGMA * 288.15 ** 3 * m.R[i].sum()),
                 "rad_ext_lin_W_per_K": float(4 * SIGMA * 288.15 ** 3 * m.emit[i]),
                 "C_J_per_K": float(m.C[i]), "tau_s": tau[nm]} for i, nm in enumerate(m.names)}
    out["WE5_4"] = {"nodes": sums, "obc_rise_K": rise(0.6), "obc_rise_filler_K": rise(1.2),
                    "G_obc_rad_lin_W_per_K": G_obc_rad,
                    "battery_tau_check_s": 540 / 0.30, "obc_tau_check_s": 315 / (0.6 + G_obc_rad)}

    # ── fillers (SOA 2022 7.2.5 classes; bulk only) ─────────────────────
    pad_area = 0.03 * 0.03
    out["fillers"] = {"thin_pad_k5_t0p25mm": {"h_W_m2K": 5 / 0.25e-3, "G_30x30mm_W_per_K": 5 / 0.25e-3 * pad_area},
                      "thick_pad_k6_t2mm": {"h_W_m2K": 6 / 2e-3, "G_30x30mm_W_per_K": 6 / 2e-3 * pad_area}}

    # ── problem answers ─────────────────────────────────────────────────
    p = {}
    A_p1 = tube_area(5.0, 2.5)
    p["P5_1_ti_standoff_M3_10mm_W_per_K"] = g_rod(kti, A_p1, 0.010)
    p["P5_1_with_two_joints_W_per_K"] = series(j, p["P5_1_ti_standoff_M3_10mm_W_per_K"], j)
    p["P5_2_kt_2oz_two_planes_W_per_K"] = 2 * k["Cu-OFHC-RRR50"] * 70e-6 + k["G10-warp"] * (1.6e-3 - 140e-6)
    p["P5_2_G_spread_W_per_K"] = ex["extrapolated"] * p["P5_2_kt_2oz_two_planes_W_per_K"]
    p["P5_3_paths_for_0p25"] = 0.25 / g_bpath
    p["P5_3_paths_rounded"] = math.ceil(0.25 / g_bpath)
    p["P5_3_G_with_rounded_W_per_K"] = math.ceil(0.25 / g_bpath) * g_bpath
    p["P5_5_obc_rise_K"] = rise(0.6)
    p["P5_5_obc_rise_filler_K"] = rise(1.2)
    tau_thr = 50 / 0.0417
    p["P5_6_thruster_tau_s"] = tau_thr
    p["P5_6_authority_K"] = 12 / 0.0417
    Tss = 10 + 12 / 0.0417
    p["P5_6_time_to_190C_from_10C_s"] = tau_thr * math.log((Tss - 10) / (Tss - 190))
    # three-path mount: (a) Ti standoff path, (b) G-10 washer path, (c) Al bracket 30x2 mm, 40 mm long, with two joints
    g_c = series(j, g_rod(kal, 0.030 * 0.002, 0.040), j)
    p["P5_7_paths_W_per_K"] = {"a_ti": g_path_ti, "b_g10": g_path_g10, "c_al_bracket": g_c}
    p["P5_7_total_W_per_K"] = g_path_ti + g_path_g10 + g_c
    out["problems"] = p
    (HERE / "ch05_conductance.json").write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")
    return out


if __name__ == "__main__":
    o = main()
    print("k 293 K:", {a: round(b, 3) for a, b in o["k_293K"].items()})
    print("k 300 K:", {a: round(b, 3) for a, b in o["k_300K"].items()})
    print(json.dumps({k: v for k, v in o.items() if k not in ("k_293K", "k_300K", "WE5_4")}, indent=1, default=float))
    print("obc rise", o["WE5_4"]["obc_rise_K"], o["WE5_4"]["obc_rise_filler_K"], "Grad", o["WE5_4"]["G_obc_rad_lin_W_per_K"])
