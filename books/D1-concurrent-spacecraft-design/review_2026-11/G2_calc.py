"""Agent G2: G_calc.py plus the missing magnetic-control chain of EOSat-3U -- an AAC Clyde Space
MM200 magnetometer and a GomSpace NanoMind A3200 ADCS computer, whose three H-bridge PWM outputs
drive the CubeTorquer rods (the Z7000 OBC has no magnetorquer drivers).  Every number G2 changed
comes from this script.  Run: python3 -I review_2026-11/G2_calc.py
  MM200 (datasheet, release 15 Nov 2021): 12 g flanged, 0.5-10 mA; supply voltage not stated, so
    the line is budgeted at 10 mA x 5 V = 0.05 W (upper bound) in every mode.
  A3200 (DS 1006901 rev 2.0, approved 4 Apr 2025; variant 103409, PWM from VAUX 0-6 V, 1 A/ch):
    24 g incl. shield; 0.17 W typ / 0.9 W max at 3.3 V; runs ADCS (45 mA at 32 MHz + gyro 3.6 mA
    + magnetometer 0.9 mA = 0.163 W) -> 0.17 W in every mode.
-- original G header follows --
Agent G (ruling 22): EOSat-3U second CDF iteration -- every number changed in the book
comes from this script.  Run: python3 -I review_2026-11/G_calc.py
Extends E_calc.py (battery fits, sizing chain, equipment list) with the iteration-2
equipment, the revised Table 8.4 allocations, the link/data budget and the Ch 16 cost model
of C.md (FX 1.5782 CAD/EUR; I&T 12 %, SW 8 %, PM/SE/MA 13 %, ground 5 % of hardware)."""
import math
import numpy as np

R = 1.5782                                  # CAD per EUR (Bank of Canada 2025 average)
print("=== Battery cycle-life fits (as E_calc.py: Preger et al. 2020) ===")
efc = {'LFP': {0.2: 7800, 0.6: 7200, 1.0: 6400}, 'NMC': {0.2: 2150, 0.6: 1650, 1.0: 430},
       'NCA': {0.2: 1450, 0.6: 640, 1.0: 230}}
fits = {}
for ch, d in efc.items():
    D = np.array(sorted(d)); N = np.array([d[x] / x for x in D])
    k, lnA = np.polyfit(np.log(D), np.log(N), 1); fits[ch] = (math.exp(lnA), -k)
cyc = lambda ch, dod: fits[ch][0] * dod ** (-fits[ch][1])
dod_for = lambda ch, n: (n / fits[ch][0]) ** (-1 / fits[ch][1])
need = 3 * 365 * 1440 / 94.6
print("fits", {c: (round(a), round(k, 2)) for c, (a, k) in fits.items()}, "3-yr eclipses", round(need))

# ---------------------------------------------------------------- equipment (iteration 2)
# name, qty, unit mass kg, line power used in the mass table (W, datasheet max), kEUR line
eq = [
    ("EPS board  GomSpace NanoPower P31u",          1, 0.100, 0.16, 8),
    ("Battery    GomSpace NanoPower BP4 43 Wh",      1, 0.270, 0.0, 5),
    ("Solar      MMA HaWK 17Z-36 (2 wings, 36 W)",   1, 36 / 95, 0.0, 22),
    ("OBC        GomSpace NanoMind Z7000",           1, 0.077, 2.3, 12),
    ("RW         Rocket Lab RW-0.01",                4, 0.122, 1.05, 32),
    ("MTQ        CubeSpace CR0002",                  3, 0.0165, 25 / 51, 9),
    ("ST         Blue Canyon NST",                   1, 0.350, 1.5, 35),
    ("SS         NewSpace NCSS-SA05",                6, 0.005, 0.05, 6),
    ("MAG        AAC Clyde Space MM200",             1, 0.012, 0.05, 4),
    ("ADCS comp  GomSpace NanoMind A3200 (MTQ drv)", 1, 0.024, 0.9, 6),
    ("S-band TX  AAC Clyde Space PULSAR-HSTX-C",     1, 0.100, 5.0, 12),
    ("S-band ant Endurosat patch",                   1, 0.064, 0.0, 3),
    ("UHF TT&C   GomSpace NanoCom AX100",            1, 0.0245, 2.64, 8),
    ("UHF ant    in-house nitinol monopole",         1, 0.020, 0.0, 2),
    ("Payload    Simera Sense MultiScape100",        1, 1.26, 7.0, 58),
    ("Thermal    heaters, thermistors, MLI",         1, 0.050, 0.0, 3),
    ("Structure  ISIS 3U",                           1, 0.304, 0.0, 8),
    ("Harness",                                      1, 0.150, 0.0, 5),
]
M = sum(q * m for _, q, m, _, _ in eq); C = sum(c for *_, c in eq)
print("\n=== EOSat-3U equipment list, iteration 2 ===")
for n, q, m, p, c in eq:
    print(f"{n:45s} q{q} {q*m:6.4f} kg  {q*p:5.2f} W  {c:3d} kEUR = {c*R:6.1f} kCAD (round {round(c*R)})")
