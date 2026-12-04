#!/usr/bin/env python3
"""Reviewer's independent recomputation of S8 headline results (review pass 2026-12-03).
Each check takes a route different from the author's script (numerical instead of closed form,
first principles instead of handbook form, limiting case) and compares with the value printed in
the book. numpy/scipy only; reads nothing from the authors' scripts. Output: rv_independent_checks.json."""
import json, math
from pathlib import Path
import numpy as np
from scipy import integrate, optimize, special, stats

c = 299_792_458.0; kB = 1.380649e-23; R = 6371.0e3; h = 513.0e3
res = []
def chk(name, book, got, tol, route):
    res.append(dict(check=name, book=book, recomputed=round(float(got), 4), tol=tol,
                    status="PASS" if abs(got - book) <= tol else "FAIL", route=route)); print(res[-1])

# 1 slant range at 5 deg: numerically intersect the ray from the station with the orbit sphere
el = math.radians(5.0)
f = lambda d: (R + d * math.sin(el))**2 + (d * math.cos(el))**2 - (R + h)**2
d5 = optimize.brentq(f, 0, 5e6)
chk("slant range 5 deg (km)", 2110.8, d5 / 1e3, 0.05, "root of |station + d*u| = R+h (Brent), vs closed-form quadratic")
# 2 FSPL from first principles (4 pi d / lambda)^2
fspl = 20 * math.log10(4 * math.pi * d5 * 2200e6 / c)
chk("FSPL 2200 MHz 5 deg (dB)", 165.79, fspl, 0.01, "(4*pi*d/lambda)^2 in SI, vs 32.45 + 20log f + 20log d")
# 3 HIGH-rung margin at Troll, 5 deg, from linear power ratios (not dB sums)
L_atm = 0.5 * math.sin(math.radians(30)) / math.sin(el)   # configured law: 0.5 dB at >= 30 deg
L_tot_db = L_atm + 0.3 + 2.0
eirp_w = 10 ** (6.0 / 10)
gt = 10 ** ((18.5 - 1.5) / 10)                     # G/T de-rated 1.5 dB below 10 deg
c_n0 = eirp_w * gt / (10 ** (fspl / 10) * 10 ** (L_tot_db / 10) * kB)
ebn0 = c_n0 / 128e3
margin = 10 * math.log10(ebn0) - (9.6 - 6.0)
chk("HIGH Troll 5 deg margin (dB)", 26.0, margin, 0.05, "linear C/N0 = EIRP*G/T/(L*k), Boltzmann in SI")
# 4 uplink margin from manual inputs: ground EIRP 53 dBW, sc gain 3 dBi, Tsys 800 K, 4 kbit/s
fspl_u = 20 * math.log10(4 * math.pi * d5 * 2025e6 / c)
c_n0_u = 10 ** (53 / 10) * 10 ** (3 / 10) / 800 / (10 ** ((fspl_u + L_atm + 0.3 + 2.0) / 10) * kB)
# the authors' route carries atm 2.87 + pol 0.3 + impl 2.0 -> check matches 39.7
chk("uplink margin 5 deg (dB)", 39.7, 10 * math.log10(c_n0_u / 4000) - 9.6, 0.1, "linear power ratios; same loss set as N3")
# 5 maximum range rate at 5 deg for an overhead pass: differentiate the range numerically along the orbit
mu = 3.986004418e14; v = math.sqrt(mu / (R + h)); n = v / (R + h)
t = np.linspace(-600, 600, 240001)
th = n * t
rng = np.sqrt((R + h)**2 + R**2 - 2 * R * (R + h) * np.cos(th))
rdot = np.gradient(rng, t)
elev = np.degrees(np.arcsin(((R + h) * np.cos(th) - R) / rng))
mx = np.max(np.abs(rdot[elev >= 5.0]))
chk("max range rate above 5 deg (m/s)", 7016, mx, 3, "finite-difference d|r|/dt along a circular overhead pass")
chk("max uplink Doppler 2025 MHz (kHz)", 47.4, mx / c * 2025e6 / 1e3, 0.05, "f*rdot/c from numerical rdot")
# 6 Tsys and sensitivity: cascade as noise figure of (passive loss + LNA) referred to receiver input
L = 10 ** (0.5 / 10); F = 10 ** (3.5 / 10)
T_in = 290 / L + 290 * (1 - 1 / L) + 290 * (F - 1)          # antenna 290 K through loss, plus LNA
chk("Tsys at receiver input (K)", 649, T_in, 1, "antenna temp attenuated by loss + loss noise + LNA, per Friis")
sens = 10 * math.log10(kB * T_in * 4000) + 30 + 9.6
chk("sensitivity 4 kbit/s, 9.6 dB (dBm)", -124.9, sens, 0.05, "kTB in SI then +Eb/N0")
chk("noise floor in 4 kHz (dBm)", -134.5, sens - 9.6, 0.05, "kTB in SI")
chk("desense at I/N = -10 dB (dB)", 0.41, 10 * math.log10(1 + 0.1), 0.005, "linear noise addition")
# 7 occupied bandwidth HIGH: count coded symbols per second explicitly from one frame
frame_bits = 1115 * 8; info_frames = 128e3 / (1107 * 8)       # 1107-byte information content per frame
coded = info_frames * frame_bits * 255 / 223 / 2               # RS expansion, QPSK 2 bit/sym, no conv on HIGH
chk("HIGH coded symbol rate (sym/s)", 73713, coded, 1, "frames per second x coded bits per frame / 2")
chk("HIGH occupied BW (kHz)", 99.51, coded * 1.35 / 1e3, 0.01, "(1+alpha) Rs")
# 8 uniform hemisphere and cos^q cone by numerical integration of the pattern
def peak_dbi(q):
    I, _ = integrate.quad(lambda th: np.cos(th)**q * np.sin(th), 0, math.pi / 2)
    return 10 * math.log10(2 / I)          # D = 4pi / (2pi * I)
