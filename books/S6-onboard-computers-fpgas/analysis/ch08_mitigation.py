#!/usr/bin/env python3
"""S6 Ch 8 -- EDAC + scrub reliability (Poisson word model, T^2 law, Monte Carlo), MBU and
interleaving, TMR reliability with voter and common-cause failure, SEL threshold sizing, reboot
counter statistics, seu_count limit timing.

Upset rates: simulator 1.5e-4 /s (obdh_basic.py); physics rates from ch07_radiation.out.json
(D3 SDRAM rates scaled to the 39-bit codeword).  Memory: 2^26 words x 39 bits (E2).
"""
from __future__ import annotations
import json, math
import numpy as np
from ch05_08_common import Log, HERE, DAY, YEAR, DESIGN_LIFE_YR, ACTIVE_YR

L = Log("ch08_mitigation")
W = 2**26
r7 = json.loads((HERE / "ch07_radiation.out.json").read_text())
rates = {  # upsets per second over the whole memory (codeword bits)
    "simulator": 1.5e-4,
    "physics quiet LIS": r7["quiet_upsets_per_day_256MB_LIS incl. check bits x39/32"]["value"] / DAY,
    "physics quiet FF400": r7["quiet_upsets_per_day_256MB_FF400 incl. check bits x39/32"]["value"] / DAY,
    "physics worst week": r7["sep_ww_upsets_per_day_256MB incl. check bits x39/32"]["value"] / DAY,
}
def ue_rate(lam, T):
    x = lam / W * T
    p2 = -math.expm1(-x) - x * math.exp(-x)       # P(>=2 hits in a word during T), stable form
    return W * p2 / T                              # uncorrectable words per second
def ue_approx(lam, T):
    return lam**2 * T / (2 * W)
for name, lam in rates.items():
    L.rec(f"rate {name}", lam * DAY, "/day")
    for Tlab, T in (("20 min", 1200.0), ("24 h", DAY)):
        u = ue_rate(lam, T)
        L.rec(f"UE/yr {name} scrub {Tlab}", u * YEAR, "/yr", f"T^2 approx {ue_approx(lam,T)*YEAR:.3e}")
        L.rec(f"MTBUE {name} scrub {Tlab}", 1 / u / YEAR, "yr")
    for yrs in (ACTIVE_YR, DESIGN_LIFE_YR):
        Tn = yrs * YEAR
        L.rec(f"expected UE words, no scrub, {yrs:g} yr, {name}", ue_rate(lam, Tn) * Tn, "words")
# scrub period for a target in the worst week
tgt = 1e-3 / YEAR
lam = rates["physics worst week"]
L.rec("max scrub period for 1e-3 UE/yr at worst-week rate", 2 * W * tgt / lam**2 / 3600, "h")
L.rec("max scrub period for 1e-3 UE/yr at simulator rate", 2 * W * tgt / rates["simulator"]**2 / 3600, "h")
# bandwidth
L.rec("scrub bandwidth 20 min (256 MiB data)", 256 * 2**20 / 1200 / 1e3, "kB/s")
L.rec("scrub share of 320 MB/s peak", 256 * 2**20 / 1200 / 320e6 * 100, "%")
L.rec("scrub share of 320 MB/s peak, 24 h", 256 * 2**20 / DAY / 320e6 * 100, "%")
# Monte Carlo check on a scaled memory: P(>=2 hits) at lamw*T = 2e-3
rng = np.random.default_rng(11)
n_w, trials, x = 200_000, 400, 1e-2
hits = rng.poisson(x, size=(trials, n_w))
mc = float(np.mean(hits >= 2)); an = -math.expm1(-x) - x * math.exp(-x)
L.rec("Monte Carlo P(>=2) scaled", mc, "", f"analytic {an:.4e}")
# 3-yr worst week duration: a worst week inside the life with 20-min scrub
u_ww = ue_rate(rates["physics worst week"], 1200.0)
L.rec("expected UE words during one worst week, 20-min scrub", u_ww * 7 * DAY, "words")
L.rec("expected UE words during one worst week, 24 h scrub", ue_rate(rates["physics worst week"], DAY) * 7 * DAY, "words")

# GR712RC published MBE benchmark: SEU 5.8e-7 /device/s, N = 34 816 words, t_acc = 0.5 s
lam_d, N, t = 5.8e-7, 34816, 0.5
xw = lam_d / N * t
L.rec("GR712RC MBE rate, Poisson pair term", N * (xw**2 / 2) / t * DAY, "/device/day", "published 4e-13 /device/day")
L.rec("GR712RC MBE rate without the 1/2", N * xw**2 / t * DAY, "/device/day")
L.rec("GR712RC test residual/corrected ratio (IU)", 28 / 98531)

# MBU fraction and interleaving
for f in (0.001, 0.01):
    lam = rates["simulator"]
    L.rec(f"UE/yr no interleave, MBU fraction {f}", f * lam * YEAR, "/yr", "each 2-bit MBU in one word is uncorrectable")
L.rec("UE/yr interleaved (random pairs only), sim, 20 min", ue_rate(rates["simulator"], 1200.0) * YEAR, "/yr")

# ---------------------------------------------------------------- TMR
lam = 2000e-9    # per hour [ASSUMPTION, as Ch 2 WE2.1]
lv = 100e-9      # voter per hour [ASSUMPTION]
t = DESIGN_LIFE_YR * 8766
R = math.exp(-lam * t)
Rt = 3 * R**2 - 2 * R**3
L.rec("simplex R, 3 yr, 2000 FIT", R)
L.rec("TMR R (perfect voter)", Rt)
L.rec("TMR R with 100 FIT voter", Rt * math.exp(-lv * t))
L.rec("TMR crossover time ln2/lambda", math.log(2) / lam / 8766, "yr")
L.rec("voter rate that cancels TMR gain at 3 yr", (math.log(Rt) - math.log(R)) / t * 1e9, "FIT")
# beta factor that cancels gain
for beta in (0.01, 0.05, 0.1):
    Ri = math.exp(-(1 - beta) * lam * t)
    Rb = (3 * Ri**2 - 2 * Ri**3) * math.exp(-beta * lam * t)
    L.rec(f"TMR R with common-cause beta = {beta}", Rb, "", f"unreliability {1-Rb:.4f}; beta=1 returns simplex")
