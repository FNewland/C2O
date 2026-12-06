#!/usr/bin/env python3
"""Reviewer's independent recomputation of V1 key results (REVIEW.md, step 2).

Each check takes a different route from the chapter script (numerical integration where the
author used a closed form, a limiting case or a dimensional check) and compares with the value
printed in the chapter. Stdlib + numpy only; reads sim/configs/eosat1 read-only; writes nothing.
"""
import math
from pathlib import Path

import numpy as np
import yaml

CFG = Path(__file__).resolve().parents[3] / "sim" / "configs" / "eosat1"
G0, SIG, KB, C = 9.80665, 5.670374419e-8, 1.380649e-23, 299792458.0
rows = []


def chk(name, mine, book, tol, note):
    ok = abs(mine - book) <= tol
    rows.append((name, mine, book, ok, note))


def loglog(bp, f):
    fb, ab = np.log10([b[0] for b in bp]), np.log10([b[1] for b in bp])
    return 10 ** np.interp(np.log10(f), fb, ab)


# 1. Protoflight random envelope: dense trapezoid of max(2 x SpaceX MPE, GEVS workmanship)
f = np.logspace(np.log10(20), np.log10(2000), 200001)
mpe = [(20, 0.01), (50, 0.015), (700, 0.015), (800, 0.03), (925, 0.03), (2000, 0.00644)]
gevs = [(20, 0.01), (80, 0.04), (500, 0.04), (2000, 0.01)]          # +3/-3 dB/oct, GEVS Table 2.4-4
env = np.maximum(2 * loglog(mpe, f), loglog(gevs, f))
grms = math.sqrt(np.trapezoid(env, f))
chk("Envelope grms (Ch. 3, 9)", grms, 8.19, 0.01, "numerical trapezoid, 2e5 log points")
chk("GEVS workmanship grms", math.sqrt(np.trapezoid(loglog(gevs, f), f)), 6.8, 0.05, "GEVS quotes 6.8 grms")

# 2. Miles at 200 Hz, Q = 10, checked by numerical SDOF integral of |H|^2 x envelope
fn, Q = 200.0, 10.0
r = f / fn
H2 = (1 + (r / Q) ** 2) / ((1 - r ** 2) ** 2 + (r / Q) ** 2)
resp = math.sqrt(np.trapezoid(H2 * env, f))
chk("SDOF 200 Hz response grms (Ch. 9 P1)", resp, 11.20, 0.05, "numerical transmissibility integral")
chk("Miles 200 Hz (Ch. 9 P1)", math.sqrt(math.pi / 2 * fn * Q * 0.04), 11.2, 0.05, "closed form")

# 3. Shaker force, 25 kg moving mass at 8.19 grms (Ch. 4)
chk("Shaker 3-sigma force kN (Ch. 4)", 3 * 25 * grms * G0 / 1e3, 6.02, 0.02, "F = m a, dimensional")

# 4. Sine crossover for 25.4 mm p-p and 1.875 g (Ch. 4, 9)
a = 1.875 * G0
chk("Sine crossover Hz (Ch. 4)", math.sqrt(a / 0.0127) / (2 * math.pi), 6.06, 0.01, "x = a/(2 pi f)^2")
chk("Sine 5 Hz stroke mm p-p (Ch. 4)", 2 * a / (2 * math.pi * 5) ** 2 * 1e3, 37.3, 0.1, "same law at 5 Hz")

# 5. Doppler: overhead pass, non-rotating Earth, numerical geometry (Ch. 13 closed form 51.48 kHz)
Re, h, mu = 6371.0e3, 513e3, 3.986004418e14   # chapter uses 6371 + 513 = 6884 km
rs = Re + h
v = math.sqrt(mu / rs)
th = np.linspace(-0.4, 0.4, 400001)
sat = np.stack([rs * np.sin(th), rs * np.cos(th)], 1)
rng = np.linalg.norm(sat - np.array([0, Re]), axis=1)
el_ok = ((sat - [0, Re]) @ np.array([0, 1.0])) / rng >= math.sin(math.radians(5.0))
rdot = np.gradient(rng, th) * v / rs
chk("Overhead-pass max Doppler kHz at 2200 MHz", np.max(np.abs(rdot[el_ok])) * 2200e6 / C / 1e3, 51.48, 0.05,
    "numerical range-rate, 5 deg mask")
