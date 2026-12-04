#!/usr/bin/env python3
"""S4 Chapter 1: requirement flow-down and architecture trade.

WE1.1  imager-driven AOCS requirements: IFOV, GSD, swath, line smear, scene
       drift at the capture rate gate, geolocation from the knowledge budget,
       swath-edge loss for the proposed APE, and the band-registration check
       that exposes the RPE-window finding (S4-DR, provisional)
WE1.2  weighted architecture trade (weights fixed before scoring) with a
       +/-20 % weight sensitivity sweep
Problems: P1.1, P1.2, P1.6 answers.

Run:  python3 analysis/ch01_requirement_flowdown.py
"""
from __future__ import annotations

import itertools
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ch02_frames_quaternions import ARCSEC, DEG, MU, RE, load  # noqa: E402

PAY = load("subsystems/payload.yaml")
ORB = load("orbit.yaml")
GEOM = load("geometry.yaml")
AOCS = load("subsystems/aocs.yaml")

PITCH = PAY["pixel_pitch_um"] * 1e-6
FOCAL = PAY["focal_length_mm"] * 1e-3
NPIX = PAY["pixels_across_track"]
LINE_HZ = PAY["line_rate_hz"]
H = ORB["altitude_km"] * 1e3
RATE_GATE = 0.005 * DEG        # planning/activity_types.yaml capture gate
ERR_GATE = 0.05 * DEG          # planning/activity_types.yaml capture gate
AKE = 0.05 * DEG               # manual 02_aocs.md section 7, 3 sigma
APE = 0.10 * DEG               # EOSAT1_EXTENSIONS E2 (proposed)
SCENE_LINES = 2048             # payload.yaml frame: 2048 lines


def imager(h=H):
    ifov = PITCH / FOCAL
    half = math.atan(NPIX * PITCH / 2 / FOCAL)
    gsd = h * ifov
    swath = 2 * h * math.tan(half)
    return ifov, half, gsd, swath


def ground_speed(h):
    r = RE + h
    return math.sqrt(MU / r) * RE / r      # sub-satellite point speed, no Earth rotation


