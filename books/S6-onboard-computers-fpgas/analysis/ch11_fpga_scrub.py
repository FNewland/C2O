#!/usr/bin/env python3
"""S6 Chapter 11 - configuration scrubbing of an SRAM-based FPGA (the
alternative to EOSAT-1's flash payload FPGA, EXTENSION E8), with and without
TMR; scrub bandwidth; fault-injection sample sizes; beam-test fluence.

    python3 books/S6-onboard-computers-fpgas/analysis/ch11_fpga_scrub.py

Writes results_ch11_scrub.json.

Model (derived in Chapter 11, section 11.2.2):
  essential-upset rate      L_e = N_c * f_e * lam
  simplex design:
    functional interrupts   Poisson with rate L_e (scrub period T does not
                            change how often they happen)
    mean outage per upset   T/2 (readback or blind scrub repairs at the next
                            pass; detection position uniform in [0, T])
    unavailability          U = L_e * T / 2           (L_e*T << 1)
  TMR design split into G independent voting partitions, essential bits
  spread evenly over 3G domain-partitions with rate r = L_e / (3G) each:
    a partition fails when a second domain of the same partition is hit
    while the first is still corrupted:
      rate_fail ~= G * 3r * (2r * T/2) = L_e^2 T / (3G)
Checks: Monte Carlo of the TMR model at an accelerated rate; limiting cases.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
orbit = yaml.safe_load(open(CFG / "orbit.yaml", encoding="utf-8"))
T_ORBIT = 86400.0 / float(orbit["tle_line2"][52:63])
LIFE_S = 3 * 365.25 * 86400          # series baseline: 3-year design life
DAY = 86400.0
R = {}


def put(k, v, u, note=""):
    R[k] = dict(value=v, unit=u, note=note)


# ---------------------------------------------------------------- inputs
Nc = 1.0e8          # [ASSUMPTION A10.1] configuration bits
fe = 0.10           # [ASSUMPTION A11.1] essential-bit fraction (bracket 0.05-0.30)
fe_range = (0.05, 0.30)
rates = {"D1_low": 1.25e-10, "D1_high": 1.25e-9, "simulator": 4.95e-9}  # /bit/day
put("T_orbit_s", T_ORBIT, "s")
put("life_days", LIFE_S / DAY, "day")


def Le(lam_day, f=fe):
    return Nc * f * lam_day / DAY     # essential upsets per second


for k, lam in rates.items():
    L = Le(lam)
    put(f"Le_per_day_{k}", L * DAY, "1/day")
    put(f"mean_days_between_{k}", 1 / (L * DAY), "day")
    put(f"P_interrupt_per_orbit_{k}", 1 - math.exp(-L * T_ORBIT), "-")
    put(f"interrupts_life_{k}", L * LIFE_S, "-")
    put(f"P_no_interrupt_life_{k}", math.exp(-L * LIFE_S), "-")

# central case for the worked example: D1 high rate
lamc = rates["D1_high"]
Lc = Le(lamc)
T_list = [1.0, 10.0, 60.0, 600.0, 3600.0, 86400.0]
for T in T_list:
    put(f"U_simplex_T{int(T)}", Lc * T / 2, "-", "unavailability")
    put(f"outage_per_year_T{int(T)}_s", Lc * T / 2 * 365.25 * DAY, "s/yr")
    for G in (1, 100):
        rf = Lc**2 * T / (3 * G)
        put(f"tmr_fail_rate_T{int(T)}_G{G}", rf, "1/s")
        put(f"P_tmr_fail_life_T{int(T)}_G{G}", 1 - math.exp(-rf * LIFE_S), "-")
        put(f"P_tmr_fail_orbit_T{int(T)}_G{G}", 1 - math.exp(-rf * T_ORBIT), "-")
# essential-fraction bracket on the central case
for f in fe_range:
    put(f"Le_per_day_fe{f}", Le(lamc, f) * DAY, "1/day")
# scrub period that holds simplex unavailability at 1e-5 and 1e-6
for Ut in (1e-5, 1e-6):
    put(f"T_for_U{Ut:g}", 2 * Ut / Lc, "s")
# scrub period at which P(TMR defeated over life) = 1e-3, G = 1
put("T_for_Ptmr1e-3_G1_h", -math.log(1 - 1e-3) * 3 / (Lc**2 * LIFE_S) / 3600, "h")

# ---------------------------------------------- Monte Carlo check of TMR law
rng = np.random.default_rng(1111)


def mc_tmr(L, T, G, horizon, n_runs):
    """Simulate upsets into 3G domain-partitions; periodic scrub at k*T clears
    all corruption; count runs with a two-domain coincidence in a partition."""
    fails = 0
    for _ in range(n_runs):
        n = rng.poisson(L * horizon)
        if n < 2:
            continue
        t = np.sort(rng.uniform(0, horizon, n))
        part = rng.integers(0, G, n)
        dom = rng.integers(0, 3, n)
        win = np.floor(t / T).astype(np.int64)
        key = win * G + part
        failed = False
        order = np.lexsort((dom, key))
        k_s, d_s = key[order], dom[order]
        same = k_s[1:] == k_s[:-1]
        diff = d_s[1:] != d_s[:-1]
        if np.any(same & diff):
            failed = True
        fails += failed
    return fails / n_runs


L_acc, T_acc, G_acc, H_acc = 1e-3, 50.0, 4, 2.0e4  # accelerated case
p_mc = mc_tmr(L_acc, T_acc, G_acc, H_acc, 20000)
rf = L_acc**2 * T_acc / (3 * G_acc)
p_an = 1 - math.exp(-rf * H_acc)
put("mc_tmr_P", p_mc, "-", f"L={L_acc}/s T={T_acc}s G={G_acc} horizon={H_acc}s, 20000 runs")
put("mc_tmr_P_analytic", p_an, "-")
put("mc_tmr_ratio", p_mc / p_an, "-", "expected close to 1 (first-order formula)")
put("mc_tmr_LeT", L_acc * T_acc, "-", "small-parameter check: L*T/(3G) << 1")

# limiting case: G -> large, failure rate -> 0; T -> 0, rate -> 0 (checked by formula form)

# ---------------------------------------------- scrub bandwidth
port_bits, port_hz = 32, 100e6        # [ASSUMPTION A11.2] configuration port
port_Bps = port_bits / 8 * port_hz
t_read = Nc / 8 / port_Bps
put("cfg_port_MB_s", port_Bps / 1e6, "MB/s")
put("cfg_bytes_MB", Nc / 8 / 1e6, "MB")
put("t_full_readback_ms", t_read * 1e3, "ms")
for T in (1.0, 10.0, 60.0):
    put(f"port_duty_T{int(T)}_pct", t_read / T * 100, "%")
# blind scrub from external flash over SPI at 50 MHz, quad (4 bits/clock) [A11.3]
spi_Bps = 4 * 50e6 / 8
put("t_blind_spi_quad_s", Nc / 8 / spi_Bps, "s")

# ---------------------------------------------- fault-injection sample size
# zero observed failures: n >= ln(1-C)/ln(1-p)
for p in (1e-2, 1e-3):
    put(f"n_zero_fail_95_p{p:g}", math.ceil(math.log(0.05) / math.log(1 - p)), "injections")
# estimate a proportion to +/-1 % absolute at 95 % (normal approx), worst case p=0.5
put("n_prop_1pct", math.ceil(1.96**2 * 0.25 / 0.01**2), "injections")
# exhaustive campaign on the WE11.2 global-TMR counter: 48 flops x 2^16 states is
# not needed; injections per essential bit for a 1e7-bit essential set
put("n_inject_per_s_emulated", 1e3, "1/s", "[ASSUMPTION A11.4] emulator rate")
put("t_exhaustive_ess_h", Nc * fe / 1e3 / 3600, "h", "one injection per essential bit")

# ---------------------------------------------- beam-test planning
# Poisson counting: relative 1-sigma error = 1/sqrt(N); for +/-10 % need N = 100.
sigma_bit = 1.6e-8      # cm^2/bit, GR712RC on-chip SRAM saturation [Sturesson-2011],
                        # used here only as an order-of-magnitude per-bit value
bits_dut = 1.0e8        # same device size as above
N_target = 100
fluence = N_target / (sigma_bit * bits_dut)
put("beam_events_10pct", N_target, "events")
put("beam_fluence_bit_cm2", fluence, "ions/cm^2", "configuration-bit cross section at saturation")
# flux limit: keep configuration upsets per readback-scrub cycle below 0.1, or
# upsets accumulate and a TMR design is tested in a state it never sees in orbit
up_per_fluence = sigma_bit * bits_dut          # upsets per (ion/cm^2)
flux_max = 0.1 / (up_per_fluence * t_read)
put("beam_upsets_per_unit_fluence", up_per_fluence, "upsets per ion/cm^2")
put("beam_flux_max", flux_max, "ions/(cm^2 s)", "0.1 upset per 31.25 ms readback")
put("beam_time_bit_s", fluence / flux_max, "s")
# design-level functional-interrupt cross section of a TMR design [ASSUMPTION A11.5]
sigma_design = 1.0e-6
fl_d = N_target / sigma_design
put("beam_sigma_design_cm2", sigma_design, "cm^2", "[ASSUMPTION A11.5]")
put("beam_fluence_design_cm2", fl_d, "ions/cm^2")
put("beam_time_design_days", fl_d / flux_max / DAY, "day", "at the accumulation-limited flux")
# counting statistics for one essential-bit run where 7 failures are seen (Problem)
def chi2_ppf_upper_poisson(k, conf=0.95):
    # upper limit of Poisson mean for k observed, via bisection on the CDF
    lo, hi = 0.0, 10.0 * (k + 5)
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        cdf = sum(math.exp(-mid) * mid**i / math.factorial(i) for i in range(k + 1))
        if cdf > 1 - conf:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)
put("poisson_upper95_k0", chi2_ppf_upper_poisson(0), "events", "check: = 2.996")
put("poisson_upper95_k7", chi2_ppf_upper_poisson(7), "events")

# ---------------------------------------------- sensitivity: Chapter 7 physics rates
# Chapter 7 WE7.2: D3 generic commercial SDRAM 3.2549e-9 /bit/day (GCR, quiet,
# unmodulated); GR712RC on-chip SRAM (large-cell 180 nm-class SRAM) 4.15e-7 /bit/day.
for k, lam in {"ch7_sdram": 3.2549e-9, "ch7_gr712_sram": 4.15e-7}.items():
    L = Le(lam)
    put(f"Le_per_day_{k}", L * DAY, "1/day")
    put(f"U_simplex_T60_{k}", L * 30, "-")
    put(f"P_tmr_life_T60_G1_{k}", 1 - math.exp(-(L**2 * 60 / 3) * LIFE_S), "-")
    put(f"T_for_Ptmr1e-3_G1_{k}_s", -math.log(1 - 1e-3) * 3 / (L**2 * LIFE_S), "s")

# ---------------------------------------------- problems and campaign precision
put("p1_Le_per_day", 2e8 * 0.08 * 1.25e-9, "1/day", "Problem 11.1")
put("p1_interval_day", 1 / (2e8 * 0.08 * 1.25e-9), "day")
t_p2 = 12.5e6 / (2 * 50e6)
put("p2_pass_s", t_p2, "s", "Problem 11.2: 16-bit port at 50 MHz")
put("p2_duty_pct", t_p2 / 5 * 100, "%")
put("p5_secded_kbit", 36 * 39 / 32, "kbit", "Problem 11.5")
put("p7_sigma_cm2", 7 / 5e6, "cm^2", "Problem 11.7")
put("p7_upper_cm2", chi2_ppf_upper_poisson(7) / 5e6, "cm^2")
put("p7_fluence_100", 100 / (7 / 5e6), "ions/cm^2")
put("fi_halfwidth_4000", 1.96 * math.sqrt(0.25 / 4000), "-", "95 % half-width at n = 4000, p = 0.5")

# ---------------------------------------------- curve data for figure 11.2
Ts = np.logspace(0, 5, 81)
curves = {}
for k, lam in rates.items():
    L = Le(lam)
    curves[k] = dict(U=(L * Ts / 2).tolist(),
                     P_tmr_life_G1=(1 - np.exp(-(L**2 * Ts / 3) * LIFE_S)).tolist(),
                     P_tmr_life_G100=(1 - np.exp(-(L**2 * Ts / 300) * LIFE_S)).tolist())
out = dict(results=R, curves=dict(T_s=Ts.tolist(), **curves))
(HERE / "results_ch11_scrub.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
for k, v in R.items():
    print(f"{k:34s} {v['value']:.6g} {v['unit']}  {v['note']}")