print(f"CBE {M:.4f} kg vs parametric 3.68 -> {100*(M/3.68-1):+.1f} %")
sub = {"Payload": 1.26, "EPS": 0.100 + 0.270 + 36 / 95, "AOCS": 4 * .122 + 3 * .0165 + .35 + .03 + .012 + .024,
       "TTC": .100 + .064 + .0245 + .020, "OBC": .077, "Thermal": .05, "Structure": .304, "Harness": .15}
par = {"Payload": 1.50, "EPS": 0.75, "AOCS": 0.55, "TTC": 0.25, "OBC": 0.08, "Thermal": 0.05,
       "Structure": 0.35, "Harness": 0.15}
for s in sub:
    print(f"  {s:9s} equip {sub[s]:.3f} param {par[s]:.2f}  {100*(sub[s]/par[s]-1):+.0f} %")
mev_u = M * 1.2; tot_u = mev_u * 1.2
print(f"uniform 20/20: MEV {mev_u:.3f}  +sys {tot_u:.3f}  margin {6-tot_u:.3f} kg ({100*(6-tot_u)/6:.1f} %)")
cots = M - 1.26 - 0.15 - 0.05
mev_i = cots * 1.05 + 1.26 * 1.10 + (0.15 + 0.05) * 1.20; tot_i = mev_i * 1.2
print(f"item by item (5 % COTS, 10 % imager, 20 % harness+thermal): MEV {mev_i:.3f} +sys {tot_i:.3f} "
      f"margin {6-tot_i:.3f} kg ({100*(6-tot_i)/6:.1f} %)")
print(f"hardware cost {C} kEUR = {C*R:.1f} kCAD; ceiling 505 -> margin {505-C*R:.1f} kCAD ({100*(505-C*R)/505:.0f} %)")
print("old E list (custom telescope, 4.06 kg, 494 kCAD): telescope 150 kEUR =", round(150 * R))

# ---------------------------------------------------------------- mode tables
mtq = 3 * 25 / 51; ss = 0.30 + 0.05 + 0.17    # sun sensors + MM200 + A3200, every mode
print("G2 always-on AOCS electronics: sun sensors 0.30 + MM200 0.05 + A3200 0.17 =", ss)
print("A3200 ADCS-running check: (45 + 3.6 + 0.9) mA x 3.3 V =", round((45 + 3.6 + 0.9) * 3.3e-3, 3), "W")
st = 1.5
rw_steady, rw_hold, rw_full = 4 * 0.11, 4 * 0.25, 4 * 1.05
uhf = 0.18 + 0.03 * 2.64                    # AX100 RX always on + beacon at 3 % duty
names = ['Safe', 'Nominal', 'Imaging', 'Downlink', 'Eclipse']
EQ = dict(OBC=[1.0, 1.0, 2.3, 2.3, 1.0], EPS=[0.16] * 5,
          AOCS=[mtq + ss, st + rw_steady + ss, st + rw_hold + ss, st + rw_steady + ss, st + rw_steady + ss],
          Payload=[0, 0, 7.0, 0, 0], Comms=[uhf, uhf, uhf, 5.0 + uhf, uhf], Thermal=[0.5, 1.0, 0.5, 1.0, 0.5])
AL = dict(OBC=[1.0, 1.0, 2.3, 1.0, 1.0], EPS=[0.2] * 5, AOCS=[2.0, 2.5, 3.2, 2.5, 2.5],
          Payload=[0, 0, 7.0, 0, 0], Comms=[0.3, 0.3, 0.3, 5.3, 0.3], Thermal=[0.5, 1.0, 0.5, 1.0, 0.5])
