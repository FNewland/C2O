#!/usr/bin/env python3
"""S8 Chapter 6: uplink Doppler, the receiver acquisition window and carrier tracking.

Geometry: spherical non-rotating Earth (R = 6371 km), circular orbit at 513 km
(orbit.yaml), station passes with maximum elevation 90, 30 and 10 deg; 5 deg mask.
Earth rotation is ignored (it changes the range rate by at most the station's
0.2 km/s surface speed projected on the line of sight, and less at the polar
stations); NUMBERS.md N5 uses the same model.

Computes:
  * Doppler f_d(t) = -f ro_dot / c and its rate at 2025.0 MHz for each pass;
  * maximum Doppler at the mask (route 1 time series, route 2 closed form
    v R cos e /(R + h), NUMBERS.md N5);
  * maximum Doppler rate (route 1 numerical derivative; route 2 closed form at
    closest approach of an overhead pass, (f/c) v^2 R / ((R + h) h));
  * TCXO offset of +-2 ppm at 2025 MHz (E5) and with ageing [ASSUMPTION 1 ppm/yr
    over the 3-year design life]; the +-60 kHz window margin;
  * residual Doppler if the ground pre-compensates from a prediction with a 1 s
    timing error [ASSUMPTION, an old TLE];
  * second-order (type 2) carrier loop: natural frequency from B_L, steady-state
    phase error for the worst Doppler rate, loop SNR at the 5 deg C/N0;
  * frequency-sweep acquisition time and FFT acquisition time.
Run: python3 analysis/ch06_acquisition.py  (writes ch06_acquisition.json)
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve()
REPO = HERE.parents[3]
CFG = REPO / "sim" / "configs" / "eosat1"
OUT = HERE.with_suffix(".json")
C = 299_792_458.0
MU = 3.986004418e14
TCXO_PPM, AGEING_PPM_PER_YR, LIFE_YR = 2.0, 1.0, 3.0
WINDOW_HZ = 60e3
CN0_UPLINK = 85.7       # dB-Hz at 5 deg with the cascade T_sys (ch06_receiver_spec)
ZETA = 1 / math.sqrt(2)


def pass_profile(emax_deg, a, re, f, mask=5.0, dt=0.1):
    """Return t, elevation, range, range-rate, Doppler, Doppler rate for one pass."""
    n = math.sqrt(MU / a ** 3)
    # central angle gamma0 between station and orbit plane for max elevation emax
    e = math.radians(emax_deg)
    rho = math.sqrt(a ** 2 - (re * math.cos(e)) ** 2) - re * math.sin(e)
    g0 = math.asin(rho * math.cos(e) / a)
    s = re * np.array([math.cos(g0), 0.0, math.sin(g0)])
    up = s / re
    t = np.arange(-600, 600 + dt, dt)
    p = a * np.stack([np.cos(n * t), np.sin(n * t), np.zeros_like(t)], axis=1)
    v = a * n * np.stack([-np.sin(n * t), np.cos(n * t), np.zeros_like(t)], axis=1)
    d = p - s
    rng = np.linalg.norm(d, axis=1)
    el = np.degrees(np.arcsin((d @ up) / rng))
    rr = np.sum(d * v, axis=1) / rng
    fd = -f * rr / C
    fdr = np.gradient(fd, dt)
    vis = el >= mask
    return t[vis], el[vis], rng[vis], rr[vis], fd[vis], fdr[vis]


def main():
    ttc = yaml.safe_load(open(CFG / "subsystems" / "ttc.yaml", encoding="utf-8"))
    orb = yaml.safe_load(open(CFG / "orbit.yaml", encoding="utf-8"))
    h, re = orb["altitude_km"] * 1e3, orb["earth_radius_km"] * 1e3
    a = re + h
    f_ul = ttc["ul_freq_mhz"] * 1e6
    f_dl = ttc["dl_freq_mhz"] * 1e6
    v = math.sqrt(MU / a)
    res = {"v_orb": v, "passes": []}
    for emax in (90.0, 30.0, 10.0):
        t, el, rng, rr, fd, fdr = pass_profile(emax, a, re, f_ul)
        res["passes"].append({
            "emax": emax, "duration_s": float(t[-1] - t[0]),
            "fd_max_hz": float(np.max(np.abs(fd))), "fdr_max_hz_s": float(np.max(np.abs(fdr))),
            "t": t[::50].tolist(), "fd": fd[::50].tolist(), "fdr": fdr[::50].tolist()})
    # closed forms
    e5 = math.radians(5.0)
    res["fd_max_closed_hz"] = f_ul / C * v * re * math.cos(e5) / a
    # overhead pass, closest approach: range acceleration = v_rel^2 / h with v_rel = v (non-rotating)
    # overhead pass, closest approach: r^2 = a^2 + R^2 - 2 a R cos(n t)  =>  r_ddot = a R n^2 / h = v^2 R /(a h)
    res["fdr_max_closed_hz_s"] = f_ul / C * v ** 2 * re / (a * h)
    res["fd_max_dl_hz"] = f_dl / C * v * re * math.cos(e5) / a

    tcxo = TCXO_PPM * 1e-6 * f_ul
    tcxo_aged = (TCXO_PPM + AGEING_PPM_PER_YR * LIFE_YR) * 1e-6 * f_ul
    fdmax = res["passes"][0]["fd_max_hz"]
    res.update(tcxo_hz=tcxo, tcxo_aged_hz=tcxo_aged,
               required_window_hz=fdmax + tcxo, required_window_aged_hz=fdmax + tcxo_aged,
               window_guard_hz=WINDOW_HZ - (fdmax + tcxo),
               window_guard_aged_hz=WINDOW_HZ - (fdmax + tcxo_aged),
               tcxo_dl_hz=TCXO_PPM * 1e-6 * f_dl)
    fdr_max = res["passes"][0]["fdr_max_hz_s"]
    res["precomp_residual_1s_hz"] = fdr_max * 1.0

    loops = []
    for bl in (30.0, 100.0, 300.0):
        wn = 2 * bl / (ZETA + 1 / (4 * ZETA))          # rad/s
        theta_ss = 2 * math.pi * fdr_max / wn ** 2      # rad
        rho_db = CN0_UPLINK - 10 * math.log10(bl)
        sweep_rate = 0.5 * wn ** 2 / (2 * math.pi)      # Hz/s, half the theoretical maximum
        loops.append({"B_L": bl, "omega_n": wn, "phase_err_deg": math.degrees(theta_ss),
                      "loop_snr_db": rho_db, "sweep_rate_hz_s": sweep_rate,
                      "sweep_time_s": 2 * WINDOW_HZ / sweep_rate})
    res["loops"] = loops
    # FFT acquisition: 10 ms coherent block, bins of 100 Hz over +-60 kHz
    t_coh = 0.010
    res["fft_bin_hz"] = 1 / t_coh
    res["fft_bins"] = int(2 * WINDOW_HZ * t_coh)
    res["fft_snr_db"] = CN0_UPLINK + 10 * math.log10(t_coh)
    res["fft_points_at_256ksps"] = int(256e3 * t_coh)

    # bound on the Earth-rotation term: station surface speed at each EOSAT-1 station latitude
    omega_e = 7.2921159e-5
    res["station_speed_m_s"] = {name: omega_e * re * math.cos(math.radians(lat)) for name, lat in
                                (("Iqaluit", 63.747), ("O'Higgins", -63.321), ("Inuvik", 68.320),
                                 ("Troll", -72.012), ("Svalbard", 78.230))}
    res["rotation_frac_of_max_rr_pct"] = 100 * max(res["station_speed_m_s"].values()) / (v * re * math.cos(e5) / a)
    json.dump(res, open(OUT, "w"), indent=1)
    print(f"max station speed / max range rate: {res['rotation_frac_of_max_rr_pct']:.2f} %")
    print("station surface speeds (m/s):", {k: round(v) for k, v in res["station_speed_m_s"].items()})
    print(f"v_orb {v:.1f} m/s")
    for p in res["passes"]:
        print(f"emax {p['emax']:4.0f}: duration {p['duration_s']:.0f} s, |fd|max {p['fd_max_hz']/1e3:.2f} kHz, |fdr|max {p['fdr_max_hz_s']:.1f} Hz/s")
    print(f"closed form fd max {res['fd_max_closed_hz']/1e3:.2f} kHz, fdr max {res['fdr_max_closed_hz_s']:.1f} Hz/s, DL fd {res['fd_max_dl_hz']/1e3:.2f} kHz")
    print(f"TCXO {tcxo/1e3:.2f} kHz (aged {tcxo_aged/1e3:.2f}), window need {res['required_window_hz']/1e3:.2f} kHz (aged {res['required_window_aged_hz']/1e3:.2f}), guard {res['window_guard_hz']/1e3:.2f} kHz (aged {res['window_guard_aged_hz']/1e3:.2f}); TCXO at DL {res['tcxo_dl_hz']/1e3:.2f} kHz")
    print(f"pre-comp residual for 1 s timing error {res['precomp_residual_1s_hz']:.0f} Hz")
    for l in loops:
        print(f"B_L {l['B_L']:5.0f} Hz: wn {l['omega_n']:.1f} rad/s, phase err {l['phase_err_deg']:.2f} deg, loop SNR {l['loop_snr_db']:.1f} dB, sweep {l['sweep_rate_hz_s']:.0f} Hz/s -> {l['sweep_time_s']:.1f} s")
    print(f"FFT: bin {res['fft_bin_hz']:.0f} Hz, {res['fft_bins']} bins, SNR in bin {res['fft_snr_db']:.1f} dB, {res['fft_points_at_256ksps']} points")


if __name__ == "__main__":
    main()
