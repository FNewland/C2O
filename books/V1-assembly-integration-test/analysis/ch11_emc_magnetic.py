#!/usr/bin/env python3
"""V1 Chapter 11 -- EMC, RF self-compatibility and magnetic cleanliness.

    python3 books/V1-assembly-integration-test/analysis/ch11_emc_magnetic.py

Writes analysis/ch11_emc_magnetic.json and analysis/NUMBERS_ch11.md.

Sections
  U  S-band uplink budget at 5 deg elevation from the configured values
     (manual/05_ttc.md section 3.1: ground EIRP 53 dBW, S/C 3 dBi, T_sys 800 K,
     Eb/N0 9.6 dB; ttc.yaml: 4 kbit/s, 2025.0 MHz, losses), receiver sensitivity
  D  desensitisation: noise floor in the TC bandwidth, allowable in-band
     interference, margin left for a measured interference level, and what the
     measurement chain must achieve (narrow RBW, preamplifier)
  P  power ripple: GEVS App. B 200 mV on 12 V scaled to the EOSAT-1 bus
  M  magnetic: dipole field and torque, measurement distance, synthetic
     least-squares dipole fit with +/-1 nT noise, CDS 2.1.8 magnet limit,
     momentum accumulated by the dipole torque
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
CFG = HERE.parents[2] / "sim" / "configs" / "eosat1"
C_LIGHT = 299792458.0
K_DB = -228.6        # 10 log10(k), dBW/(K Hz)
RE = 6378.137e3
MU_E = 3.986004418e14
MU0 = 4e-7 * math.pi
R: dict[str, dict] = {}


def rec(key, value, unit, inputs, check, label="calculated", fmt=None):
    R[key] = dict(value=value, unit=unit, inputs=inputs, check=check, label=label, fmt=fmt)
    v = value if isinstance(value, str) else (fmt.format(value) if fmt else f"{value:.4g}")
    print(f"{key:<38} {v:>12} {unit:<10} | {check}")


ttc = yaml.safe_load(open(CFG / "subsystems/ttc.yaml", encoding="utf-8"))
aocs = yaml.safe_load(open(CFG / "subsystems/aocs.yaml", encoding="utf-8"))
eps = yaml.safe_load(open(CFG / "subsystems/eps.yaml", encoding="utf-8"))


def slant_range(h, el_deg):
    el = math.radians(el_deg)
    return math.sqrt((RE + h) ** 2 - (RE * math.cos(el)) ** 2) - RE * math.sin(el)


def uplink():
    print("\n== U Uplink budget ==")
    f = ttc["ul_freq_mhz"] * 1e6
    lam = C_LIGHT / f
    h = 513e3
    d = slant_range(h, 5.0)
    rec("U.slant_5deg_km", d / 1e3, "km", "513 km, 5 deg elevation, spherical Earth", "between 513 km and horizon range", fmt="{:.0f}")
    fspl = 20 * math.log10(4 * math.pi * d / lam)
    d10 = slant_range(h, 10.0)
    rec("U.fspl_5deg_db", fspl, "dB", "20 log(4 pi d / lambda)", f"10 deg: {20*math.log10(4*math.pi*d10/lam):.1f} dB (manual quotes 164.0)", fmt="{:.1f}")
    eirp, gsc, tsys = 53.0, ttc["sc_gain_dbi"], 800.0
    # Atmospheric loss at 5 deg with the simulator's cosec rule below 30 deg (as ch13_rf_test_matrix.py);
    # review 2026-12-03: the zenith 0.5 dB used before gave 2.4 dB more margin than Ch. 13 and S8 N3.
    l_atm = ttc["atmospheric_loss_db"] * math.sin(math.radians(30)) / math.sin(math.radians(5.0))
    losses = l_atm + ttc["polarization_loss_db"]
    pr = eirp - fspl - losses + gsc
    rec("U.prx_dbm", pr + 30, "dBm", f"EIRP 53 dBW - FSPL - {losses:.2f} dB (cosec atmosphere) + {gsc} dBi", "S8 N3 quotes -84 dBm with its own loss set", fmt="{:.1f}")
    c_n0 = pr - K_DB - 10 * math.log10(tsys)
    rb = ttc["tc_uplink_rate_bps"]
    ebn0 = c_n0 - 10 * math.log10(rb) - ttc["implementation_loss_db"]
    req = ttc["required_eb_n0_db"]
    rec("U.c_n0_dbhz", c_n0, "dB-Hz", "Pr - k - 10 log Tsys (800 K)", "", fmt="{:.1f}")
    rec("U.ebn0_db", ebn0, "dB", f"C/N0 - 10 log {rb} - impl {ttc['implementation_loss_db']} dB", "", fmt="{:.1f}")
    rec("U.margin_db", ebn0 - req, "dB", f"minus required {req} dB", "manual: '> 6 dB at 5 deg'; S8 N3: 39.7 dB", fmt="{:.1f}")
    sens = req + ttc["implementation_loss_db"] + K_DB + 10 * math.log10(tsys) + 10 * math.log10(rb)
    rec("U.sensitivity_dbm", sens + 30, "dBm", "Eb/N0 req + impl + kT + 10 log Rb", f"Pr - sensitivity = {pr - sens:.1f} dB = margin", fmt="{:.1f}")
    rec("U.rssi_threshold_dbm", ttc["cmd_loss_rssi_threshold_dbm"], "dBm", "ttc.yaml cmd_loss_rssi_threshold_dbm", "used by the command-loss timer", label="read", fmt="{:.0f}")
    return dict(pr=pr, sens=sens, tsys=tsys, rb=rb, margin=ebn0 - req)


def desense(u):
    print("\n== D Desensitisation ==")
    tsys, rb = u["tsys"], u["rb"]
    b = 4000.0   # TC noise bandwidth taken as the bit rate (BPSK, 1 sample per bit) [ASSUMPTION]
    n_floor = K_DB + 10 * math.log10(tsys) + 10 * math.log10(b) + 30
    rec("D.noise_floor_4khz_dbm", n_floor, "dBm", "k Tsys B, Tsys 800 K, B 4 kHz", "", fmt="{:.1f}")
    n0 = K_DB + 10 * math.log10(tsys) + 30
    rec("D.noise_psd_dbm_hz", n0, "dBm/Hz", "k Tsys", f"kT0 (290 K) = {K_DB+10*math.log10(290)+30:.1f} dBm/Hz", fmt="{:.1f}")
    for rel in (-10.0, -5.87):
        deg = 10 * math.log10(1 + 10 ** (rel / 10))
        rec(f"D.limit_{abs(rel):g}db_dbm", n_floor + rel, "dBm", f"interference {rel} dB re noise floor in 4 kHz", f"desense {deg:.2f} dB", fmt="{:.1f}")
        rec(f"D.desense_{abs(rel):g}db_db", deg, "dB", "10 log(1 + I/N)", "", fmt="{:.2f}")
    # margin left when the measured interference is I (check: I -> 0 returns the margin)
    for i_dbm in (-200.0, -143.5, -133.5, -120.0, -100.0):
        i_rel = i_dbm - n_floor
        loss = 10 * math.log10(1 + 10 ** (i_rel / 10))
        rec(f"D.margin_with_I_{abs(int(i_dbm))}dbm_db", u["margin"] - loss, "dB", f"I = {i_dbm} dBm in 4 kHz", "I -> 0 gives the clear-sky margin", fmt="{:.1f}")
    # level that would close the link exactly at 5 deg
    i_close = n_floor + 10 * math.log10(10 ** (u["margin"] / 10) - 1)
    rec("D.I_closes_link_dbm", i_close, "dBm", "I for which desense = margin", "far above any credible self-emission", fmt="{:.1f}")
    # measurement chain: analyser DANL [ASSUMPTION -150 dBm/Hz without preamp]
    danl = -150.0
    lim = n_floor - 10.0
    rec("D.limit_psd_dbm_hz", lim - 10 * math.log10(b), "dBm/Hz", "limit spread over 4 kHz (broadband case)", "below kT0 = -174 dBm/Hz", fmt="{:.1f}")
    # with LNA of NF 1 dB, high gain: measurement floor = -174 + 1 dBm/Hz
    lna_floor = -174.0 + 1.0
    for rbw in (4000.0, 100.0, 10.0):
        rec(f"D.meas_floor_lna_rbw{int(rbw)}_dbm", lna_floor + 10 * math.log10(rbw), "dBm", f"LNA NF 1 dB, RBW {rbw:g} Hz", f"limit for a CW spur {lim:.1f} dBm", fmt="{:.1f}")
    rec("D.meas_floor_noLNA_rbw10_dbm", danl + 10, "dBm", "DANL -150 dBm/Hz [ASSUMPTION], RBW 10 Hz", "too high: preamp needed", fmt="{:.1f}")
    # broadband: required detection of a rise in floor
    rec("D.broadband_rise_at_limit_db", 10 * math.log10(1 + 10 ** ((lim - (lna_floor + 10*math.log10(b))) / 10)), "dB",
        "floor rise in the LNA chain if the spacecraft adds broadband noise at the limit", "needs a reference measurement with the port terminated", fmt="{:.2f}")


def ripple():
    print("\n== P Power ripple ==")
    rec("P.gevs_ratio_pct", 100 * 0.200 / 12.0, "%", "200 mV p-p on 12 V (GEVS App. B 2.5)", "", fmt="{:.2f}")
    vb = eps["battery"]["voltage_nom"]
    rec("P.scaled_28v8_mV", 0.200 / 12.0 * vb * 1e3, "mV p-p", f"same ratio on {vb} V", "proportional scaling; S3 owns the limit", fmt="{:.0f}")
    for v in (eps["battery"]["soc_0_v"], eps["battery"]["soc_100_v"]):
        rec(f"P.ratio_200mV_at_{v:g}V_pct", 100 * 0.2 / v, "%", f"200 mV unscaled at {v} V", "", fmt="{:.2f}")


def magnetic():
    print("\n== M Magnetic cleanliness ==")
    m = np.array(aocs["disturbances"]["residual_dipole_am2"], dtype=float)
    mm = float(np.linalg.norm(m))
    rec("M.dipole_Am2", mm, "A m2", "aocs.yaml residual_dipole_am2 magnitude", "H6.4 0.0112", fmt="{:.4f}")
    for r in (1.0, 1.5, 2.0):
        rec(f"M.B_axial_{r:g}m_nT", MU0 * mm / (2 * math.pi * r ** 3) * 1e9, "nT", f"mu0 m/(2 pi r^3), r = {r} m", "equatorial is half", fmt="{:.2f}")
    rec("M.B_equat_1m_nT", MU0 * mm / (4 * math.pi) * 1e9, "nT", "mu0 m/(4 pi r^3), r = 1 m", "", fmt="{:.2f}")
    r1 = (MU0 * mm / (2 * math.pi * 1e-9)) ** (1 / 3)
    rec("M.r_for_1nT_axial_m", r1, "m", "distance where the axial field falls to 1 nT", "B(r1) = 1.000 nT", fmt="{:.2f}")
    r5 = (MU0 * mm / (2 * math.pi * 5e-9)) ** (1 / 3)
    rec("M.r_for_5nT_axial_m", r5, "m", "axial field 5 nT (5 x the GEVS +/-1 nT tolerance)", "", fmt="{:.2f}")
    for b in (30e-6, 50e-6):
        rec(f"M.torque_{int(b*1e6)}uT_Nm", mm * b, "N m", f"|m| B, B = {b*1e6:.0f} uT", "aocs.yaml ~5e-7 N m", fmt="{:.2e}")
    rec("M.torque_frac_wheel_pct", 100 * mm * 50e-6 / aocs["reaction_wheels"]["max_torque_nm"], "%", "at 50 uT vs 2 mN m wheel torque", "", fmt="{:.3f}")
    rec("M.dipole_frac_mtq_pct", 100 * mm / aocs["magnetorquers"]["max_dipole_am2"], "%", "vs 1.6 A m2 rod", "", fmt="{:.2f}")
    # cyclic torque amplitude tau at orbit rate -> peak momentum tau/omega
    a = RE + 513e3
    T = 2 * math.pi * math.sqrt(a ** 3 / MU_E)
    w = 2 * math.pi / T
    h = mm * 50e-6 / w
    rec("M.orbit_period_min", T / 60, "min", "513 km circular", "", fmt="{:.1f}")
    rec("M.h_peak_Nms", h, "N m s", "tau/omega_orbit for a torque cycling at orbit rate", f"{100*h/0.030:.1f} % of the 0.030 N m s wheel", fmt="{:.2e}")
    rec("M.h_peak_pct_wheel", 100 * h / 0.030, "%", "", "", fmt="{:.1f}")
    # acceptance 0.02 A m2 (V1-X11 assumption)
    rec("M.accept_torque_50uT_Nm", 0.02 * 50e-6, "N m", "0.02 A m2 x 50 uT", "V1-X11 1 uN m", fmt="{:.1e}")
    # CDS 2.1.8: 0.5 gauss above Earth outside the envelope -> single magnet at 5 cm inside the wall
    for rr in (0.05, 0.02):
        mlim = 2 * math.pi * rr ** 3 * 50e-6 / MU0
        rec(f"M.cds_magnet_{int(rr*100)}cm_Am2", mlim, "A m2", f"dipole giving 50 uT on axis at {rr*100:.0f} cm", "CDS 2.1.8 0.5 G limit", fmt="{:.4f}")
    # synthetic measurement: 12 points on a 1 m ring (turntable, 30 deg steps) x 3 heights, +/-1 nT noise
    rng = np.random.default_rng(20261201)
    pts = []
    for z in (-0.3, 0.0, 0.3):
        for k in range(12):
            th = math.radians(30 * k)
            pts.append([math.cos(th), math.sin(th), z])
    P = np.array(pts)

    def field_matrix(p):
        rr = np.linalg.norm(p); u = p / rr
        return MU0 / (4 * math.pi * rr ** 3) * (3 * np.outer(u, u) - np.eye(3))
    A = np.vstack([field_matrix(p) for p in P])
    b_true = A @ m
    fits = []
    for _ in range(2000):
        bn = b_true + rng.uniform(-1e-9, 1e-9, size=b_true.shape)
        fits.append(np.linalg.lstsq(A, bn, rcond=None)[0])
    fits = np.array(fits)
    mags = np.linalg.norm(fits, axis=1)
    rec("M.fit_points", len(P), "-", "12 azimuths x 3 heights on a 1 m ring", "", fmt="{:d}")
    rec("M.fit_mean_Am2", float(mags.mean()), "A m2", "least-squares fit, 2000 noise draws, uniform +/-1 nT", f"true {mm:.4f}", fmt="{:.4f}")
    rec("M.fit_sigma_Am2", float(mags.std()), "A m2", "standard deviation of fitted |m|", f"{100*mags.std()/mm:.1f} % of |m|", fmt="{:.5f}")
    rec("M.fit_sigma_pct", float(100 * mags.std() / mm), "%", "", "", fmt="{:.1f}")
    rec("M.fit_noise_free_err", float(np.linalg.norm(np.linalg.lstsq(A, b_true, rcond=None)[0] - m)), "A m2", "noise-free fit error", "should be ~0 (method check)", fmt="{:.1e}")


def text_values(u):
    print("\n== P Values quoted in the text and problem answers ==")
    tsys, b = u["tsys"], 4000.0
    n_floor = K_DB + 10 * math.log10(tsys) + 10 * math.log10(b) + 30
    for i_dbm in (-200.0, -143.5, -133.5, -120.0, -100.0):
        rel = i_dbm - n_floor
        rec(f"P.rel_{abs(int(i_dbm))}", rel, "dB", f"I = {i_dbm} dBm relative to the floor", "", fmt="{:+.1f}")
        rec(f"P.desense_{abs(int(i_dbm))}", 10 * math.log10(1 + 10 ** (rel / 10)), "dB", "10 log(1 + I/N)", "", fmt="{:.2f}")
    lim = n_floor - 10
    i_close = n_floor + 10 * math.log10(10 ** (u["margin"] / 10) - 1)
    rec("P.close_above_limit_dB", i_close - lim, "dB", "I that closes the link minus the S8 limit", "", fmt="{:.0f}")
    rec("P.floor10_below_limit_dB", lim - (-173.0 + 10), "dB", "limit minus LNA floor in 10 Hz", "", fmt="{:.1f}")
    rec("P.loop_dipole_Am2", 2.0 * 50e-4, "A m2", "2 A x 50 cm2", "", fmt="{:.3f}")
    # Problem 5: 0.035 A m2 magnet 0.10 m inside the envelope, axial field at the surface
    rec("P.p5_field_uT", MU0 * 0.035 / (2 * math.pi * 0.10 ** 3) * 1e6, "uT", "mu0 m/(2 pi r^3), r = 0.10 m", "CDS limit 50 uT", fmt="{:.1f}")
    # Problem 6: EIRP -10 dB, limit met exactly
    m6 = u["margin"] - 10 - 10 * math.log10(1.1)
    rec("P.p6_margin_dB", m6, "dB", "margin - 10 - 0.41", "", fmt="{:.1f}")
    need = u["margin"] - 10 - 3.0
    i6 = n_floor + 10 * math.log10(10 ** (need / 10) - 1)
    rec("P.p6_I_for_3dB_dbm", i6, "dBm", "I leaving 3 dB with EIRP -10 dB", f"{i6 - lim:.0f} dB above the limit", fmt="{:.1f}")
    rec("P.p6_I_above_limit_dB", i6 - lim, "dB", "", "", fmt="{:.0f}")
    # Problem 7: spur -150 dBm
    for rbw in (100.0, 10.0):
        rec(f"P.p7_above_floor_rbw{int(rbw)}_dB", -150.0 - (-173.0 + 10 * math.log10(rbw)), "dB", f"spur over LNA floor, RBW {rbw:g} Hz", "", fmt="{:.0f}")
    rec("P.p7_below_limit_dB", lim - (-150.0), "dB", "limit minus spur", "", fmt="{:.1f}")


def main():
    u = uplink(); desense(u); ripple(); magnetic(); text_values(u)
    with open(HERE / "ch11_emc_magnetic.json", "w", encoding="utf-8") as fh:
        json.dump(R, fh, indent=1, default=float)
    lines = ["# V1 Chapter 11 — number log", "",
             "Generated by `analysis/ch11_emc_magnetic.py` (rerun to refresh). Inputs: `ttc.yaml` (frequencies, "
             "rates, losses, required Eb/N0, RSSI threshold), `manual/05_ttc.md` §3.1 (ground EIRP 53 dBW, "
             "T_sys 800 K), `aocs.yaml` (residual dipole, wheel torque, rod dipole), `eps.yaml` (bus voltages), "
             "GEVS App. B §2.5 and §1.13 (±1 nT), CDS-14.1 §2.1.8. Assumptions: TC noise bandwidth 4 kHz; "
             "spectrum-analyser DANL −150 dBm/Hz without preamplifier; LNA noise figure 1 dB; measurement ring "
             "of 36 points at 1 m with uniform ±1 nT error.", "",
             "| ID | Value | Unit | Inputs | Independent check | Label |", "|---|---|---|---|---|---|"]
    for k, v in R.items():
        val = v["value"] if isinstance(v["value"], str) else (v["fmt"].format(v["value"]) if v["fmt"] else f"{v['value']:.4g}")
        lines.append(f"| {k} | {val} | {v['unit']} | {v['inputs']} | {v['check']} | {v['label']} |")
    (HERE / "NUMBERS_ch11.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\n{len(R)} numbers -> NUMBERS_ch11.md")


if __name__ == "__main__":
    main()