chk("uniform hemisphere gain (dBi)", 3.01, peak_dbi(0.0), 0.005, "numerical solid-angle integral, q = 0 limit")
qq = optimize.brentq(lambda q: peak_dbi(q) - 6.5, 0.1, 5)
chk("cos^q exponent for 6.5 dBi", 1.23, qq, 0.01, "root of numerical directivity = 6.5 dBi")
ang = optimize.brentq(lambda a: peak_dbi(qq) + 10 * qq * math.log10(math.cos(a)) - 3.0, 0.01, 1.5)
chk("3.0 dBi cone half-angle (deg)", 58.6, math.degrees(ang), 0.15, "root of pattern = 3.0 dBi")
# 9 half-wave dipole radiation resistance by numerical integration of the far field
Ip = integrate.quad(lambda th: (np.cos(np.pi / 2 * np.cos(th)) / np.sin(th))**2 * np.sin(th), 1e-9, np.pi - 1e-9)[0]
Rr = 376.730313 / (2 * np.pi) * Ip
chk("half-wave dipole R_rad (ohm)", 73.1, Rr, 0.05, "Poynting integral, vs Cin(2pi)/4pi*eta")
chk("half-wave dipole directivity", 1.64, 2 / Ip, 0.005, "4pi U_max / P from same integral")
# 10 RS(255,223) hard-decision coding gain at BER 1e-5 by exact binomial tail on symbol errors
def rs_ber(ebn0_db):
    es = 10 ** (ebn0_db / 10) * 223 / 255                      # energy per channel bit
    p = 0.5 * special.erfc(math.sqrt(es))
    ps = 1 - (1 - p)**8
    j = np.arange(17, 256)
    # decoded symbol error probability ~ sum j/n * P(j errors), bit errors ~ symbol errors * (bits wrong per symbol)/8
    pj = stats.binom.pmf(j, 255, ps)
    psd = np.sum(j / 255 * pj)
    return psd * (p / ps) if ps > 0 else 0.0                   # bit error per symbol error given >=1 wrong bit: p/ps*8/8
req = optimize.brentq(lambda x: math.log10(rs_ber(x)) + 5, 2, 9)
unc = optimize.brentq(lambda x: math.log10(0.5 * special.erfc(math.sqrt(10 ** (x / 10)))) + 5, 5, 12)
chk("RS(255,223) hard-decision gain at 1e-5 (dB)", 3.43, unc - req, 0.1, "binomial tail, bit errors from symbol errors")
# 11 PFD at nadir, SAFE rung, 2 W: total power falls inside one 4 kHz reference band
pfd = 6.0 - 10 * math.log10(4 * math.pi * h**2)
chk("PFD excess over -144 dB(W/m2/4kHz), SAFE nadir (dB)", 24.8, pfd - (-144.0), 0.05, "EIRP/(4 pi d^2), SAFE 3.11 kHz < 4 kHz")
# 12 patch width and PA efficiency, dissipation
W = c / (2 * 2200e6) * math.sqrt(2 / (3.55 + 1))
chk("patch width W (mm)", 45.2, W * 1e3, 0.05, "c/(2f) sqrt(2/(er+1))")
chk("PA chain efficiency (%)", 18.2, 100 * 2.0 / 11.0, 0.05, "P_RF / P_DC")
chk("heat into TT&C node (W)", 9.0, 11.0 - 2.0, 0.01, "energy balance")
# 13 RR Appendix 3 spurious-domain limit (space stations): 43 + 10 log P or 60 dBc, whichever less stringent
for P, name in ((2.0, "S-band 2 W"), (1.0, "UHF beacon 1 W")):
    lim = min(43 + 10 * math.log10(P), 60.0)
    res.append(dict(check=f"RR Ap.3 spurious attenuation, {name} (dBc)", recomputed=round(lim, 2), status="INFO",
                    route="43 + 10 log P (W), capped at 60 dBc (less stringent of the two)")); print(res[-1])
Path(__file__).with_suffix(".json").write_text(json.dumps(res, indent=1))
print(sum(r["status"] == "PASS" for r in res), "PASS of", sum(r["status"] in ("PASS", "FAIL") for r in res))