L.rec("unreliability simplex / TMR", (1 - R) / (1 - Rt))
# register-level SEU TMR
lff = 4.15e-7 / DAY      # per bit per s, GR712RC-SRAM-like (Ch 7 WE7.2) [ASSUMPTION for flip-flops]
Tclk = 1 / 80e6
L.rec("TMR register fail rate, voted every clock", 3 * lff**2 * Tclk * YEAR, "/bit/yr", "3 lambda^2 Tclk")
p = -math.expm1(-lff * t * 3600)
L.rec("simplex register upset probability, 3 yr, never rewritten", p)
L.rec("TMR register (no refresh) failure probability, 3 yr", 3 * p**2 - 2 * p**3)
# hardware cost
L.rec("TMR flip-flop overhead (3x + voter)", 3.0, "x", "plus ~1 voter per protected bit")

# ---------------------------------------------------------------- SEL threshold [ASSUMPTIONS in text]
P_board, eff = 3.0, 2.6 / 3.0
I33, I18 = 1.6 / 3.3, 1.0 / 1.8
L.rec("3.3 V rail current", I33, "A"); L.rec("1.8 V rail current", I18, "A")
for V in (24.0, 28.8, 33.6):
    L.rec(f"OBC input current at {V} V", P_board / V, "A")
dI = 0.200
L.rec("input-line current step for 200 mA SEL on 3.3 V", dI * 3.3 / eff / 28.8 * 1e3, "mA")
L.rec("input current span over 24-33.6 V", (P_board / 24.0 - P_board / 33.6) * 1e3, "mA")
L.rec("3.3 V rail: max normal (+30%)", 1.3 * I33, "A")
L.rec("3.3 V rail: min normal + SEL", 0.7 * I33 + dI, "A", "overlap if < max normal")
Isd = 0.100
L.rec("SDRAM rail: max normal", 1.3 * Isd, "A"); L.rec("SDRAM rail: min normal + SEL", 0.7 * Isd + dI, "A")
L.rec("SDRAM rail threshold chosen", 0.200, "A")
L.rec("window whole 3.3 V rail (min SEL - max normal)", (0.7 * I33 + dI - 1.3 * I33) * 1e3, "mA")
L.rec("window SDRAM branch (min SEL - max normal)", (0.7 * Isd + dI - 1.3 * Isd) * 1e3, "mA")
C, ramp = 47e-6, 1e-3
L.rec("in-rush for 47 uF, 3.3 V in 1 ms", C * 3.3 / ramp * 1e3, "mA")
L.rec("SDRAM rail current during soft start", (C * 3.3 / ramp + Isd) * 1e3, "mA", "exceeds the 200 mA threshold: blank detection for the 1 ms ramp plus margin")
Rb = 100.0
L.rec("rail decay to 0.5 V (100 ohm bleed, 47 uF)", Rb * C * math.log(3.3 / 0.5) * 1e3, "ms")
L.rec("response time budget: filter + switch", 10 + 5, "us")
L.rec("time spent off per SEL event (off time 20 ms + reboot 50 s)", 50.02, "s")

# ---------------------------------------------------------------- reboot counter
def p_ge(k, m):
    return 1 - sum(math.exp(-m) * m**i / math.factorial(i) for i in range(k))
for per_yr in (1.0, 2.0, 4.0):
    m = per_yr * DESIGN_LIFE_YR
    L.rec(f"P(>=5 reboots in 3 yr) at {per_yr:g}/yr", p_ge(5, m))
# windowed counter: 5 in 24 h at 2/yr
m24 = 2.0 / 365.25
L.rec("P(>=5 in any given 24 h) at 2/yr", p_ge(5, m24))
# seu_count limits at simulator rate
L.rec("time for seu_count to reach yellow 10 (sim)", 10 / (1.5e-4 * 3600), "h")
L.rec("time for seu_count to reach red 50 (sim)", 50 / (1.5e-4 * DAY), "day")
L.rec("seu_count after 1 orbit (5669.3 s), sim", 1.5e-4 * 5669.3)
# Reviewer 2026-12-04: the GR712RC flight code for SDRAM, Reed-Solomon (12,8) over GF(16) on 48 stored bits,
# corrects any 2 of 12 four-bit symbols; a word fails when >= 3 symbols are hit between scrubs.
# Per-bit rate taken from the 39-bit model (rates above are over 39 bits per word).
def ue_rs(lam, T):
    mu = 4 * lam / (W * 39) * T                   # mean upsets per nibble per interval
    pn = -math.expm1(-mu)
    p3 = sum(math.comb(12, j) * pn**j * (1 - pn)**(12 - j) for j in range(3, 13))
    return W * p3 / T
L.rec("RS(12,8) UE per year, 20 min, simulator rate", ue_rs(rates["simulator"], 1200) * YEAR, "/yr",
      "reviewer check; analysis/review/independent_checks.py same value")
L.rec("RS(12,8) UE per worst week, 20 min", ue_rs(rates["physics worst week"], 1200) * 7 * DAY, "per week")
L.rec("RS(12,8) UE per worst week, 24 h", ue_rs(rates["physics worst week"], DAY) * 7 * DAY, "per week")

L.save()