def main():
    print("=" * 72 + "\nWE1.1 requirement flow-down from the imager\n" + "=" * 72)
    ifov, half, gsd, swath = imager()
    print(f"IFOV = {ifov*1e6:.2f} urad = {ifov/ARCSEC:.2f} arcsec; GSD at {H/1e3:.0f} km = {gsd:.1f} m")
    print(f"full cross-track FOV = {2*math.degrees(half):.3f} deg (geometry.yaml {GEOM['payload']['fov_deg']}); swath = {swath/1e3:.1f} km")
    vg = ground_speed(H)
    print(f"ground speed {vg:.0f} m/s; line rate for square pixels {vg/gsd:.1f} Hz (configured {LINE_HZ})")
    t_line = 1 / LINE_HZ
    t_scene = SCENE_LINES / LINE_HZ
    print(f"line time {t_line*1e3:.3f} ms; scene of {SCENE_LINES} lines lasts {t_scene:.2f} s and covers {SCENE_LINES*gsd/1e3:.1f} km along track "
          f"({SCENE_LINES*vg/LINE_HZ/1e3:.1f} km at the ground speed)")
    sm_line = RATE_GATE * t_line
    print(f"smear over one line at the 0.005 deg/s gate: {sm_line/ARCSEC:.3f} arcsec = {sm_line/ifov:.4f} pixel")
    drift = RATE_GATE * t_scene
    print(f"drift over the 8.4 s scene at the gate: {drift/ARCSEC:.1f} arcsec = {drift/ifov:.1f} pixels")
    rpe = ifov / 2
    print(f"proposed RPE (E2) = half an IFOV = {rpe/ARCSEC:.2f} arcsec")
    print(f"  constant rate that keeps the whole-scene drift inside the RPE: {rpe/t_scene/DEG:.2e} deg/s "
          f"({RATE_GATE/(rpe/t_scene):.0f}x tighter than the capture gate)")
    dt_band = rpe / RATE_GATE
    print(f"  longest band-to-band interval for which the gate holds the RPE: {dt_band:.3f} s = {dt_band*LINE_HZ:.0f} lines")
    # geolocation
    geo_n = H * math.tan(AKE)
    geo_e = H * (math.tan(half + AKE) - math.tan(half))
    print(f"geolocation from AKE 0.05 deg (3 sigma): nadir {geo_n:.0f} m = {geo_n/gsd:.1f} GSD; swath edge {geo_e:.0f} m")
    # APE at swath edge
    d_n = H * math.tan(APE)
    d_e = H * (math.tan(half + APE) - math.tan(half))
    print(f"APE 0.10 deg: nadir shift {d_n:.0f} m, swath-edge shift {d_e:.0f} m = {100*d_e/swath:.2f} % of the swath")
    print(f"total-error gate 0.05 deg: edge shift {H*(math.tan(half+ERR_GATE)-math.tan(half)):.0f} m")
    # configured closed-loop sigmas against APE
    for m in ("NOMINAL", "FINE_POINT", "COARSE_SUN"):
        s = AOCS["control"]["modes"][m]["pointing_sigma_deg"]
        print(f"  {m:10s} sigma {s} deg -> 3 sigma {3*s:.3f} deg ({3*s/0.10:.2f} of APE 0.10 deg)")

    print("\n" + "=" * 72 + "\nWE1.2 architecture trade\n" + "=" * 72)
    crit = ["APE 0.10 deg", "AKE 0.05 deg", "Mass", "Power", "Cost", "Maturity", "Operability"]
    w = np.array([25, 20, 10, 10, 15, 10, 10], float)
    cand = {
        "A magnetic only":            [1, 1, 5, 5, 5, 4, 3],
        "B wheels + coarse sensors":  [2, 1, 3, 3, 4, 4, 3],
        "C wheels + star trackers":   [5, 5, 2, 2, 3, 4, 4],
        "D C + payload fine stage":   [5, 5, 1, 1, 1, 2, 3],
    }
    passes = {"A magnetic only": False, "B wheels + coarse sensors": False,
              "C wheels + star trackers": True, "D C + payload fine stage": True}
    print("weights (sum 100):", dict(zip(crit, w.astype(int))))
    scores = {k: float(np.dot(w, v)) / 100 for k, v in cand.items()}
    for k, s in scores.items():
        print(f"  {k:28s} weighted {s:.2f} / 5   {'meets APE and AKE' if passes[k] else 'FAILS the APE/AKE gate'}")
    # sensitivity: vary each weight by +/-20 % (renormalised) and all 2^7 sign patterns
    winners = {}
    for signs in itertools.product((-1, 0, 1), repeat=len(w)):
        ww = w * (1 + 0.2 * np.array(signs))
        ww = ww / ww.sum() * 100
        sc = {k: float(np.dot(ww, v)) / 100 for k, v in cand.items() if passes[k]}
        best = max(sc, key=sc.get)
        winners[best] = winners.get(best, 0) + 1
        sc_all = {k: float(np.dot(ww, v)) / 100 for k, v in cand.items()}
    print(f"sensitivity, 3^7 = {3**7} weight sets at -20/0/+20 %: winners among compliant options {winners}")
    # margin of C over D at nominal weights
    print(f"C - D margin at nominal weights {scores['C wheels + star trackers'] - scores['D C + payload fine stage']:.2f}")
    # without the gate, which scores highest?
    best_all = max(scores, key=scores.get)
    print(f"highest weighted score with no requirement gate: {best_all} ({scores[best_all]:.2f})")
    # weight on mass+power+cost needed for A to beat C on score alone
    for k in np.arange(0, 3.01, 0.05):
        ww = w.copy(); ww[2:5] *= k
        if np.dot(ww, cand["A magnetic only"]) > np.dot(ww, cand["C wheels + star trackers"]):
            print(f"A outscores C (ignoring the gate) once mass+power+cost weights are scaled by {k:.2f} "
                  f"(their share {ww[2:5].sum()/ww.sum()*100:.0f} %)")
            break

    print("\n" + "=" * 72 + "\nPROBLEMS\n" + "=" * 72)
    # P1.1: 3 m GSD imager at 500 km, 10 km swath; rules as WE1.1
    h1, gsd1, sw1 = 500e3, 3.0, 10e3
    ifov1 = gsd1 / h1
    half1 = math.atan(sw1 / 2 / h1)
    ape1 = 0.0035 * sw1 * math.cos(half1) ** 2 / h1      # same 0.35 % edge-loss share as EOSAT-1
    ake1 = math.atan(30.0 / h1)                           # 30 m geolocation (3 sigma)
    print(f"P1.1 IFOV {ifov1*1e6:.1f} urad = {ifov1/ARCSEC:.2f} arcsec; APE (0.35 % edge loss) {ape1/DEG*3600:.1f} arcsec = {ape1/DEG:.4f} deg; "
          f"AKE (30 m) {ake1/ARCSEC:.1f} arcsec; RPE half pixel {ifov1/2/ARCSEC:.2f} arcsec")
    # P1.2: EOSAT-1 at 450 km
    ifov2, half2, gsd2, sw2 = imager(450e3)
    vg2 = ground_speed(450e3)
    print(f"P1.2 at 450 km: GSD {gsd2:.1f} m, swath {sw2/1e3:.1f} km, geolocation (0.05 deg) {450e3*math.tan(AKE):.0f} m, "
          f"APE edge shift {450e3*(math.tan(half2+APE)-math.tan(half2)):.0f} m = {100*450e3*(math.tan(half2+APE)-math.tan(half2))/sw2:.2f} % of swath, "
          f"square-pixel line rate {vg2/gsd2:.0f} Hz, scene {2048*gsd2/1e3:.1f} km")
    # P1.3: laser terminal, Gaussian beam, 1 dB pointing loss
    th_d = 50e-6
    th1 = th_d * math.sqrt(math.log(10 ** 0.1) / 2)
    print(f"P1.3 1 dB pointing loss with 50 urad (1/e^2 half-angle) beam: error <= {th1*1e6:.1f} urad = {th1/ARCSEC:.2f} arcsec")
    # P1.4: two-axis boresight error from per-axis sigma (Rayleigh), 99.73 %
    k = math.sqrt(-2 * math.log(1 - 0.9973))
    for m in ("NOMINAL", "FINE_POINT"):
        s_ = AOCS["control"]["modes"][m]["pointing_sigma_deg"]
        print(f"P1.4 {m}: per-axis sigma {s_} deg -> 99.73 % two-axis radius {k:.3f} sigma = {k*s_:.4f} deg ({k*s_/0.10*100:.0f} % of APE)")
    # P1.5: magnetic-only against E2
    print(f"P1.5 magnetic-only 3 sigma {3*AOCS['control']['modes']['COARSE_SUN']['pointing_sigma_deg']} deg = "
          f"{3*AOCS['control']['modes']['COARSE_SUN']['pointing_sigma_deg']/0.10:.0f}x APE")
    # P1.6: AOCS energy for one day
    P = {m: AOCS["control"]["modes"][m]["power_w"] for m in AOCS["control"]["modes"]}
    period = 86400 / float(ORB["tle_line2"].split()[7])
    f_ecl = 0.352                                     # ch04 cylindrical eclipse fraction at the epoch
    t_fine, t_desat = 4 * 600.0, 2400.0
    t_ecl = f_ecl * 86400
    t_nom = 86400 - t_ecl - t_fine - t_desat
    E = (P["NOMINAL"] * t_nom + P["ECLIPSE"] * t_ecl + P["FINE_POINT"] * t_fine + P["DESAT"] * t_desat) / 3600
    print(f"P1.6 day: NOMINAL {t_nom/3600:.2f} h at {P['NOMINAL']} W, ECLIPSE {t_ecl/3600:.2f} h at {P['ECLIPSE']} W, "
          f"FINE {t_fine/3600:.2f} h at {P['FINE_POINT']} W, DESAT {t_desat/3600:.2f} h at {P['DESAT']} W -> {E:.1f} Wh/day, "
          f"orbit average {E/24:.2f} W")
    print(f"     share of the 28.8 W nominal spacecraft load (TOOL_MAP / power_budget): {E/24/28.8*100:.0f} %")


if __name__ == "__main__":
    main()
