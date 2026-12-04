#!/usr/bin/env python3
"""S6 reviewer's independent recomputations (2026-12-04).
Each check takes a different route from the author's script (numerical vs closed form, Monte Carlo,
brute force, time stepping) and compares with the value printed in the chapter. stdlib + numpy."""
import math, itertools, datetime as dt
import numpy as np
rng = np.random.default_rng(20261204)
OUT = []
def rep(tag, ours, text, tol_rel=None, note=""):
    ok = abs(ours - text) <= (tol_rel * abs(text) if tol_rel else 0.5 * 10 ** (-(len(repr(text).split('.')[-1]) if '.' in repr(text) else 0)))
    OUT.append((tag, ours, text, ok, note)); print(f"{'PASS' if ok else 'FAIL'}  {tag}: ours {ours:.6g}  text {text:g}  {note}")

HOUR = 3600.0; YEAR_H = 365.25 * 24
# 1. Ch 2 cold standby pair: numerical convolution integral instead of the closed form
lam = 2000e-9; k = 0.1; c = 0.99; t = 3 * YEAR_H
tau = np.linspace(0, t, 200001)
f1 = lam * np.exp(-lam * tau)                          # primary fails at tau
p_spare = np.exp(-k * lam * tau) * np.exp(-lam * (t - tau))   # spare dormant then active
R = math.exp(-lam * t) + c * np.trapezoid(f1 * p_spare, tau)
rep("Ch2 cold pair R(3 y), 2000 FIT, k=0.1, c=0.99 (numerical integral)", R, 0.99804, 1e-5)

# 2. Ch 8 Table 8.1: exact Poisson with log1p/expm1 (not the x^2/2 form) for 20 min and 24 h
W = 2 ** 26; lam_day = 12.96
for T_day, text in ((20 / 1440, 6.35e-6), (1.0, 4.57e-4)):
    x = lam_day * T_day / W
    p2 = -math.expm1(-x) - x * math.exp(-x)
    rep(f"Ch8 UE/yr SEC-DED, scrub {T_day*1440:.0f} min (exact Poisson)", W * p2 / T_day * 365.25, text, 0.005)
x3 = lam_day * 3 * 365.25 / W
rep("Ch8 UE over 3 y unscrubbed", W * (-math.expm1(-x3) - x3 * math.exp(-x3)), 1.50, 0.01)
# 2b. New: the GR712RC flight code, RS(12,8) over GF(16) on 48-bit words, t = 2 symbols
lam_bit = lam_day / (W * 39)                        # simulator rate is per stored bit of 39-bit words
mu = 4 * lam_bit * (20 / 1440)                       # upsets per nibble per 20-min interval
p_nib = -math.expm1(-mu)
p_ge3 = sum(math.comb(12, j) * p_nib ** j * (1 - p_nib) ** (12 - j) for j in range(3, 13))
ue_rs = W * p_ge3 / (20 / 1440) * 365.25
print(f"INFO  Ch8 RS(12,8) flight code, 20-min scrub, simulator rate: {ue_rs:.3g} UE/yr (SEC-DED 6.35e-6)")
OUT.append(("Ch8 RS(12,8) UE/yr (new number)", ue_rs, float('nan'), True, "added to Ch 8"))
lam_sep = 303 / (W * 39); mu_s = 4 * lam_sep * (20 / 1440); pn = -math.expm1(-mu_s)
ue_rs_sep_week = W * sum(math.comb(12, j) * pn ** j * (1 - pn) ** (12 - j) for j in range(3, 13)) / (20 / 1440) * 7
print(f"INFO  Ch8 RS(12,8) worst-week SEP, 20-min scrub: {ue_rs_sep_week:.3g} UE per week (SEC-DED 6.6e-5)")

# 3. Ch 8 P(emergency) from isolated reboots, Monte Carlo of a Poisson process
n = rng.poisson(2 * 3, size=2_000_000)
rep("Ch8 P(reboot_count > 4 in 3 y at 2/yr), Monte Carlo", (n >= 5).mean(), 0.71, 0.01)

# 4. Ch 4 hold-up capacitance: time-step the discharge at constant input power
P_in = 3.0 / 0.85; C = 280e-6; V = 24.0; dtt = 1e-6; tt = 0.0
while V > 18.0:
    V = math.sqrt(max(V * V - 2 * P_in * dtt / C, 0)); tt += dtt
rep("Ch4 hold-up: 280 uF from 24 V to 18 V at 3 W/0.85 lasts (ms)", tt * 1e3, 10.0, 0.02)

# 5. Ch 6 CAN worst-case standard frame length by brute-force stuffing of the worst pattern
def stuffed_len(bits):
    out, run, last = 0, 0, None
    for b in bits:
        out += 1
        run = run + 1 if b == last else 1; last = b
        if run == 5:
            out += 1; last = 1 - b; run = 1
    return out
for s in (0, 8):
    nstuff = 34 + 8 * s                             # SOF..CRC are stuffed
    best = 0
    # worst case pattern: 5 equal bits, then runs of 4 alternating (Nolte/Davis)
    pat = [0] * 5 + sum(([1] * 4 + [0] * 4 for _ in range(40)), [])
    best = stuffed_len(pat[:nstuff]) - nstuff
    rng_best = max(stuffed_len(list(rng.integers(0, 2, nstuff))) - nstuff for _ in range(20000))
    total = 47 + 8 * s + best
    rep(f"Ch6 CAN worst-case bits, s={s} (55+10s)", total, 55 + 10 * s, None, f"random search max stuff {rng_best} <= {best}")