chk("Doppler upper bound kHz", v * 2200e6 / C / 1e3, 55.84, 0.02, "v f / c")

# 6. Software upload: 512 KiB, 200 B per packet, CLTU of BCH(63,56) codeblocks (Ch. 13)
ttc = yaml.safe_load((CFG / "subsystems/ttc.yaml").read_text(encoding="utf-8"))
frame = 200 + 6 + 5 + 1 + 4 + 2 + 5 + 2
cltu = 2 + 8 * math.ceil(frame / 7) + 8
n = math.ceil(512 * 1024 / 200)
chk("Upload time min (Ch. 13)", n * cltu * 8 / float(ttc["tc_uplink_rate_bps"]) / 60, 23.95, 0.01, "byte count")

# 7. Battery: 30 V threshold SoC, bus at 90 % and 96.6 %, standby drain (Ch. 5, 15)
eps = yaml.safe_load((CFG / "subsystems/eps.yaml").read_text(encoding="utf-8"))["battery"]
v0, v1, cap = eps["soc_0_v"], eps["soc_100_v"], eps["capacity_wh"]
chk("SoC at 30 V bus % (Ch. 5)", 100 * (30 - v0) / (v1 - v0), 62.5, 0.01, "linear OCV")
chk("Bus at 96.6 % SoC V (Ch. 15, DR-06)", v0 + (v1 - v0) * 0.966, 33.27, 0.01, "linear OCV")
ah = cap / 28.8
chk("Standby drain %/day (Ch. 15)", 100 * 120e-6 * 24 / ah, 0.0829, 0.0002, "Ah route at 28.8 V nominal")

# 8. Dipole distance for 1 nT on axis (Ch. 11 P2)
m = np.linalg.norm(yaml.safe_load((CFG / "subsystems/aocs.yaml").read_text(encoding="utf-8"))
                   ["disturbances"]["residual_dipole_am2"])
chk("1 nT axial distance m (Ch. 11)", (2e-7 * m / 1e-9) ** (1 / 3), 1.31, 0.005, "B = mu0 2m / 4 pi r^3")

# 9. TVAC settling: numerical nonlinear one-node cool-down vs tau ln rule (Ch. 10 P5)
epsA = 0.2838 * 0.871
Ctot = 1.94 * 3600 * 4 * SIG * epsA * 293.0 ** 3   # tau 1.94 h (iodine network, 2026-12-04; was 2.15 h)
T, Ts, t, dt = 303.0, None, 0.0, 1.0
Tsh = None
# shroud chosen so the steady state is 293 K with a constant internal load that balances it
q = SIG * epsA * 293.0 ** 4                  # equivalent to radiating to 0 K shroud plus load
while True:
    dT = (q - SIG * epsA * T ** 4) / Ctot
    if abs(dT) * 3600 < 0.1:
        break
    T += dT * dt
    t += dt
chk("Time to 0.1 K/h after 10 K step, h (Ch. 10)", t / 3600, 7.6, 0.15, "nonlinear ODE, explicit Euler 1 s")

# 10. Separation timer and 45 min energy (Ch. 6, 15, App. D)
chk("Timer set for 1 % tolerance s", 1800 / 0.99, 1818.2, 0.05, "T/(1-delta)")
chk("45 min timer energy Wh", 7.5 * 0.25, 1.875, 1e-9, "P t")

# 11. Desense floor in 4 kHz at 800 K (Ch. 11)
chk("Receiver floor dBm, 800 K, 4 kHz", 10 * math.log10(KB * 800 * 4000) + 30, -133.5, 0.05, "kTB")

# 12. Mass fractions (Ch. 1, 12)
chk("Unallocated % of dry", 100 * 1.10 / 12.0, 9.2, 0.05, "ratio")   # iodine baseline (was 0.77 kg)
chk("Unallocated % of wet", 100 * 1.10 / 12.378, 8.9, 0.05, "ratio")

# 13. Gravity torque vs spring (Ch. 12)
chk("Gravity / 60 mN m spring", 0.548 / 0.060, 9.1, 0.05, "ratio")

w = max(len(r[0]) for r in rows)
for name, mine, book, ok, note in rows:
    print(f"{'PASS' if ok else 'FAIL'}  {name:{w}s}  mine {mine:12.5g}  book {book:10.5g}  ({note})")
print(f"{sum(r[3] for r in rows)}/{len(rows)} agree")
