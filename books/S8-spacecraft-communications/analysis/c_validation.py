#!/usr/bin/env python3
"""Appendix C - benchmark cases for the proposed C2O tools rflink, antpat and spurscan,
reproduced by S8's own scripts (the tools do not exist yet; these become their tests).

Each case: name, tool, reference value and source, computed value, tolerance, pass/fail.
Runs sim/tools/link_budget_ladder.py as a separate process for the N2 cross-check
(read-only use of the GPL simulator; nothing imported).
"""
import json, math, re, subprocess, sys
from pathlib import Path
import numpy as np
from scipy import integrate, special
H = Path(__file__).resolve().parent
REPO = H.parents[2]
cases = []
def case(tool, name, ref, val, tol, src):
    cases.append(dict(tool=tool, name=name, ref=ref, val=val, tol=tol, ok=abs(val-ref) <= tol, src=src))

# --- antpat ---
# half-wave dipole: pattern cos(pi/2 cos th)/sin th; directivity 4pi U_max / P
f = lambda th: (np.cos(np.pi/2*np.cos(th))/np.sin(th))**2*np.sin(th) if 0 < th < np.pi else 0.0
I = integrate.quad(f, 0, np.pi, limit=200)[0]
D = 2/I
case("antpat", "half-wave dipole directivity (linear)", 1.64, D, 0.005, "closed form, D = 1.641")
Rr = 60*I                                    # radiation resistance, ohm: R = 60 * integral
case("antpat", "half-wave dipole radiation resistance (ohm)", 73.1, Rr, 0.1, "closed form, 73.1 ohm")
# Cin form as second route: R = 30 Cin(2 pi)
cin = np.euler_gamma + np.log(2*np.pi) - special.sici(2*np.pi)[1]
case("antpat", "dipole R by Cin(2 pi) route (ohm)", Rr, 30*cin, 0.01, "second route")
# uniform hemisphere and cos^q patch model of E2
case("antpat", "uniform hemisphere gain (dBi)", 3.01, 10*math.log10(2), 0.005, "NUMBERS N6")
q = 1.23
G0 = 2*(q+1)                                  # cos^q over hemisphere: D0 = 2(q+1)
th3 = math.degrees(math.acos((10**(0.3)/G0)**(1/q)))
case("antpat", "cos^q (q = 1.23): angle of 3.0 dBi (deg)", 58.6, th3, 0.1, "NUMBERS N6 / E2")
case("antpat", "cos^q (q = 1.23): boresight (dBi)", 6.5, 10*math.log10(G0), 0.05, "E2")
case("antpat", "cos^0 returns hemisphere bound (dBi)", 3.01, 10*math.log10(2*(0+1)), 0.005, "limiting case")
# far-field phase error
chs = json.loads((H/"ch14_chamber_size.json").read_text())["S-band patch on the whole 6U"]
pe = chs["phase_err_deg_at_rff"]
case("antpat", "phase error at 2D^2/lambda (deg)", 22.5, pe, 0.5, "Fraunhofer criterion pi/8")

# --- rflink ---
txt = subprocess.run([sys.executable, str(REPO/"sim/tools/link_budget_ladder.py")], capture_output=True, text=True, timeout=120).stdout
blk = txt.split("at 5 deg elevation")[1].split("Link margin")[0]
ladder = {m.group(1): [float(m.group(i)) for i in (3, 4, 5)] for m in re.finditer(r"^\s+(\S+(?: \S+)?)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s*$", blk, re.M)}
b0 = json.loads((H/"00_baseline_check.json").read_text())
n2 = b0["N2"]["margins_5deg"]
worst = 0
for st, vals in ladder.items():
    for t, v in zip(("SAFE", "LOW", "HIGH"), vals):
        mine = n2[st][t]["margin_db"]
        worst = max(worst, abs(mine - v))
case("rflink", "N2: 15 station-rung margins vs link_budget_ladder.py, max |diff| (dB)", 0.0, worst, 0.05, "TOOLS.md 2.1 benchmark (2)")
case("rflink", "BPSK BER at 9.6 dB uncoded", 9.7e-6*1e6, 0.5*special.erfc(math.sqrt(10**0.96))*1e6, 0.1, "NUMBERS N2 check (3), x1e6")
case("rflink", "FSPL 2200 MHz at 2110.8 km (dB)", 165.79, 32.4478+20*math.log10(2200)+20*math.log10(2110.84), 0.01, "NUMBERS N1")
pf = json.loads((H/"ch15_pfd.json").read_text())
for r, ref in (("SAFE", 24.8), ("LOW", 15.2), ("HIGH", 12.2)):
    case("rflink", f"Art. 21 PFD excess, {r} (dB)", ref, pf["rungs"][r]["excess_worst_db"], 0.05, "L1 NUMBERS H3")
case("rflink", "zero-error BER test bits, 1e-6 at 90 % (x1e6)", 2.302585, json.loads((H/"ch14_test_uncertainty.json").read_text())["ber_duration"]["p1e-06_cl0.9_k0"]["bits"]/1e6, 1e-6, "-ln(0.1)/p")

# --- spurscan ---
sp = json.loads((H/"ch13_spur_scan.json").read_text())
for N in ("3", "5", "7"):
    a, bb = sp["count_check"][N]
    case("spurscan", f"two-tone product count, order {N}", bb, a, 0, "N^2 + N")
case("spurscan", "fifth-order hits near 2025 MHz / L1 (NUMBERS S3)", 0, sp["two_transmitter"]["N5_S-band RX channel"]["hits"] + sp["two_transmitter"]["N5_GPS L1"]["hits"], 0, "NUMBERS S3")
case("spurscan", "nearest UHF harmonic to 2025 MHz (MHz)", 2187.5, sp["two_transmitter"]["N5_S-band RX channel"]["nearest_f"], 0, "hand: 5 x 437.5")
ce = json.loads((H/"ch13_conducted_emission.json").read_text())
case("spurscan", "triangle-wave fundamental, FFT vs 8/pi^2 (mA)", ce["closed_fund_peak_A"]*1e3, ce["fft_fund_peak_A"]*1e3, 1e-4, "closed form")

for c_ in cases:
    print(f"{c_['tool']:9s} {'PASS' if c_['ok'] else 'FAIL'}  {c_['name']:62s} ref {c_['ref']:.6g}  got {c_['val']:.6g}  tol {c_['tol']}")
Path(__file__).with_suffix(".json").write_text(json.dumps(cases, indent=1, default=str))
