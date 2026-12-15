#!/usr/bin/env python3
"""S1 Ch. 12 section 12.5 -- mounting a board stack and a unit tray.

Writes analysis/out/ch12_stack_mount.json.

  12S-A  PC/104 mounting-hole pattern: spacing of the two hole pairs, largest shift of the LibreCube
         metric rounding, free height between boards at the three pitches in use.
         Hole coordinates: two open KiCad boards (SatNOGS COMMS v0.3, AcubeSAT OBC) and the LibreCube board
         specification [SOURCES: PC104-SPEC, LIBRECUBE-BOARD].
  12S-B  WE 12.5 load path of the OBC stack: quasi-static limit loads on the 0.35 kg node (tcs.yaml) at
         10 g and 17 g (E-02), load per rod, and the nut torque at which the clamped stack does not slip
         (method of Chapter 7: P = T/(K d), preload scatter 35 % and relaxation 5 %, NASA-STD-5020B).
  12S-C  Unit tray: 6061-T6 plate of PC/104 outline pinned at the four PC/104 holes with a unit lumped
         at its centre; first mode against thickness (Rayleigh-Ritz solver of ch06_plates.py).
Assumptions are marked ASSUMPTION and repeated in NUMBERS_ch12.md.
"""
from __future__ import annotations

import json
import math

import ch05_common as C
import ch06_plates as P6          # runs the Chapter 6 cases on import; reads only

R: dict = {}

# ------------------------------------------------------------------ 12S-A pattern
holes_mm = [(5.08, 5.08), (85.09, 5.08), (8.89, 90.805), (82.55, 90.805)]
libre_mm = [(5.0, 5.0), (85.0, 5.0), (9.0, 91.0), (82.5, 91.0)]
far_pair = holes_mm[1][0] - holes_mm[0][0]
conn_pair = holes_mm[3][0] - holes_mm[2][0]
shift = [math.hypot(a[0] - b[0], a[1] - b[1]) for a, b in zip(holes_mm, libre_mm)]
board_t = 1.6
pitches = {"pumpkin_isis_15": 15.0, "pc104_15.24": 15.24, "librecube_16": 16.0}
R["pattern"] = dict(holes_mm=holes_mm, far_pair_mm=far_pair, connector_pair_mm=conn_pair,
                    librecube_max_shift_mm=max(shift),
                    free_height_mm={k: v - board_t for k, v in pitches.items()})

# ------------------------------------------------------------------ 12S-B stack load path
m_stack = C.node_mass("obc")                 # 0.35 kg (tcs.yaml)
n_ax, n_lat = 10.0, 17.0                     # E-02
F_ax, F_lat = m_stack * n_ax * C.G0, m_stack * n_lat * C.G0
n_rods = 4
mu = 0.10                                    # coated faces, as WE 7.3 [ASSUMPTION]
K_nut, d_rod = 0.20, 3.0e-3                  # nut factor as WE 7.1 [ASSUMPTION]; M3 rod
scatter, relax = 0.35, 0.05                  # NASA-STD-5020B Table 3 non-lubricated; relaxation as WE 7.1
F_lat_ult = F_lat * C.J_U                    # Phase B ultimate multiplier 1.875
clamp_total = F_lat_ult / mu                 # one slip plane carries the whole stack (conservative)
P_rod_min = clamp_total / n_rods
P_rod_nom = P_rod_min / ((1 - scatter) * (1 - relax))
T_min = P_rod_nom * K_nut * d_rod
T_vendor = 1.22                              # M3 without insert, vendor manual [GOMSPACE-6U-MK2]
R["WE12.5"] = dict(m_stack=m_stack, F_ax=F_ax, F_lat=F_lat, F_lat_per_rod=F_lat / n_rods,
                   F_lat_ult=F_lat_ult, clamp_total=clamp_total, P_rod_min=P_rod_min,
                   P_rod_nom=P_rod_nom, T_min=T_min, T_vendor=T_vendor, torque_ratio=T_vendor / T_min)

# ------------------------------------------------------------------ 12S-C unit tray
m6 = C.MAT["Al6061-T6"]
a, b = P6.pcb_a, P6.pcb_b
m_unit = 0.150                               # unit on the tray [ASSUMPTION: illustrative]
tray = {}
for t_mm in (1.5, 2.0, 3.0):
    h = t_mm * 1e-3
    D = P6.plate_D(m6["E"], h, m6["nu"])
    rh = m6["rho"] * h
    rp = P6.RitzPlate(a, b, D, m6["nu"], rh, N=14)
    f_bare = float(rp.solve(points=list(P6.pcb_holes))[0])
    f_unit = float(rp.solve(points=list(P6.pcb_holes), masses=[(m_unit, a / 2, b / 2)])[0])
    tray[f"{t_mm:g}"] = dict(t_mm=t_mm, m_plate=rh * a * b, f_bare=f_bare, f_with_unit=f_unit)
R["tray"] = dict(m_unit=m_unit, allocation_hz=200.0, cases=tray)

if __name__ == "__main__":
    with open(C.OUT / "ch12_stack_mount.json", "w", encoding="utf-8") as fh:
        json.dump(R, fh, indent=1, default=float)
    print(json.dumps(R, indent=1, default=float))