teq = [sum(EQ[k][i] for k in EQ) for i in range(5)]
tal = [sum(AL[k][i] for k in AL) for i in range(5)]
print("\n=== Mode tables (W) ===")
print("uhf comms", round(uhf, 3), " MTQ 3x", round(mtq, 2))
for k in EQ:
    print(f"  {k:8s} equip {[round(x,2) for x in EQ[k]]}  alloc {AL[k]}")
print("  TOTAL equip", [round(x, 2) for x in teq])
print("  TOTAL alloc", [round(x, 2) for x in tal])
print("  margin     ", [round(a - e, 2) for a, e in zip(tal, teq)])
print("  old E equip [4.63, 5.6, 16.63, 20.46, 5.1]; old alloc [2,4,8,10,3.5]")
print("  G (before G2) equip [3.69, 4.66, 13.02, 10.96, 4.16]; AOCS [1.77, 2.24, 2.8, 2.24, 2.24]")
duty = [0, 0.45, 0.10, 0.07, 0.38]
avg = lambda t: sum(a * b for a, b in zip(t, duty))
print("orbit average alloc", round(avg(tal), 3), "contrib", [round(t * d, 3) for t, d in zip(tal, duty)])
print("orbit average equip", round(avg(teq), 3))

# ---------------------------------------------------------------- Ch 9 sizing chain
ts, te = 58.8, 35.8; es = 0.90; ee = 0.92 * 0.95 * 0.90
Ld = 0.975 ** 3; LT = 1 - 0.0019 * 37; LdLT = round(Ld * LT, 3)
den = 0.295 * 1361 * math.cos(math.radians(23)) * 0.85 * 0.97


def chain(Ps, Pe, tag):
    a = Ps / es; b = Pe * te / (ee * ts); eol = a + b; bol = eol / LdLT; A = bol / den
    print(f"[{tag}] Psun {Ps} Pecl {Pe}: Ps/es {a:.2f}  ecl term {Pe*te:.1f}/{ee*ts:.1f} = {b:.2f}  "
          f"EOL {eol:.2f}  BOL {bol:.2f}  A {A:.4f} m2  m_SA {A*1.8:.3f}+0.15={A*1.8+0.15:.3f}")
    return eol, bol, A


print("\n=== Ch 9 sizing (Table 8.4 allocations) ===  LdLT", LdLT, "den", round(den, 1))
eolA, bolA, AA = chain(tal[2], tal[4], "alloc")
print("  side of square panel", round(math.sqrt(AA) * 100, 1), "cm")
print("=== Ch 12 re-run (equipment) ===")
eolE, bolE, AE = chain(round(max(teq[2], teq[3]), 2), round(teq[4], 2), "equip")
hawk = 36 * math.cos(math.radians(23))
print(f"HaWK 17Z-36: 36 W BOL -> {hawk:.1f} W at 23 deg; margin vs alloc {hawk-bolA:.1f} W ({100*(hawk-bolA)/hawk:.0f} %), "
      f"vs equip {hawk-bolE:.1f} W ({100*(hawk-bolE)/hawk:.0f} %); 36 W wing area at 331 W/m2 = {36/(0.295*1361*0.85*0.97):.3f} m2")

print("\n=== Ch 9 battery (allocation Pecl) ===")
Pe = tal[4]; Eecl = Pe * 0.597 / 0.95
Eb = Pe * 0.597 / (0.25 * 0.95)
print(f"Pecl*t {Pe*0.597:.3f} Wh; E_bat(25 %) {Eb:.2f} Wh; x1.2 {Eb*1.2:.2f}; per-eclipse from battery {Eecl:.3f} Wh")
print(f"25 % DoD: NMC {cyc('NMC',.25):.0f} NCA {cyc('NCA',.25):.0f};  permissible DoD NMC {dod_for('NMC',need):.3f} NCA {dod_for('NCA',need):.3f}")
for Ebat in (20, 22, 25):
    d = Eecl / Ebat
    print(f"  spec {Ebat} Wh: DoD {d:.4f}  NMC {cyc('NMC',d):.0f}  NCA {cyc('NCA',d):.0f}  "
          f"fade DoD {d/0.82:.3f} NMC {cyc('NMC',d/0.82):.0f}  margin NCA {100*(cyc('NCA',d)/need-1):.0f} %  mass {Ebat/170:.3f} kg")