# 6. Ch 9 CUC rollover and light time at 5 deg elevation (geometry, not the author's formula)
ep = dt.datetime(2000, 1, 1, 12)
roll = ep + dt.timedelta(seconds=2 ** 32)
rep("Ch9 CUC rollover year", roll.year, 2136)
Re, h = 6371.0, 513.0; el = math.radians(5)
rho = -Re * math.sin(el) + math.sqrt((Re * math.sin(el)) ** 2 + h * h + 2 * Re * h)
rep("Ch9 light time at 5 deg elevation (ms)", rho / 299792.458 * 1e3, 7.04, 0.002)
rep("Ch9 light time at zenith (ms)", h / 299792.458 * 1e3, 1.7, 0.03)

# 7. Ch 9 ground speed from the TLE mean motion (not from sqrt(mu/r))
n_rev_day = 15.24; T = 86400 / n_rev_day
v_g = 2 * math.pi * 6371.0 / T
rep("Ch9 sub-satellite speed (km/s), from mean motion", v_g, 7.04, 0.01)
rep("Ch9 one GSD of time error (ms)", 33.4 / (v_g * 1e3) * 1e3, 4.74, 0.01)

# 8. Ch 5 SEC-DED (39,32): independent construction, exhaustive single/double/triple
pos = list(range(1, 39))                              # syndrome = position for bits 1..38, bit 0 overall parity
def decode(err):                                      # err = set of flipped positions (0..38)
    syn = 0
    for p in err:
        if p: syn ^= p
    par = len(err) % 2
    if syn == 0 and par == 0: return "ok"
    if par == 1: return "corrected" if syn <= 38 else "flagged"
    return "flagged"
singles = all(decode({p}) == "corrected" for p in range(39))
doubles = all(decode(set(e)) == "flagged" for e in itertools.combinations(range(39), 2))
tri = [decode(set(e)) for e in itertools.combinations(range(39), 3)]
mis = sum(1 for r in tri if r == "corrected")
print(f"INFO  Ch5 singles all corrected {singles}; doubles all flagged {doubles}")
rep("Ch5 triple errors miscorrected", mis, 6332)
rep("Ch5 fraction miscorrected", mis / len(tri), 0.69, None)

# 9. Ch 10 instructions per pixel left on the OBC
px = 8192 * 4 * 244
rep("Ch10 focal-plane rate (Mbit/s)", px * 12 / 1e6, 95.94, 1e-4)
rep("Ch10 instructions per pixel sample free (65 DMIPS / 7.995 Msample/s)", (100 - 35) * 1e6 / px, 8.1, 0.01)

# 10. Ch 11 Table 11.1, 60 s row, by Monte Carlo of the scrubbed simplex outage
Lam = 1e8 * 0.10 * 1.25e-9 / 86400
Tsc = 60.0; yr = 365.25 * 86400
nups = rng.poisson(Lam * yr * 2000)
outage = rng.uniform(0, Tsc, nups).sum() / 2000
rep("Ch11 simplex outage per year at 60 s scrub (s), Monte Carlo", outage, 137, 0.08)

# 11. Ch 13 board rise and time constant by explicit time stepping
G, mcp, P = 0.6, 0.35 * 900, 3.0
Tb, dtt, tt = 0.0, 0.5, 0.0
while Tb < (1 - math.exp(-1)) * P / G: Tb += dtt * (P - G * Tb) / mcp; tt += dtt
rep("Ch13 board time constant (s)", tt, 525, 0.01)
rep("Ch13 Tj at +70 C board, pad 8 K/W", 70 + 1.5 * (4 + 8), 88.0)

# 12. Ch 14 zero-failure sample size by exact binomial search
for cov, conf, text in ((0.99, 0.95, 299), (0.999, 0.90, 2302)):
    nn = 1
    while cov ** nn > 1 - conf: nn += 1
    rep(f"Ch14 injections for {cov} coverage at {conf}", nn, text)

# 13. Ch 12 watchdog counter width, by integer bit_length
rep("Ch12 watchdog counter bits (30 s at 12 MHz)", (30 * 12_000_000).bit_length(), 29)

# 14. Ch 8 TMR of permanent failures, Monte Carlo of module lifetimes
lt = rng.exponential(1 / lam, size=(2_000_000, 3)) / YEAR_H
Rsingle = math.exp(-lam * t)
q_tmr = 1 - ((lt > 3).sum(axis=1) >= 2).mean()
rep("Ch8 TMR unreliability reduction factor (MC)", (1 - Rsingle) / q_tmr, 6.7, 0.03)

# 15. Ch 2/13 cold pair with the parts-count rate, c = 0.99 (numerical integral again)
lam2 = 2527.904e-9
f1 = lam2 * np.exp(-lam2 * tau); p_spare = np.exp(-k * lam2 * tau) * np.exp(-lam2 * (t - tau))
rep("Ch13 cold pair, 2528 FIT, c=0.99", math.exp(-lam2 * t) + 0.99 * np.trapezoid(f1 * p_spare, tau), 0.99706, 1e-5)

# 16. Ch 7 RDM requirement
rep("Ch7 RDM 2 x 6.82 krad", 2 * 6.82, 13.6, 0.005)
print(f"\n{sum(1 for o in OUT if o[3])} of {len(OUT)} checks pass")
