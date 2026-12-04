#!/usr/bin/env python3
"""P2 Chapter 3 -- field-of-view and proximity checks for the E2 monopoles
(WE3.3, design-review finding on the zenith monopole, Fig 3.4).

Reproduces NUMBERS S1 (00_baseline_check.py) by a separate implementation
(closed-form minimum angle of a segment seen from a point, checked against
dense sampling), then adds:
 * the star-tracker baffle exclusion (geometry.yaml star_tracker_earth_exclusion_deg
   25 deg, sun exclusion 15 deg) as a stray-light criterion;
 * layout options for the zenith monopole (root position, tilt);
 * a nadir-deployed option against the imager FOV;
 * distances from the monopole roots to the UHF dipole and S-band patches.

Run:  python3 analysis/ch03_fov_clearance.py [--json]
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
geom = yaml.safe_load(open(CFG / "geometry.yaml", encoding="utf-8"))
C = 299_792_458.0
L = C / 161.975e6 / 4
EXCL_EARTH = float(geom["star_tracker_earth_exclusion_deg"])
EXCL_SUN = float(geom["star_tracker_sun_exclusion_deg"])

SENSORS = {s["id"]: (np.array(s["position_m"], float), np.array(s["boresight"], float) / np.linalg.norm(s["boresight"]),
                     s["fov_deg"] / 2) for s in geom["star_trackers"]}
SENSORS["imager"] = (np.array(geom["payload"]["position_m"], float), np.array(geom["payload"]["boresight"], float),
                     geom["payload"]["fov_deg"] / 2)


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def min_angle_sampled(root, u, pos, bs, n=4001):
    s = np.linspace(0, L, n)[:, None]
    v = root + s * u - pos
    c = (v @ bs) / np.linalg.norm(v, axis=1)
    return float(np.degrees(np.arccos(np.clip(c, -1, 1))).min())


def min_angle_golden(root, u, pos, bs):
    """Second route: angle is unimodal along a straight segment; golden-section search."""
    f = lambda s: math.degrees(math.acos(np.clip(((root + s * u - pos) @ bs) / np.linalg.norm(root + s * u - pos), -1, 1)))
    a, b = 0.0, L
    g = (math.sqrt(5) - 1) / 2
    for _ in range(200):
        c1, c2 = b - g * (b - a), a + g * (b - a)
        if f(c1) < f(c2):
            b = c2
        else:
            a = c1
    return min(f(0.0), f(L), f((a + b) / 2))


E2 = {"mono_x": (np.array([0.05, 0.0, -0.15]), unit([1, 0, 0])),
      "mono_z": (np.array([-0.04, 0.09, 0.183]), unit([0, 0, 1]))}
R = {"monopole_length_m": L, "excl_earth_deg": EXCL_EARTH, "excl_sun_deg": EXCL_SUN}
for mid, (root, u) in E2.items():
    for sid, (pos, bs, half) in SENSORS.items():
        a1 = min_angle_sampled(root, u, pos, bs)
        a2 = min_angle_golden(root, u, pos, bs)
        R[f"{mid}_vs_{sid}"] = {"min_deg": a1, "check_golden_deg": a2, "half_fov_deg": half,
                                "margin_to_fov_deg": a1 - half,
                                "inside_baffle_exclusion": bool(sid != "imager" and a1 < EXCL_EARTH)}
# length of the vertical E2 zenith monopole that lies inside st1's 25 deg cone
root, u = E2["mono_z"]
ss = np.linspace(0, L, 20001)
v = root + ss[:, None] * u - SENSORS["st1"][0]
ang = np.degrees(np.arccos(np.clip((v @ SENSORS["st1"][1]) / np.linalg.norm(v, axis=1), -1, 1)))
inside = ss[ang < EXCL_EARTH]
R["monoz_inside_st1_cone_from_m"] = float(inside.min()) if inside.size else None
R["monoz_inside_st1_cone_length_m"] = float(L - inside.min()) if inside.size else 0.0
# hand check of the tip angle against st1
pos = SENSORS["st1"][0]
lat = math.hypot(-0.04 - pos[0], 0.09 - pos[1])
R["hand_check_tip_st1_deg"] = math.degrees(math.atan2(lat, L + 0.183 - pos[2]))
R["hand_lateral_st1_m"] = lat

# ---- options for the zenith monopole: positions on the +Z face and tilts
X, Y, Z = geom["bus"]["size_m"]
corners = {"E2_baseline": (-0.04, 0.09), "far_corner_-x+y": (-0.045, 0.108),
           "far_corner_-x-y": (-0.045, -0.108), "centre_-x_edge": (-0.045, 0.0)}
opts = {}
for name, (x, y) in corners.items():
    root = np.array([x, y, Z / 2])
    for tilt in (0.0, 20.0, 30.0, 45.0):
        # tilt away from the trackers, toward -X (trackers sit at x = +0.025)
        u = unit([-math.sin(math.radians(tilt)), 0, math.cos(math.radians(tilt))])
        a_st1 = min_angle_sampled(root, u, *SENSORS["st1"][:2])
        a_st2 = min_angle_sampled(root, u, *SENSORS["st2"][:2])
        opts[f"{name}_tilt{int(tilt)}"] = {"st1_deg": a_st1, "st2_deg": a_st2,
                                           "clears_25": bool(min(a_st1, a_st2) >= EXCL_EARTH)}
R["zenith_options"] = opts
# required lateral offset for a vertical monopole to clear 25 deg from st1 at its tip
R["lateral_needed_for_25deg_m"] = (L) * math.tan(math.radians(EXCL_EARTH))
R["max_lateral_on_pz_face_from_st1_m"] = math.hypot(-X / 2 - SENSORS["st1"][0][0], Y / 2 - SENSORS["st1"][0][1])
# minimum tilt (toward -X) at E2 root that clears 25 deg for both trackers
root = E2["mono_z"][0]
tilt_ok = None
for t10 in range(0, 901):
    t = t10 / 10
    u = unit([-math.sin(math.radians(t)), 0, math.cos(math.radians(t))])
    if min(min_angle_sampled(root, u, *SENSORS["st1"][:2], n=801),
           min_angle_sampled(root, u, *SENSORS["st2"][:2], n=801)) >= EXCL_EARTH:
        tilt_ok = t
        break
R["min_tilt_minus_x_to_clear_25deg"] = tilt_ok

# minimum tilt toward +Y that clears 25 deg for both trackers, and the 12 deg case
tilt_y = None
for t10 in range(0, 901):
    t = t10 / 10
    u = unit([0, math.sin(math.radians(t)), math.cos(math.radians(t))])
    if min(min_angle_sampled(root, u, *SENSORS["st1"][:2], n=801),
           min_angle_sampled(root, u, *SENSORS["st2"][:2], n=801)) >= EXCL_EARTH:
        tilt_y = t
        break
R["min_tilt_plus_y_to_clear_25deg"] = tilt_y
u12 = unit([0, math.sin(math.radians(12)), math.cos(math.radians(12))])
R["plusY_tilt12"] = {"st1_deg": min_angle_sampled(root, u12, *SENSORS["st1"][:2]),
                     "st2_deg": min_angle_sampled(root, u12, *SENSORS["st2"][:2])}
# clearance from the +Y solar wing swept volume: wing spans y in [Y/2, Y/2 + 2 x 0.209] and rotates
# about body Y through the origin; its panels reach 0.342/2 = 0.171 m from the axis (geometry.yaml)
wing_r = geom["wings"][0]["panel_size_m"][1] / 2
ss = np.linspace(0, L, 4001)[:, None]
pts = root + ss * u12
in_span = (pts[:, 1] >= Y / 2) & (pts[:, 1] <= Y / 2 + 2 * geom["wings"][0]["panel_size_m"][0])
r_axis = np.hypot(pts[:, 0], pts[:, 2])
R["plusY_tilt12"]["min_radius_from_Y_axis_in_wing_span_m"] = float(r_axis[in_span].min()) if in_span.any() else None
R["plusY_tilt12"]["wing_sweep_radius_m"] = wing_r
R["plusY_tilt12"]["wing_clearance_m"] = (float(r_axis[in_span].min()) - wing_r) if in_span.any() else None
R["plusY_tilt12"]["tip_m"] = [float(v) for v in pts[-1]]

# ---- nadir option (monopole along -Z from the -Z face corner)
root_n = np.array([-0.04, 0.09, -Z / 2])
R["nadir_option_vs_imager_deg"] = min_angle_sampled(root_n, unit([0, 0, -1]), *SENSORS["imager"][:2])
R["imager_half_fov_deg"] = SENSORS["imager"][2]

# ---- proximity to other antennas
ants = {a["id"]: np.array(a["position_m"], float) for a in geom["antennas"]}
uhf_root = ants["uhf_dipole"]; uhf_u = unit(geom["antennas"][2]["boresight"])
uhf_len = geom["antennas"][2]["length_m"]


def seg_min_dist(p0, u0, l0, p1, u1, l1, n=801):
    s = np.linspace(0, l0, n)[:, None]; t = np.linspace(0, l1, n)[:, None]
    A = p0 + s * u0; B = p1 + t * u1
    d = np.linalg.norm(A[:, None, :] - B[None, :, :], axis=2)
    return float(d.min())


R["dist_monoz_root_to_sband_zenith_m"] = float(np.linalg.norm(E2["mono_z"][0] - ants["sband_patch_zenith"]))
R["dist_monoz_root_to_sband_zenith_lambda"] = R["dist_monoz_root_to_sband_zenith_m"] / (C / 2200e6)
R["dist_monox_root_to_sband_nadir_m"] = float(np.linalg.norm(E2["mono_x"][0] - ants["sband_patch_nadir"]))
R["min_dist_uhf_dipole_to_monoz_m"] = seg_min_dist(uhf_root, uhf_u, uhf_len, *E2["mono_z"], L)
R["min_dist_uhf_dipole_to_monox_m"] = seg_min_dist(uhf_root, uhf_u, uhf_len, *E2["mono_x"], L)
R["min_dist_uhf_dipole_to_monoz_lambda_uhf"] = R["min_dist_uhf_dipole_to_monoz_m"] / (C / 437.5e6)
R["min_dist_uhf_dipole_to_monox_lambda_uhf"] = R["min_dist_uhf_dipole_to_monox_m"] / (C / 437.5e6)
R["angle_uhf_vs_monoz_deg"] = math.degrees(math.acos(abs(uhf_u @ E2["mono_z"][1])))
R["angle_uhf_vs_monox_deg"] = math.degrees(math.acos(abs(uhf_u @ E2["mono_x"][1])))
# Reactive near-field boundary 0.62 sqrt(D^3/lambda) and lambda/(2 pi) for the UHF dipole
R["uhf_lambda_over_2pi_m"] = C / 437.5e6 / (2 * math.pi)

if __name__ == "__main__":
    if "--json" in sys.argv:
        print(json.dumps(R, indent=2))
    else:
        for k, v in R.items():
            if isinstance(v, dict):
                print(f"== {k}")
                for kk, vv in v.items():
                    print(f"   {kk:30s} {vv}")
            else:
                print(f"{k:44s} {v}")