print("=== Ch 12 battery (equipment Pecl) ===")
Pe2 = round(teq[4], 2); E2 = Pe2 * 0.597 / 0.95; Eb2 = Pe2 * 0.597 / (0.25 * 0.95)
print(f"Pecl {Pe2}: per eclipse {E2:.2f} Wh; 25 % + 20 % -> {Eb2*1.2:.1f} Wh; NCA {dod_for('NCA',need):.3f} DoD -> {E2/dod_for('NCA',need):.1f} Wh; "
      f"BP4 DoD {E2/43:.3f} NMC {cyc('NMC',E2/43):.0f} NCA {cyc('NCA',E2/43):.0f}")

print("\n=== Ch 9 thermal single node ===")
sig = 5.67e-8
Qh = 28.7 + 7.5 + 7.5 + tal[2]; Th = (Qh / (0.82 * sig * 0.066)) ** 0.25
print(f"hot: Qint {tal[2]} Qin {Qh:.1f}  ratio {Qh/3.07e-9:.3e}  T {Th:.0f} K = {Th-273.15:+.0f} C")
Qc = 5.58 + tal[0]; Tc = (Qc / (0.82 * sig * 0.070)) ** 0.25
print(f"cold: Qint {tal[0]} Qin {Qc:.2f}  ratio {Qc/3.25e-9:.3e}  T {Tc:.0f} K = {Tc-273.15:+.0f} C")
Qhtr = 3.25e-9 * 263 ** 4 - Qc
print(f"heater for 263 K: {3.25e-9*263**4:.1f} - {Qc:.2f} = {Qhtr:.1f} W")
Qnet = 24.0 - Qc; dT = Qnet * 2150 / (5.0 * 900)
print(f"transient: Qnet {Qnet:.1f} W; dT {Qnet*2150:.0f}/4500 = {dT:.1f} C -> ends {20-dT:.0f} C")

print("\n=== Ch 18 safe mode, tumbling (Problem 3 check) ===")
gen = AA * 0.4 * 0.295 * 1361 * 0.85 * 0.97 * LdLT
need_e = tal[0] / es * ts + tal[0] * te / ee
print(f"tumbling gen (Ch 9 area) {gen:.2f} W sunlit, {gen*ts:.0f} W min vs demand (safe in sun+ecl) {need_e:.0f} W min")

print("\n=== Ch 11 link (PULSAR-HSTX-C, 30 dBm, QPSK + conv r=1/2 K=7) ===")
P = 10 * math.log10(1.0); EIRP = P + 6.0 - 1.5
CN0 = EIRP - 164.1 - 0.5 - 1.0 - 0.3 + 13.2 + 228.6
req_conv = 5.0; impl = 2.0
for Rb in (1e6, 4e6):
    ebno = CN0 - 10 * math.log10(Rb)
    print(f"Rb {Rb/1e6:.0f} Mbit/s ({10*math.log10(Rb):.1f} dB): Eb/N0 {ebno:.1f}  margin {ebno-req_conv-impl:.1f} dB; "
          f"required C/N0 {10*math.log10(Rb)+req_conv+impl:.1f}")
Rmax = 10 ** ((CN0 - (req_conv + impl + 3.0)) / 10)
print(f"EIRP {EIRP:.1f} dBW, C/N0 {CN0:.1f} dBHz, Rmax at 3 dB {Rmax/1e6:.1f} Mbit/s (power-limited)")
print("old: EIRP 7.5, C/N0 83.4, 1 Mbit/s 17.4 dB, 5 Mbit/s 10.4 dB")
print("half-power option (0.5 W, 27 dBm) at 4 Mbit/s:", round(CN0 - 3 - 66.0 - 7.0, 1), "dB")

print("\n=== Ch 11 data budget ===")
gen_MB = 240 * 60 * 4 * 0.10 / 8
for Rb in (4e6, 5e6):
    cap = Rb * 5 * 360 * 0.85 / 1e6
    print(f"Rb {Rb/1e6:.0f}: capacity {cap:.0f} Mbit = {cap/8:.0f} MB/day vs {gen_MB:.0f} MB/day -> margin {100*(cap/8/gen_MB-1):.1f} %")
cap4 = 4e6 * 5 * 360 * 0.85 / 8e6
print(f"backlog 3-day outage 2160 MB clears in {2160/(cap4-gen_MB):.0f} days (old {2160/(956-720):.0f})")
print(f"6 passes: {4e6*6*360*0.85/8e6:.0f} MB/day")
# MultiScape100 sanity for the 240 Mbit/s raw rate: 4 of 7 bands, 10 bit
px = 19.4e3 / 4.75; lines = 7100 / 4.75
print(f"MultiScape100: {px:.0f} px x {lines:.0f} lines/s x 4 bands x 10 bit = {px*lines*4*10/1e6:.0f} Mbit/s")

print("\n=== Ch 16 bottom-up (Ch 12 list priced; C.md factors) ===")
wbs = [("Structure", 8), ("EPS", 8 + 5 + 22), ("OBC", 12), ("AOCS", 32 + 9 + 35 + 6 + 4 + 6),
       ("TT&C", 12 + 3 + 8 + 2), ("Thermal", 3), ("Payload", 58), ("Harness", 5)]
lines = [(n, round(k * R, 1)) for n, k in wbs]
hw = round(sum(v for _, v in lines), 1)
for n, v in lines:
    print(f"  {n:9s} {v:6.1f}")
iat, sw, pm, gnd = round(.12 * hw, 1), round(.08 * hw, 1), round(.13 * hw, 1), round(.05 * hw, 1)
launch, ops = 307.7, 63.1
tot = round(hw + iat + sw + pm + launch + gnd + ops, 1)
print(f"  HW {hw}  I&T {iat}  SW {sw}  PM {pm}  launch {launch}  ground {gnd}  ops {ops}  TOTAL {tot}")
print(f"  parametric 777 vs bottom-up {tot}: bottom-up {100*(tot/777-1):+.1f} %  (param {100*(777/tot-1):+.1f} %)")
print(f"  bus hw (excl payload) {hw-91.5:.1f}; launch share {100*307.7/tot:.0f} %")
print("  G (before G2): HW 359.7 total 867.3 (+11.6 %)")
print("=== Ch 16 §16.1.5 CER at the new masses ===")
cer = {'EPS': (350, .85, 0.749, 24), 'AOCS': (900, .85, 0.954, 63), 'TT&C': (1200, .75, 0.2085, 32),
       'OBC': (1200, .75, 0.077, 16), 'Structure': (200, .80, 0.304, 13), 'Payload': (2500, .70, 1.26, 92)}
for n, (a, b, m, c) in cer.items():
    v = a * m ** b
    print(f"  {n:9s} m {m:.2f}  CER {v:7.1f} (~{round(v,-1):.0f})  COTS {c}  ratio {v/c:.1f}")

print("\n=== Ch 16 S-curve (fig_cost_scurve.py model, C.md: 1 sigma = x % of estimate, seed 16) ===")
rng = np.random.default_rng(16); N = 200_000
def normal(c, s): return rng.normal(c, s * c, N)
def lognormal(c, s):
    sg = np.sqrt(np.log((1 + np.sqrt(1 + 4 * s * s)) / 2)); return c * np.exp(rng.normal(0.0, sg, N))
def triangular(c, s):
    h = s * np.sqrt(6); return rng.triangular(c * (1 - h), c, c * (1 + h), N)
def uniform(c, s):
    h = s * np.sqrt(3); return rng.uniform(c * (1 - h), c * (1 + h), N)
els = [(round(hw - 91.5, 1), normal, .10), (91.5, lognormal, .30), (iat, lognormal, .25), (sw, triangular, .40),
       (pm, uniform, .25), (307.7, normal, .15), (gnd, normal, .10), (63.1, uniform, .25)]
print("  elements", [e[0] for e in els])
T = sum(f(c, x) for c, f, x in els); cb = sum(c for c, _, _ in els)
p50, p70, p80 = np.percentile(T, [50, 70, 80])
print(f"  CBE {cb:.1f} P50 {p50:.1f} P70 {p70:.1f} P80 {p80:.1f} reserve {p80-p50:.1f} ({100*(p80-p50)/p50:.1f} %) "
      f"P80/P50 {p80/p50:.3f} P(<=CBE) {(T<=cb).mean():.3f}")
print("  G (before G2): P50 872, P70 906, P80 927, reserve 55 (6 %)")
